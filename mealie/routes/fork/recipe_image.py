"""
Fork: AI cover-photo generation for recipes.

POST /api/fork/recipes/{slug}/generate-image
    Builds a food-photography prompt from the recipe (name, description, an
    optional caller-written `visual` description, key ingredients) and
    generates images with whichever provider is configured.
    - apply=true (default): generates one image and saves it as the recipe
      image through Mealie's normal pipeline (same as an upload).
    - apply=false: generates `count` candidates, keeps them server-side and
      returns them as data URLs so the user can pick one.

POST /api/fork/recipes/{slug}/image-candidates/{candidate_id}/apply
    Saves a previously generated candidate as the recipe image.

Providers (first configured wins, or pass {"provider": ...} to choose):
  gemini        GEMINI_API_KEY        Gemini 2.5 Flash Image
  pollinations  POLLINATIONS_TOKEN    POLLINATIONS_MODEL, falling back to
                                      POLLINATIONS_FALLBACK_MODEL when the
                                      account balance can't cover the request
"""

import base64
import random
import re
import time
import uuid
from pathlib import Path
from urllib.parse import quote

import httpx
from fastapi import HTTPException
from pydantic import BaseModel, Field

from mealie.core.config import get_app_dirs
from mealie.routes._base import BaseUserController, controller
from mealie.routes._base.routers import UserAPIRouter
from mealie.services.recipe.recipe_service import RecipeService

router = UserAPIRouter(prefix="/fork/recipes")

_GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image:generateContent"
_POLLINATIONS_URL = "https://gen.pollinations.ai/image/{prompt}"
_CANDIDATE_TTL_SECONDS = 24 * 60 * 60
_CANDIDATE_ID = re.compile(r"^[0-9a-f]{32}$")
_LEADING_AMOUNT = re.compile(
    r"^[\d\s/.\u00bc-\u00be\u2150-\u215e-]+\s*"
    r"(?:(?:cups?|tablespoons?|tbsp|teaspoons?|tsp|pounds?|lbs?|ounces?|oz|grams?|g|kg|ml|l|cloves?|large|medium|small|pinch)\b\.?\s*)*",
    re.IGNORECASE,
)
# Time to stop starting new candidates, so the response beats the ~100 s proxy timeout.
_CANDIDATE_BUDGET_SECONDS = 55


class GenerateImageRequest(BaseModel):
    style: str | None = None  # optional extra style hints from the user
    provider: str | None = None  # force "gemini" | "pollinations"
    visual: str | None = None  # what the finished dish looks like, written by the caller
    count: int = Field(default=1, ge=1, le=4)
    apply: bool = True


class ImageCandidate(BaseModel):
    id: str
    data_url: str = Field(serialization_alias="dataUrl")


class GenerateImageResponse(BaseModel):
    image: str | None  # new image version (cache-bust key) when applied
    provider: str
    prompt: str
    candidates: list[ImageCandidate] = []


class ApplyCandidateResponse(BaseModel):
    image: str


def _ingredient_hints(recipe) -> list[str]:
    """Food names when ingredients are parsed, else the start of each free-text line."""
    hints: list[str] = []
    for ing in recipe.recipe_ingredient or []:
        name = getattr(getattr(ing, "food", None), "name", None)
        if not name:
            text = (getattr(ing, "note", None) or getattr(ing, "original_text", None) or "").strip()
            name = re.split(r"[,(;]", text, maxsplit=1)[0].strip()
            name = _LEADING_AMOUNT.sub("", name).strip()
        if name and name.lower() not in ("water", "salt", "no salt") and name not in hints:
            hints.append(name[:60])
        if len(hints) == 6:
            break
    return hints


def _build_prompt(recipe, visual: str | None, style: str | None) -> str:
    """A prompt that says what the dish actually looks like; the name alone
    produces generic or wrong food."""
    parts = [f"Realistic overhead photograph of a home-cooked dish: {recipe.name}."]
    if visual and visual.strip():
        # A description of the finished dish beats an ingredient list: listing
        # oats and eggs turned a meat dish into bread and put raw eggs in the shot.
        parts.append(visual.strip()[:600])
    else:
        if recipe.description:
            parts.append(recipe.description.strip()[:400])
        hints = _ingredient_hints(recipe)
        if hints:
            parts.append(f"Made with {', '.join(hints)}.")
    parts.append(
        "Only the finished dish on a ceramic plate on a warm wood or linen table, no raw ingredients or "
        "props around it, soft natural window light, appetizing, true to how it looks when made at home, "
        "photorealistic, no text, no hands, no people."
    )
    if style and style.strip():
        parts.append(style.strip())
    return " ".join(parts)


def _ipv4_client(timeout: float) -> httpx.AsyncClient:
    # The Pi's containers have no IPv6 route; without pinning IPv4, requests to
    # hosts that publish AAAA records fail intermittently with "Network is unreachable".
    transport = httpx.AsyncHTTPTransport(local_address="0.0.0.0", retries=2)
    return httpx.AsyncClient(transport=transport, timeout=timeout, follow_redirects=True)


async def _generate_gemini(prompt: str, api_key: str) -> tuple[bytes, str]:
    async with _ipv4_client(90.0) as client:
        resp = await client.post(
            _GEMINI_URL,
            params={"key": api_key},
            json={"contents": [{"parts": [{"text": prompt}]}]},
        )
        if resp.status_code != 200:
            detail = resp.json().get("error", {}).get("message", resp.text[:200]) if resp.content else ""
            raise HTTPException(502, f"Gemini error {resp.status_code}: {detail}")
        for part in resp.json().get("candidates", [{}])[0].get("content", {}).get("parts", []):
            inline = part.get("inlineData") or part.get("inline_data")
            if inline and inline.get("data"):
                mime = inline.get("mimeType") or inline.get("mime_type") or "image/png"
                return base64.b64decode(inline["data"]), mime.split("/")[-1]
    raise HTTPException(502, "Gemini returned no image data")


async def _pollinations_request(prompt: str, token: str, model: str, seed: int) -> httpx.Response:
    url = _POLLINATIONS_URL.format(prompt=quote(prompt))
    params = {"width": 1024, "height": 768, "model": model, "seed": seed}
    async with _ipv4_client(180.0) as client:
        return await client.get(url, params=params, headers={"Authorization": f"Bearer {token}"})


def _is_image(resp: httpx.Response) -> bool:
    return resp.status_code == 200 and resp.headers.get("content-type", "").startswith("image/")


async def _generate_pollinations(prompt: str, token: str, model: str, fallback: str) -> tuple[bytes, str]:
    seed = random.randint(1, 2**31 - 1)
    resp = await _pollinations_request(prompt, token, model, seed)
    if resp.status_code == 402 and fallback and fallback != model:
        resp = await _pollinations_request(prompt, token, fallback, seed)
    if not _is_image(resp):
        if resp.status_code == 402:
            raise HTTPException(402, "The photo service is out of credit. Top up Pollinations, then try again.")
        raise HTTPException(502, f"Pollinations error {resp.status_code}: {resp.text[:200]}")
    ext = resp.headers["content-type"].split("/")[-1].split(";")[0] or "jpeg"
    return resp.content, ext


def _candidate_dir(recipe_id) -> Path:
    return get_app_dirs().TEMP_DIR / "fork-image-candidates" / str(recipe_id)


def _prune_old_candidates() -> None:
    root = get_app_dirs().TEMP_DIR / "fork-image-candidates"
    if not root.exists():
        return
    cutoff = time.time() - _CANDIDATE_TTL_SECONDS
    for path in root.glob("*/*"):
        if path.stat().st_mtime < cutoff:
            path.unlink(missing_ok=True)


@controller(router)
class ForkRecipeImageController(BaseUserController):
    def _provider(self, requested: str | None) -> str:
        gemini_key = getattr(self.settings, "GEMINI_API_KEY", "")
        pollinations_token = getattr(self.settings, "POLLINATIONS_TOKEN", "")
        provider = requested or ("gemini" if gemini_key else "pollinations" if pollinations_token else None)
        if provider == "gemini" and not gemini_key:
            provider = None
        if provider == "pollinations" and not pollinations_token:
            provider = None
        if provider is None:
            raise HTTPException(
                503,
                "No image-generation provider configured. Set GEMINI_API_KEY or POLLINATIONS_TOKEN.",
            )
        return provider

    async def _generate_one(self, provider: str, prompt: str) -> tuple[bytes, str]:
        if provider == "gemini":
            return await _generate_gemini(prompt, self.settings.GEMINI_API_KEY)
        return await _generate_pollinations(
            prompt,
            self.settings.POLLINATIONS_TOKEN,
            self.settings.POLLINATIONS_MODEL,
            self.settings.POLLINATIONS_FALLBACK_MODEL,
        )

    def _service(self) -> RecipeService:
        return RecipeService(self.repos, self.user, self.household, translator=self.translator)

    @router.post("/{slug}/generate-image", response_model=GenerateImageResponse, response_model_by_alias=True)
    async def generate_image(self, slug: str, body: GenerateImageRequest) -> GenerateImageResponse:
        """Generate an AI cover photo. With apply=true the image replaces the
        recipe's current one; with apply=false nothing is saved until a
        candidate is applied."""
        provider = self._provider(body.provider)
        service = self._service()
        recipe = service.get_one(slug)
        if recipe is None:
            raise HTTPException(404, f"Recipe '{slug}' not found")

        prompt = _build_prompt(recipe, body.visual, body.style)

        if body.apply:
            image_bytes, ext = await self._generate_one(provider, prompt)
            new_version = service.update_recipe_image(slug, image_bytes, ext)
            return GenerateImageResponse(image=str(new_version), provider=provider, prompt=prompt)

        # One at a time: the image service reserves the full price of each request up
        # front, so parallel requests fail on a small balance.
        images: list[tuple[bytes, str]] = []
        first_error: Exception | None = None
        started = time.monotonic()
        for _ in range(body.count):
            if images and time.monotonic() - started > _CANDIDATE_BUDGET_SECONDS:
                break
            try:
                images.append(await self._generate_one(provider, prompt))
            except Exception as exc:
                first_error = first_error or exc
        if not images:
            if isinstance(first_error, HTTPException):
                raise first_error
            raise HTTPException(502, f"Image generation failed: {first_error}")

        _prune_old_candidates()
        folder = _candidate_dir(recipe.id)
        folder.mkdir(parents=True, exist_ok=True)
        candidates = []
        for image_bytes, ext in images:
            candidate_id = uuid.uuid4().hex
            (folder / f"{candidate_id}.{ext}").write_bytes(image_bytes)
            encoded = base64.b64encode(image_bytes).decode()
            candidates.append(ImageCandidate(id=candidate_id, data_url=f"data:image/{ext};base64,{encoded}"))
        return GenerateImageResponse(image=None, provider=provider, prompt=prompt, candidates=candidates)

    @router.post("/{slug}/image-candidates/{candidate_id}/apply", response_model=ApplyCandidateResponse)
    def apply_candidate(self, slug: str, candidate_id: str) -> ApplyCandidateResponse:
        """Set a generated candidate as the recipe image."""
        if not _CANDIDATE_ID.match(candidate_id):
            raise HTTPException(404, "Image option not found")
        service = self._service()
        recipe = service.get_one(slug)
        if recipe is None:
            raise HTTPException(404, f"Recipe '{slug}' not found")
        matches = list(_candidate_dir(recipe.id).glob(f"{candidate_id}.*"))
        if not matches:
            raise HTTPException(404, "Image option not found or expired; generate new options")
        path = matches[0]
        new_version = service.update_recipe_image(slug, path.read_bytes(), path.suffix.lstrip("."))
        for leftover in _candidate_dir(recipe.id).iterdir():
            leftover.unlink(missing_ok=True)
        return ApplyCandidateResponse(image=str(new_version))

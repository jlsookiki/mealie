"""
Public link-preview card for a shared recipe, served at
/api/fork/share/{token}/card.jpg and named as og:image on the share page.

Anyone holding the share link can fetch it, the same as the shared recipe
itself. Cards are cached beside the recipe and redrawn when anything shown on
them changes.
"""

import hashlib
import re
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from pydantic import UUID4
from sqlalchemy.orm.session import Session

from mealie.db.db_setup import generate_session
from mealie.repos.all_repositories import get_repositories
from mealie.schema.recipe import Recipe
from mealie.schema.recipe.recipe_image_types import RecipeImageTypes
from mealie.schema.recipe.recipe_share_token import RecipeShareToken

from .share_card_render import ShareCard, render_share_card

# Bump when the card's look changes, so every cached card is redrawn.
CARD_VERSION = "1"

router = APIRouter(prefix="/fork/share")

_UNITS = ((r"\bhours?\b", "hr"), (r"\bhrs?\b", "hr"), (r"\bminutes?\b", "min"), (r"\bmins\b", "min"))


def _short_time(value: str | None) -> str:
    text = (value or "").strip()
    for pattern, short in _UNITS:
        text = re.sub(pattern, short, text, flags=re.IGNORECASE)
    return text


def _number(value: float) -> str:
    return str(int(value)) if float(value).is_integer() else f"{value:g}"


def card_details(recipe: Recipe) -> str:
    """'Serves 4 · 15 min prep · 30 min cook', using whatever the recipe has."""
    parts: list[str] = []
    if recipe.recipe_servings and recipe.recipe_servings > 0:
        parts.append(f"Serves {_number(recipe.recipe_servings)}")

    total = _short_time(recipe.total_time)
    prep = _short_time(recipe.prep_time)
    cook = _short_time(recipe.cook_time or recipe.perform_time)
    if prep and cook:
        parts += [f"{prep} prep", f"{cook} cook"]
    elif total or prep or cook:
        parts.append(total or prep or cook)

    # Without servings, the yield ("about 24 fingers") says how much it makes
    if not (recipe.recipe_servings and recipe.recipe_servings > 0):
        quantity = recipe.recipe_yield_quantity or 0
        yield_text = (recipe.recipe_yield or "").strip()
        if quantity > 0:
            yield_text = f"{_number(quantity)} {yield_text}".strip()
        if yield_text:
            parts.append(yield_text)
    return " · ".join(parts)


def card_labels(recipe: Recipe) -> list[str]:
    seen: set[str] = set()
    labels: list[str] = []
    for item in [*(recipe.recipe_category or []), *(recipe.tags or [])]:
        name = (item.name or "").strip()
        if name and name.lower() not in seen:
            seen.add(name.lower())
            labels.append(name)
    return labels


def build_card(recipe: Recipe) -> ShareCard:
    photo = recipe.image_dir / RecipeImageTypes.original.value if recipe.image else None
    return ShareCard(
        title=recipe.name or "Recipe",
        labels=card_labels(recipe),
        details=card_details(recipe),
        photo=photo,
    )


def card_version(recipe: Recipe) -> str:
    """Changes whenever anything drawn on the card does (photo, name, labels, details)."""
    card = build_card(recipe)
    key = "\n".join([CARD_VERSION, str(recipe.image or ""), card.title, "|".join(card.labels), card.details])
    return hashlib.sha256(key.encode()).hexdigest()[:16]


def card_file(recipe: Recipe) -> Path:
    """The cached card for this recipe, drawn first if it's missing or stale."""
    folder = recipe.directory / "share-card"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{card_version(recipe)}.jpg"
    if not path.is_file():
        # A private temp name, so two requests drawing at once never share a half-written file
        tmp = folder / f".{uuid4().hex}.tmp"
        tmp.write_bytes(render_share_card(build_card(recipe)))
        tmp.replace(path)
        for old in folder.glob("*.jpg"):
            if old != path:
                old.unlink(missing_ok=True)
    return path


def live_share_token(session: Session, token_id: UUID4 | str) -> RecipeShareToken | None:
    """The share token if it exists and hasn't expired."""
    db = get_repositories(session, group_id=None, household_id=None)
    token = db.recipe_share_tokens.get_one(token_id)
    if token is None or token.is_expired:
        return None
    return token


@router.get("/{token_id}/card.jpg", include_in_schema=False)
def get_share_card(token_id: UUID4, session: Session = Depends(generate_session)) -> FileResponse:
    token = live_share_token(session, token_id)
    if token is None:
        raise HTTPException(status_code=404, detail="Share link not found")
    return FileResponse(
        card_file(token.recipe),
        media_type="image/jpeg",
        headers={"Cache-Control": "public, max-age=3600"},
    )

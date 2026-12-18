import io
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from bs4 import BeautifulSoup
from fastapi.testclient import TestClient
from PIL import Image

from mealie.routes import spa
from mealie.routes.fork import share_card
from mealie.schema.recipe.recipe import Recipe
from mealie.schema.recipe.recipe_share_token import RecipeShareTokenSave
from tests.utils.factories import random_string
from tests.utils.fixture_schemas import TestUser


@pytest.fixture(autouse=True)
def set_spa_contents():
    spa.__contents = "<!DOCTYPE html><html><head><title>Mealie</title></head><body></body></html>"


def _recipe(user: TestUser) -> Recipe:
    return user.repos.recipes.create(Recipe(user_id=user.user_id, group_id=user.group_id, name=random_string()))


def _token(user: TestUser, recipe: Recipe, expires_in: timedelta = timedelta(days=30)):
    return user.repos.recipe_share_tokens.create(
        RecipeShareTokenSave(recipe_id=recipe.id, group_id=user.group_id, expires_at=datetime.now(UTC) + expires_in)
    )


def _card_url(token_id) -> str:
    return f"/api/fork/share/{token_id}/card.jpg"


def test_card_is_public_and_cached(api_client: TestClient, unique_user: TestUser):
    recipe = _recipe(unique_user)
    token = _token(unique_user, recipe)

    # No auth header: anyone holding the link can load its preview
    response = api_client.get(_card_url(token.id))
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/jpeg"
    assert Image.open(io.BytesIO(response.content)).size == (1200, 630)

    cached = list((recipe.directory / "share-card").glob("*.jpg"))
    assert len(cached) == 1

    # Renaming the recipe redraws the card and drops the stale one
    recipe.name = random_string()
    unique_user.repos.recipes.update(recipe.slug, recipe)
    assert api_client.get(_card_url(token.id)).status_code == 200
    after = list((recipe.directory / "share-card").glob("*.jpg"))
    assert len(after) == 1 and after != cached


def test_card_needs_a_live_token(api_client: TestClient, unique_user: TestUser):
    recipe = _recipe(unique_user)
    expired = _token(unique_user, recipe, expires_in=timedelta(days=-1))

    assert api_client.get(_card_url(expired.id)).status_code == 404
    assert api_client.get(_card_url(uuid4())).status_code == 404
    assert api_client.get(_card_url("not-a-token")).status_code == 422


@pytest.mark.asyncio
async def test_share_page_previews_the_card_and_names_the_share_link(unique_user: TestUser):
    group = unique_user.repos.groups.get_by_slug_or_id(unique_user.group_id)
    assert group
    recipe = _recipe(unique_user)
    token = _token(unique_user, recipe)

    response = await spa.serve_shared_recipe_with_meta(group.slug, str(token.id), session=unique_user.repos.session)
    assert response.status_code == 200
    soup = BeautifulSoup(response.body.decode(), "lxml")

    def meta(prop: str) -> str:
        tag = soup.find("meta", property=prop)
        assert tag, prop
        return tag["content"]

    version = share_card.card_version(recipe)
    assert meta("og:image").endswith(f"/api/fork/share/{token.id}/card.jpg?v={version}")
    assert meta("twitter:image") == meta("og:image")
    assert meta("og:url").endswith(f"/g/{group.slug}/shared/r/{token.id}")
    assert meta("og:image:width") == "1200"
    assert meta("og:image:height") == "630"
    assert meta("og:title") == recipe.name
    assert soup.title and soup.title.string == recipe.name


@pytest.mark.asyncio
async def test_share_page_is_gone_once_the_link_expires(unique_user: TestUser):
    group = unique_user.repos.groups.get_by_slug_or_id(unique_user.group_id)
    assert group
    token = _token(unique_user, _recipe(unique_user), expires_in=timedelta(days=-1))

    response = await spa.serve_shared_recipe_with_meta(group.slug, str(token.id), session=unique_user.repos.session)
    assert response.status_code == 404


def test_private_recipe_page_keeps_its_own_preview(unique_user: TestUser):
    recipe = _recipe(unique_user)
    page = BeautifulSoup(spa.content_with_meta("home", recipe), "lxml")
    assert "/api/fork/share/" not in str(page)
    assert page.find("meta", property="og:url")["content"].endswith(f"/g/home/r/{recipe.slug}")

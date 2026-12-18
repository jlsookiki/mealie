import io

from PIL import Image

from mealie.routes.fork.share_card import card_details, card_labels
from mealie.routes.fork.share_card_render import ShareCard, fit_title, render_share_card
from mealie.schema.recipe.recipe import Recipe, RecipeCategory, RecipeTag


def _recipe(**kwargs) -> Recipe:
    return Recipe(name="Test", **kwargs)


def test_details_prefer_servings_and_split_times():
    recipe = _recipe(recipe_servings=4, prep_time="15 minutes", cook_time="1 hour", recipe_yield="2 loaves")
    assert card_details(recipe) == "Serves 4 · 15 min prep · 1 hr cook"


def test_details_use_yield_when_there_are_no_servings():
    recipe = _recipe(prep_time="15 minutes", cook_time="30 minutes", recipe_yield="about 24 fingers")
    assert card_details(recipe) == "15 min prep · 30 min cook · about 24 fingers"


def test_details_use_a_single_time_and_yield_quantity():
    recipe = _recipe(total_time="45 Minutes", recipe_yield_quantity=12, recipe_yield="muffins")
    assert card_details(recipe) == "45 min · 12 muffins"


def test_details_empty_when_the_recipe_has_none():
    assert card_details(_recipe()) == ""


def test_labels_are_categories_then_tags_without_repeats():
    recipe = _recipe(
        recipe_category=[RecipeCategory(name="Dinners", slug="dinners")],
        tags=[RecipeTag(name="dinners", slug="dinners-tag"), RecipeTag(name="Chicken", slug="chicken")],
    )
    assert card_labels(recipe) == ["Dinners", "Chicken"]


def _as_image(data: bytes) -> Image.Image:
    image = Image.open(io.BytesIO(data))
    assert image.format == "JPEG"
    return image


def test_renders_a_large_preview_card_without_a_photo():
    image = _as_image(render_share_card(ShareCard(title="Oat Congee", labels=["Breakfast"], details="Serves 2")))
    assert image.size == (1200, 630)


def test_renders_over_the_recipe_photo(tmp_path):
    photo = tmp_path / "original.webp"
    Image.new("RGB", (800, 800), (200, 40, 40)).save(photo, "WEBP")
    image = _as_image(render_share_card(ShareCard(title="Red Soup", photo=photo))).convert("RGB")
    assert image.size == (1200, 630)
    # The photo shows through above the shaded band at the bottom
    r, g, b = image.getpixel((600, 260))
    assert r > 150 and g < 90 and b < 90


def test_unreadable_photo_falls_back_to_the_plain_card(tmp_path):
    photo = tmp_path / "original.webp"
    photo.write_bytes(b"not an image")
    assert _as_image(render_share_card(ShareCard(title="Soup", photo=photo))).size == (1200, 630)


def test_long_titles_stay_on_two_lines():
    title = "Spicy Harissa-Honey Chicken Thighs with Crispy Smashed Potatoes and a Lemony Yogurt Herb Sauce"
    font, lines = fit_title(title, 900)
    assert len(lines) == 2
    assert lines[-1].endswith("…")
    assert all(font.getlength(line) <= 900 for line in lines)

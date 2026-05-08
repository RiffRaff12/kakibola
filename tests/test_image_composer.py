import pytest
from pathlib import Path
from PIL import Image
from src.image_composer import compose

GROUP_PHOTO = Path("group/20260505_220128(0).jpg")
LOGO = Path("assets/KakiBola_Primary_Linear_noBG.png")
OUTPUT_SIZE = (1350, 1080)


@pytest.fixture
def output_path(tmp_path):
    return tmp_path / "session.jpg"


def test_output_dimensions_are_1350x1080(output_path):
    compose(GROUP_PHOTO, LOGO, 42, output_path)
    with Image.open(output_path) as img:
        assert img.size == OUTPUT_SIZE


def test_output_is_saved_to_given_path(output_path):
    compose(GROUP_PHOTO, LOGO, 42, output_path)
    assert output_path.exists()


def test_compose_returns_output_path(output_path):
    result = compose(GROUP_PHOTO, LOGO, 42, output_path)
    assert result == output_path


def test_logo_region_at_top_is_non_uniform(output_path):
    compose(GROUP_PHOTO, LOGO, 42, output_path)
    with Image.open(output_path) as img:
        # Top strip where logo is placed — pixels should vary (not blank background)
        top_strip = img.crop((0, 0, 1350, 200))
        pixels = list(top_strip.getdata())
        assert len(set(pixels)) > 10


def test_bottom_text_region_differs_from_plain_photo(output_path, tmp_path):
    # Compose with session number — bottom region should differ from a plain scaled photo
    compose(GROUP_PHOTO, LOGO, 42, output_path)
    with Image.open(output_path) as composed:
        bottom_composed = list(composed.crop((300, 880, 1050, 1060)).getdata())

    plain_path = tmp_path / "plain.jpg"
    with Image.open(GROUP_PHOTO) as src:
        scaled = src.resize(OUTPUT_SIZE, Image.LANCZOS)
        scaled.save(plain_path)
    with Image.open(plain_path) as plain:
        bottom_plain = list(plain.crop((300, 880, 1050, 1060)).getdata())

    assert bottom_composed != bottom_plain


def test_different_session_numbers_produce_different_text_regions(tmp_path):
    out42 = tmp_path / "s42.jpg"
    out99 = tmp_path / "s99.jpg"
    compose(GROUP_PHOTO, LOGO, 42, out42)
    compose(GROUP_PHOTO, LOGO, 99, out99)
    with Image.open(out42) as img42, Image.open(out99) as img99:
        region42 = list(img42.crop((300, 880, 1050, 1060)).getdata())
        region99 = list(img99.crop((300, 880, 1050, 1060)).getdata())
    assert region42 != region99

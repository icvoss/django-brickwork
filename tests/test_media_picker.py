"""Media picker and media field (icvoss/brickwork docs/components/media-picker.md).

The picker is a fieldset of native radios (or checkboxes) styled as asset
cards; the field is the read-back half placed beside a host's hidden input.
These tests pin the no-JS floor (real inputs, real links), the accessible
names, the selection contract and the tag argument validation.
"""

from __future__ import annotations

import pytest
from django.template import Context, Template
from django.template.exceptions import TemplateSyntaxError
from django.template.loader import render_to_string


def _render(src: str, **ctx: object) -> str:
    return Template("{% load brickwork_components %}" + src).render(Context(ctx))


_ASSETS = [
    {"value": 1, "name": "Hero", "thumbnail_url": "/m/1.jpg", "alt": "Shop front at dusk", "meta": "JPG, 240 KB"},
    {"value": 2, "name": "Spec sheet", "icon": "document", "meta": "PDF"},
    {"value": 3, "name": "Banner", "thumbnail_url": "/m/3.jpg", "disabled": True},
]


def test_picker_is_a_fieldset_of_native_radios_named_by_its_legend() -> None:
    out = _render('{% bw_media_picker assets label="Choose an image" %}', assets=_ASSETS)
    assert '<fieldset class="bw-media-picker">' in out
    assert '<legend class="bw-media-picker__legend">Choose an image</legend>' in out
    assert out.count('type="radio"') == 3
    assert out.count('name="asset_id"') == 3
    assert '<label class="bw-media-picker__option" for="bw-media-picker-1">' in out
    assert 'id="bw-media-picker-1"' in out
    assert "display:none" not in out.replace(" ", "")


def test_picker_image_alt_falls_back_to_name_and_documents_show_icon_and_name() -> None:
    out = _render('{% bw_media_picker assets label="Choose" %}', assets=_ASSETS)
    assert 'alt="Shop front at dusk"' in out
    assert 'alt="Banner"' in out
    assert '<span class="bw-media-picker__name">Spec sheet</span>' in out
    assert '<span class="bw-media-picker__meta">PDF</span>' in out
    assert '<span class="bw-media-picker__check" aria-hidden="true">' in out


def test_picker_selected_checks_the_matching_option() -> None:
    out = _render('{% bw_media_picker assets label="Choose" selected=2 %}', assets=_ASSETS)
    assert out.count("checked") == 1
    second = out.split('id="bw-media-picker-2"')[1].split(">")[0]
    assert "checked" in second


def test_picker_multiple_uses_checkboxes_and_checks_every_selected_value() -> None:
    out = _render(
        '{% bw_media_picker assets label="Choose" multiple=True selected=sel %}', assets=_ASSETS, sel=["1", 2]
    )
    assert out.count('type="checkbox"') == 3
    assert out.count("checked") == 2


def test_picker_disabled_form_required_name_id_and_hidden_legend() -> None:
    out = _render(
        '{% bw_media_picker assets label="Choose" name="hero" form_id="pick" id="hero-picker" required=True '
        "label_hidden=True %}",
        assets=_ASSETS,
    )
    assert 'class="bw-media-picker__legend bw-visually-hidden"' in out
    assert out.count('name="hero"') == 3
    assert out.count('form="pick"') == 3
    assert out.count("required") == 3
    assert 'id="hero-picker-3"' in out
    third = out.split('id="hero-picker-3"')[1].split(">")[0]
    assert "disabled" in third


def test_picker_empty_states_distinguish_no_data_from_no_results() -> None:
    no_data = _render('{% bw_media_picker assets label="Choose" %}', assets=[])
    assert 'data-variant="no_data"' in no_data
    assert "No media yet" in no_data
    no_results = _render('{% bw_media_picker assets label="Choose" empty_variant="no_results" %}', assets=[])
    assert 'data-variant="no_results"' in no_results
    assert "No matching media" in no_results
    assert "Upload" not in no_results


def test_picker_empty_copy_overrides() -> None:
    out = _render(
        '{% bw_media_picker assets label="Choose" empty_heading="Library empty" empty_body="Add files first." %}',
        assets=[],
    )
    assert "Library empty" in out and "Add files first." in out


@pytest.mark.parametrize(
    ("src", "assets", "message"),
    [
        ('{% bw_media_picker assets label="" %}', _ASSETS, "non-empty label"),
        ('{% bw_media_picker assets label="Choose" name="" %}', _ASSETS, "non-empty name"),
        ('{% bw_media_picker assets label="Choose" %}', "nope", "must be a list or tuple"),
        ('{% bw_media_picker assets label="Choose" %}', [{"value": 1}], '"value" and "name"'),
        (
            '{% bw_media_picker assets label="Choose" %}',
            [{"value": 1, "name": "A"}, {"value": "1", "name": "B"}],
            "unique",
        ),
        ('{% bw_media_picker assets label="Choose" %}', [{"value": 1, "name": "A", "icon": "nope"}], "registered"),
        ('{% bw_media_picker assets label="Choose" selected=sel %}', _ASSETS, "multiple=False"),
        ('{% bw_media_picker assets label="Choose" empty_variant="none" %}', [], "empty_variant must be one of"),
    ],
)
def test_picker_validation(src: str, assets: object, message: str) -> None:
    with pytest.raises(TemplateSyntaxError, match=message):
        _render(src, assets=assets, sel=[1, 2])


def test_picker_include_validates_empty_variant() -> None:
    with pytest.raises(TemplateSyntaxError, match="empty_variant"):
        render_to_string(
            "brickwork/components/_media_picker.html", {"label": "Choose", "assets": [], "empty_variant": "nothing"}
        )


# --- bw_media_field ------------------------------------------------------------


def test_field_empty_offers_choose_as_a_real_link() -> None:
    out = _render('{% bw_media_field label="Hero image" choose_href="/media/pick/?field=id_hero" %}')
    assert 'role="group" aria-labelledby="bw-media-field-label"' in out
    assert '<span class="bw-field__label" id="bw-media-field-label">Hero image</span>' in out
    assert "Nothing selected" in out
    assert 'href="/media/pick/?field=id_hero"' in out
    assert ">Choose<" in out
    assert "hx-get" not in out
    assert "Clear" not in out
    assert "<input" not in out


def test_field_selected_shows_preview_change_and_clear() -> None:
    out = _render(
        '{% bw_media_field label="Hero image" choose_href="/pick/" asset=asset clear_href="?id_hero=" id="id_hero" %}',
        asset={"name": "Hero", "thumbnail_url": "/m/1.jpg"},
    )
    assert '<img class="bw-media-field__thumb" src="/m/1.jpg" alt="Hero">' in out
    assert '<span class="bw-media-field__name">Hero</span>' in out
    assert ">Change<" in out
    assert 'href="?id_hero="' in out and ">Clear<" in out
    assert 'id="id_hero-label"' in out


def test_field_hx_target_enhances_the_choose_link() -> None:
    out = _render('{% bw_media_field label="Hero" choose_href="/pick/" hx_target="#bw-modal-root" %}')
    assert 'href="/pick/" hx-get="/pick/" hx-target="#bw-modal-root" hx-swap="innerHTML"' in out


def test_field_errors_and_help_are_described_and_announced() -> None:
    out = _render(
        '{% bw_media_field label="Hero" choose_href="/pick/" help_text="JPG or PNG" errors=errors required=True %}',
        errors=["Choose an image from this site."],
    )
    assert "bw-field--invalid" in out
    assert 'aria-describedby="bw-media-field-help bw-media-field-errors"' in out
    assert '<div class="bw-field__errors" id="bw-media-field-errors" role="alert">' in out
    assert "Choose an image from this site." in out
    assert '<span class="bw-field__required" aria-hidden="true">*</span>' in out


def test_field_document_asset_uses_icon_and_name() -> None:
    out = _render(
        '{% bw_media_field label="Brochure" choose_href="/pick/" asset=asset %}', asset={"name": "Brochure.pdf"}
    )
    assert "bw-media-field__icon" in out
    assert "Brochure.pdf" in out


@pytest.mark.parametrize(
    ("src", "message"),
    [
        ('{% bw_media_field label="" choose_href="/pick/" %}', "non-empty label"),
        ('{% bw_media_field label="Hero" choose_href="" %}', "choose_href"),
        ('{% bw_media_field label="Hero" choose_href="/pick/" asset="x" %}', "must be a mapping"),
        ('{% bw_media_field label="Hero" choose_href="/pick/" asset=nameless %}', 'non-empty "name"'),
        ('{% bw_media_field label="Hero" choose_href="/pick/" errors="bad" %}', "list of error strings"),
    ],
)
def test_field_validation(src: str, message: str) -> None:
    with pytest.raises(TemplateSyntaxError, match=message):
        _render(src, nameless={"thumbnail_url": "/x.jpg"})

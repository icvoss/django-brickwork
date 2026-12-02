"""Appearance grammar: closed vocabularies and {% bw_options %} (#534)."""

from __future__ import annotations

import pytest
from django.template import Context, Template
from django.template.exceptions import TemplateSyntaxError

from brickwork.appearance import (
    ELEVATIONS,
    FOOTER_RECIPES,
    HEADER_RECIPES,
    MEDIA_RECIPES,
    RADII,
    SIZE_STEPS,
    SURFACES,
    validate_options,
)


def test_validate_options_accepts_every_closed_value() -> None:
    validate_options(
        component="test",
        surface="inverse",
        elevation="2",
        radius="xl",
        header_recipe="accent",
        footer_recipe="actions",
        media_recipe="bleed",
        band="tint",
        width="bleed",
        tone="strong",
        spacing="lg",
        shape="square",
    )


def test_validate_options_accepts_component_variant() -> None:
    validate_options(component="brickwork/components/_chip.html", variant="success", size="sm")
    validate_options(component="brickwork/components/_callout.html", variant="danger")
    validate_options(component="brickwork/components/_button_group.html", variant="segmented")


@pytest.mark.parametrize("size", ["xs", "sm", "md", "lg", "xl"])
def test_validate_options_accepts_every_chip_size_step(size: str) -> None:
    validate_options(component="brickwork/components/_chip.html", size=size)


def test_validate_options_rejects_chip_size_outside_the_five_steps() -> None:
    with pytest.raises(TemplateSyntaxError, match="size"):
        validate_options(component="brickwork/components/_chip.html", size="xxl")


def test_validate_options_skips_omitted_values() -> None:
    validate_options(component="test", surface="", elevation=None, header_recipe="  ")


@pytest.mark.parametrize(
    "axis,bad",
    [
        ("surface", "shiny"),
        ("elevation", "4"),
        ("radius", "full"),
        ("header_recipe", "dark"),
        ("footer_recipe", "toolbar"),
        ("media_recipe", "cover"),
    ],
)
def test_validate_options_raises_on_unknown_value(axis: str, bad: str) -> None:
    with pytest.raises(TemplateSyntaxError, match=axis):
        validate_options(component="card", **{axis: bad})


def test_validate_options_rejects_unknown_axis() -> None:
    with pytest.raises(TemplateSyntaxError, match="unknown appearance axis"):
        validate_options(component="card", colour="red")


def test_bw_options_tag_raises_on_unknown_surface() -> None:
    with pytest.raises(TemplateSyntaxError, match="surface"):
        Template("{% load brickwork_components %}{% bw_options surface=surface %}").render(Context({"surface": "neon"}))


def test_validate_options_accepts_data_table_definition_width() -> None:
    validate_options(component="brickwork/components/_data_table.html", width="full")
    validate_options(component="brickwork/components/_data_table.html", width="prose")


def test_validate_options_rejects_data_table_width_bleed() -> None:
    with pytest.raises(TemplateSyntaxError, match="width"):
        validate_options(component="brickwork/components/_data_table.html", width="bleed")


def test_bw_options_tag_is_quiet_when_valid() -> None:
    html = Template("{% load brickwork_components %}{% bw_options surface=surface elevation=elevation %}").render(
        Context({"surface": "raised", "elevation": "3"})
    )
    assert html == ""


def test_shared_vocabularies_match_appearance_doc_table() -> None:
    assert frozenset({"default", "raised", "tint", "inverse", "muted"}) == SURFACES
    assert frozenset({"0", "1", "2", "3"}) == ELEVATIONS
    assert SIZE_STEPS == ("xs", "sm", "md", "lg", "xl")
    assert frozenset({"default", "sm", "lg", "xl", "none"}) == RADII
    assert frozenset({"none", "plain", "bordered", "muted", "inverse", "accent"}) == HEADER_RECIPES
    assert frozenset({"none", "plain", "muted", "actions"}) == FOOTER_RECIPES
    assert frozenset({"none", "bleed", "inset", "icon"}) == MEDIA_RECIPES

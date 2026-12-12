"""bw_page_option: closed options of brickwork/layout/page.html (icvoss/brickwork#386)."""

from __future__ import annotations

import pytest
from django.template import Context, Template, TemplateSyntaxError

from brickwork.templatetags.brickwork_components import PAGE_LAYOUT_OPTIONS, bw_page_option


def render(source: str) -> str:
    return Template("{% load brickwork_components %}" + source).render(Context())


@pytest.mark.parametrize(
    ("option", "value"),
    [(option, value) for option, values in PAGE_LAYOUT_OPTIONS.items() for value in values],
)
def test_every_allowed_value_passes_through(option: str, value: str) -> None:
    assert bw_page_option(value, option) == value


def test_surrounding_whitespace_from_a_block_is_ignored() -> None:
    html = render("{% filter bw_page_option:'start_sidebar_style' %}\n  full\n{% endfilter %}")
    assert html == "full"


def test_unknown_value_raises_naming_the_allowed_set() -> None:
    with pytest.raises(TemplateSyntaxError, match="start_sidebar_style='wide' is not one of inset, full"):
        render("{% filter bw_page_option:'start_sidebar_style' %}wide{% endfilter %}")


def test_unknown_option_raises() -> None:
    with pytest.raises(TemplateSyntaxError, match="unknown option 'colour'"):
        bw_page_option("red", "colour")


def test_first_value_is_the_default_the_template_writes() -> None:
    assert PAGE_LAYOUT_OPTIONS["start_sidebar_style"][0] == "inset"
    assert PAGE_LAYOUT_OPTIONS["end_sidebar_style"][0] == "inset"
    assert PAGE_LAYOUT_OPTIONS["sticky_sidebars"][0] == "on"
    assert PAGE_LAYOUT_OPTIONS["main_width"][0] == "page"
    assert PAGE_LAYOUT_OPTIONS["page_width"][0] == "full"


def test_page_width_accepts_contained_and_rejects_others() -> None:
    assert render("{% filter bw_page_option:'page_width' %}contained{% endfilter %}") == "contained"
    with pytest.raises(TemplateSyntaxError, match="page_width='wide' is not one of full, contained"):
        render("{% filter bw_page_option:'page_width' %}wide{% endfilter %}")


def test_sidebar_roles_default_to_complementary_and_accept_navigation() -> None:
    assert PAGE_LAYOUT_OPTIONS["start_sidebar_role"] == ("complementary", "navigation")
    assert PAGE_LAYOUT_OPTIONS["end_sidebar_role"] == ("complementary", "navigation")
    with pytest.raises(
        TemplateSyntaxError, match="start_sidebar_role='banner' is not one of complementary, navigation"
    ):
        render("{% filter bw_page_option:'start_sidebar_role' %}banner{% endfilter %}")

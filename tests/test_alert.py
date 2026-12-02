"""Direct render tests for _alert.html's block naming (STA-008/009, ADR-077 SS4).

Covers the concise `body` block (prefixed alert_body removed in 4.0.0): a
filled body renders, and an unfilled body block emits no extra markup.
"""

from __future__ import annotations

import pytest
from django.template import Context, Template
from django.template.exceptions import TemplateSyntaxError


def _extend(blocks: str, **ctx: object) -> str:
    source = "{% extends 'brickwork/components/_alert.html' %}{% load i18n brickwork_icons %}" + blocks
    return Template(source).render(Context(ctx))


def test_body_block_renders() -> None:
    out = _extend("{% block body %}BODY-SENTINEL{% endblock %}")
    assert "BODY-SENTINEL" in out


def test_deprecated_alert_body_block_no_longer_renders() -> None:
    out = _extend("{% block alert_body %}LEGACY-SENTINEL{% endblock %}")
    assert "LEGACY-SENTINEL" not in out


def test_legacy_alert_body_fill_is_discarded_when_body_is_filled() -> None:
    out = _extend("{% block body %}BODY-SENTINEL{% endblock %}{% block alert_body %}LEGACY-SENTINEL{% endblock %}")
    assert "BODY-SENTINEL" in out
    assert "LEGACY-SENTINEL" not in out


def test_neither_block_filled_emits_no_extra_markup() -> None:
    out = _extend("", variant="info", title="Heads up", message="Something happened.")
    assert "Heads up" in out
    assert "Something happened." in out


# --- icvoss/django-brickwork#476 / ADR-097: include-path variant allow= --------


def _on_star_attrs(html: str) -> list[tuple[str, str]]:
    from html.parser import HTMLParser

    class _Finder(HTMLParser):
        def __init__(self) -> None:
            super().__init__()
            self.found: list[tuple[str, str]] = []

        def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
            self.found.extend((tag, name) for name, _value in attrs if name.startswith("on"))

    parser = _Finder()
    parser.feed(html)
    return parser.found


def _include_alert(**ctx: object) -> str:
    from django.template.loader import render_to_string

    return render_to_string("brickwork/components/_alert.html", ctx)


def test_include_path_variant_mark_safed_payload_cannot_break_out() -> None:
    from django.utils.safestring import mark_safe

    # @bwui 0.1.18 (icvoss/brickwork#320): the template validates variant itself,
    # so the payload is refused before any markup is produced.
    attack = mark_safe('a" onclick="alert(1)')
    with pytest.raises(TemplateSyntaxError, match="variant="):
        _include_alert(variant=attack, title="t", message="m")


def test_include_path_unrecognised_variant_raises_template_syntax_error() -> None:
    # icvoss/brickwork#320: _alert.html validates variant itself through {% bw_options %}.
    with pytest.raises(TemplateSyntaxError, match="not-real"):
        _include_alert(variant="not-real", title="t", message="m")


def test_include_path_success_variant_still_emits_its_literal() -> None:
    out = _include_alert(variant="success", title="t", message="m")
    assert "bw-alert--success" in out


# --- icvoss/django-brickwork#778: action_label + action_href pair -----------


def _tag(snippet: str, **ctx: object) -> str:
    return Template("{% load brickwork_components %}" + snippet).render(Context(ctx))


def test_alert_action_renders_one_link_inside_the_body_column() -> None:
    out = _tag('{% bw_alert "Usage is high." action_label="Upgrade" action_href="/billing/plans/" %}')
    assert out.count('class="bw-alert__action"') == 1
    assert 'href="/billing/plans/"' in out
    assert '<span class="bw-btn__label">Upgrade</span>' in out
    body = out[out.index('class="bw-alert__body"') :]
    assert body.index("Usage is high.") < body.index("bw-alert__action")


def test_alert_without_an_action_emits_none_of_its_markup() -> None:
    out = _tag('{% bw_alert "Usage is high." %}')
    assert "bw-alert__action" not in out
    assert out == _tag('{% bw_alert "Usage is high." action_label="" action_href="" %}')


def test_alert_action_values_are_stripped_and_a_blank_pair_is_neither() -> None:
    assert 'href="/up/"' in _tag('{% bw_alert "m" action_label="  Upgrade " action_href=" /up/ " %}')
    assert "bw-alert__action" not in _tag('{% bw_alert "m" action_label="  " action_href=" " %}')


def test_alert_action_href_is_escaped_into_the_attribute() -> None:
    out = _tag('{% bw_alert "m" action_label="Go" action_href=u %}', u='/x/" onclick="alert(1)')
    assert 'onclick="alert(1)"' not in out
    assert "&quot;" in out


@pytest.mark.parametrize(
    ("kwargs", "given", "missing"),
    [
        ('action_label="Upgrade"', "action_label", "action_href"),
        ('action_href="/plans/"', "action_href", "action_label"),
        ('action_label="Upgrade" action_href="  "', "action_label", "action_href"),
    ],
)
def test_alert_action_pair_must_be_both_or_neither(kwargs: str, given: str, missing: str) -> None:
    with pytest.raises(TemplateSyntaxError, match=f"{given}= was given without {missing}="):
        _tag(f'{{% bw_alert "m" {kwargs} %}}')

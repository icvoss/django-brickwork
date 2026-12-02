"""Tag render targets share one closed-option table with their tags.

icvoss/django-brickwork#800, the Python half of icvoss/brickwork#320. ADR-060
section 2: a closed option set is validated, and the tag and an ``{% include %}``
of the same template must agree about which values are in it.

Three things are pinned here:

* the registered sets in ``appearance.COMPONENT_OPTIONS`` (an independent literal
  copy, so a drifting constant is caught), and that the tags validate from those
  very objects rather than private copies;
* the tag path: one invalid value per closed option raises ``TemplateSyntaxError``
  naming the option and the allowed set, and valid values render;
* the include path. The templates call ``{% bw_options %}`` once icvoss/brickwork#320
  is synced, and ``test_synced_template_calls_are_accepted`` renders the exact
  calls that sync will add, so the sync is proven safe before it happens.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from django.template import Context, Template, engines
from django.template.exceptions import TemplateSyntaxError
from django.template.loader import get_template, render_to_string
from django.test import override_settings

from brickwork.appearance import (
    COMPONENT_OPTIONS,
    NAV_ORIENTATIONS,
    PLACEMENTS,
    validate_options,
)
from brickwork.models import NavItem
from brickwork.templatetags import brickwork_components, brickwork_interactions, brickwork_theming

_ALERT = "brickwork/components/_alert.html"
_BUTTON = "brickwork/components/_button.html"
_BADGE = "brickwork/components/_badge.html"
_TOAST = "brickwork/components/_toast.html"

# component -> axis -> the closed set, written out independently of appearance.py.
_EXPECTED: dict[str, dict[str, frozenset[str]]] = {
    _ALERT: {"variant": frozenset({"info", "success", "warning", "danger"})},
    _BUTTON: {
        "variant": frozenset({"primary", "secondary", "ghost", "danger"}),
        "size": frozenset({"xs", "sm", "md", "lg", "xl"}),
        "fit": frozenset({"auto", "fill"}),
        "type": frozenset({"button", "submit", "reset"}),
    },
    _BADGE: {
        "variant": frozenset({"neutral", "outline", "info", "success", "warning", "danger"}),
        "size": frozenset({"sm", "md"}),
    },
    _TOAST: {
        "variant": frozenset({"success", "warning", "danger", "info"}),
        "duration": frozenset({"short", "normal", "long", "persistent"}),
    },
}

# component -> axis -> one value outside the closed set.
_INVALID: list[tuple[str, str, str]] = [
    (_ALERT, "variant", "error"),
    (_BUTTON, "variant", "bogus"),
    (_BUTTON, "size", "huge"),
    (_BUTTON, "fit", "block"),
    (_BUTTON, "type", "bogus"),
    (_BADGE, "variant", "error"),
    (_BADGE, "size", "xl"),
    (_TOAST, "variant", "neutral"),
    (_TOAST, "duration", "forever"),
]


def _ids(rows: list[tuple[str, str, str]]) -> list[str]:
    return [f"{component.rsplit('/', 1)[-1]}:{axis}" for component, axis, _ in rows]


def _tag(src: str, **ctx: object) -> str:
    return Template("{% load brickwork_components brickwork_interactions %}" + src).render(Context(ctx))


# --- the registry ------------------------------------------------------------


@pytest.mark.parametrize("component", list(_EXPECTED))
def test_registered_sets_match_what_the_templates_and_tags_document(component: str) -> None:
    assert COMPONENT_OPTIONS[component] == _EXPECTED[component]


@pytest.mark.parametrize(("component", "axis", "bad"), _INVALID, ids=_ids(_INVALID))
def test_validate_options_rejects_one_invalid_value_per_closed_option(component: str, axis: str, bad: str) -> None:
    with pytest.raises(TemplateSyntaxError, match=axis) as caught:
        validate_options(component=component, **{axis: bad})
    assert bad in str(caught.value)


@pytest.mark.parametrize("component", list(_EXPECTED))
def test_validate_options_accepts_every_registered_value(component: str) -> None:
    for axis, values in _EXPECTED[component].items():
        for value in values:
            validate_options(component=component, **{axis: value})


def test_tags_validate_from_the_registered_objects_not_private_copies() -> None:
    button = COMPONENT_OPTIONS[_BUTTON]
    assert brickwork_components._BUTTON_VARIANTS is button["variant"]
    assert brickwork_components._BUTTON_FITS is button["fit"]
    assert brickwork_components._BUTTON_TYPES is button["type"]
    assert brickwork_components._ALERT_VARIANTS is COMPONENT_OPTIONS[_ALERT]["variant"]
    assert brickwork_components._BADGE_VARIANTS is COMPONENT_OPTIONS[_BADGE]["variant"]
    assert brickwork_interactions._TOAST_VARIANTS is COMPONENT_OPTIONS[_TOAST]["variant"]
    assert brickwork_interactions._TOAST_DURATIONS is COMPONENT_OPTIONS[_TOAST]["duration"]


def test_one_placements_set_serves_every_placement_tag() -> None:
    assert frozenset({"start", "end"}) == PLACEMENTS
    assert brickwork_interactions._DROPDOWN_PLACEMENTS is PLACEMENTS
    assert brickwork_components._VERSION_SWITCH_PLACEMENTS is PLACEMENTS
    assert brickwork_theming._PLACEMENTS is PLACEMENTS


# --- the tag path ------------------------------------------------------------

_TAG_CALLS: dict[tuple[str, str], str] = {
    (_ALERT, "variant"): '{% bw_alert "m" variant=bad %}',
    (_BUTTON, "variant"): '{% bw_button "x" variant=bad %}',
    (_BUTTON, "size"): '{% bw_button "x" size=bad %}',
    (_BUTTON, "fit"): '{% bw_button "x" fit=bad %}',
    (_BUTTON, "type"): '{% bw_button "x" type=bad %}',
    (_BADGE, "variant"): '{% bw_badge "x" variant=bad %}',
    (_TOAST, "variant"): '{% bw_toast "m" variant=bad %}',
    (_TOAST, "duration"): '{% bw_toast "m" variant="info" duration=bad %}',
}


# bw_badge takes no size= kwarg today (icvoss/django-brickwork#799), so that one
# axis has no tag call; its set is still registered from the template's header.
_TAG_INVALID = [row for row in _INVALID if (row[0], row[1]) in _TAG_CALLS]


@pytest.mark.parametrize(("component", "axis", "bad"), _TAG_INVALID, ids=_ids(_TAG_INVALID))
def test_tag_raises_naming_the_option_and_the_allowed_set(component: str, axis: str, bad: str) -> None:
    call = _TAG_CALLS[(component, axis)]
    with pytest.raises(TemplateSyntaxError) as caught:
        _tag(call, bad=bad)
    message = str(caught.value)
    assert axis in message
    assert bad in message
    assert str(sorted(_EXPECTED[component][axis])) in message


def test_bw_button_type_values_render_unchanged() -> None:
    for value in ("button", "submit", "reset"):
        assert f'type="{value}"' in _tag('{% bw_button "x" type=value %}', value=value)
    assert 'type="button"' in _tag('{% bw_button "x" %}')


def test_valid_tag_values_render() -> None:
    assert "bw-alert--warning" in _tag('{% bw_alert "m" variant="warning" %}')
    assert "bw-btn--ghost" in _tag('{% bw_button "x" variant="ghost" size="lg" fit="fill" %}')
    assert "bw-badge--outline" in _tag('{% bw_badge "x" variant="outline" %}')
    assert "bw-toast--success" in _tag('{% bw_toast "m" variant="success" duration="long" %}')


# --- bw_nav orientation: raise, never coerce ---------------------------------


def _nav(orientation: str) -> str:
    items = (NavItem(key="home", label="Home", external_url="https://example.com/"),)
    return Template("{% load brickwork_nav %}{% bw_nav items=items orientation=orientation %}").render(
        Context({"items": items, "orientation": orientation})
    )


@pytest.mark.parametrize("bad", ["diagonal", "Horizontal", "horizontl", "row"])
def test_bw_nav_raises_on_an_unknown_orientation(bad: str) -> None:
    with pytest.raises(TemplateSyntaxError) as caught:
        _nav(bad)
    message = str(caught.value)
    assert "orientation" in message
    assert bad in message
    assert str(sorted(NAV_ORIENTATIONS)) in message


def test_bw_nav_valid_orientations_render() -> None:
    assert "bw-nav__list--horizontal" in _nav("horizontal")
    assert "bw-nav__list--horizontal" not in _nav("vertical")


# --- the include path --------------------------------------------------------

_INCLUDE_BASE: dict[str, dict[str, object]] = {
    _ALERT: {"title": "t", "message": "m"},
    _BUTTON: {"label": "x", "type": "button"},
    _BADGE: {"label": "x"},
    _TOAST: {"message": "m", "id": "toast-1", "icon": "info", "variant": "info", "duration": "normal"},
}
_INCLUDE_INVALID = [row for row in _INVALID if row[1] != "type"]


def _template_validates_itself(component: str, axis: str) -> bool:
    """True once the synced template calls ``{% bw_options %}`` on this axis."""
    source = Path(get_template(component).origin.name).read_text(encoding="utf-8")
    marker = f'bw_options component="{component}"'
    if marker not in source:
        return False
    call = source.split(marker, 1)[1].split("%}", 1)[0]
    return f"{axis}=" in call


@pytest.mark.parametrize(("component", "axis", "bad"), _INCLUDE_INVALID, ids=_ids(_INCLUDE_INVALID))
def test_include_path_raises_for_an_invalid_value(component: str, axis: str, bad: str, request) -> None:
    # Strict xfail while icvoss/brickwork#320 is not yet synced into this wheel:
    # the vocabulary is registered here first, so the sync is safe. The marker is
    # derived from the shipped template, so it lifts itself the moment the sync
    # lands, and a template that validates but fails this test is a real failure.
    if not _template_validates_itself(component, axis):
        request.applymarker(
            pytest.mark.xfail(
                strict=True,
                reason="icvoss/brickwork#320 not yet synced: the render target does not call bw_options on this axis",
            )
        )
    context = {**_INCLUDE_BASE[component], axis: bad}
    with pytest.raises(TemplateSyntaxError) as caught:
        render_to_string(component, context)
    assert axis in str(caught.value)
    assert bad in str(caught.value)


@pytest.mark.parametrize(
    ("component", "context", "expected"),
    [
        (_ALERT, {"title": "t", "message": "m", "variant": "danger"}, "bw-alert--danger"),
        (
            _BUTTON,
            {"label": "x", "variant": "ghost", "size": "sm", "fit": "fill", "type": "submit"},
            "bw-btn--fit-fill",
        ),
        (_BADGE, {"label": "x", "variant": "outline", "size": "sm"}, "bw-badge--size-sm"),
        (_TOAST, {**_INCLUDE_BASE[_TOAST], "variant": "warning", "icon": "alert-triangle"}, "bw-toast--warning"),
    ],
    ids=["alert", "button", "badge", "toast"],
)
def test_include_path_valid_values_render_unchanged(component: str, context: dict, expected: str) -> None:
    assert expected in render_to_string(component, context)


# --- the synced templates, proven safe before the sync -----------------------

# The exact {% bw_options %} calls icvoss/brickwork#320 adds to each render
# target, with the context each template has at that point. Rendering them here
# proves the registered vocabularies accept every axis the templates name.
_SYNCED_CALLS: list[tuple[str, str, dict[str, object]]] = [
    (_ALERT, "variant=bw_alert_variant", {"bw_alert_variant": "info"}),
    (_BUTTON, "variant=variant size=size fit=fit", {"variant": "primary", "size": "md", "fit": "auto"}),
    (_BADGE, "variant=variant size=size", {"variant": "neutral", "size": "md"}),
    (_TOAST, "variant=variant duration=duration", {"variant": "info", "duration": "normal"}),
]


@pytest.mark.parametrize(("component", "args", "context"), _SYNCED_CALLS, ids=["alert", "button", "badge", "toast"])
def test_synced_template_calls_are_accepted(component: str, args: str, context: dict[str, object]) -> None:
    source = f'{{% load brickwork_components %}}{{% bw_options component="{component}" {args} %}}'
    assert Template(source).render(Context(context)) == ""
    # An omitted include value (Django resolves a missing variable to "") is skipped.
    blank = {key: "" for key in context}
    assert Template(source).render(Context(blank)) == ""


@pytest.mark.parametrize(("component", "args", "context"), _SYNCED_CALLS, ids=["alert", "button", "badge", "toast"])
def test_synced_template_calls_reject_an_unknown_value(component: str, args: str, context: dict[str, object]) -> None:
    source = f'{{% load brickwork_components %}}{{% bw_options component="{component}" {args} %}}'
    for pair in args.split():
        axis, variable = pair.split("=")
        with pytest.raises(TemplateSyntaxError, match=axis):
            Template(source).render(Context({**context, variable: "bogus"}))


# --- omitted values and string_if_invalid ------------------------------------

_MARKER_ENGINE = override_settings(
    TEMPLATES=[
        {
            "BACKEND": "django.template.backends.django.DjangoTemplates",
            "APP_DIRS": True,
            "DIRS": [],
            "OPTIONS": {"string_if_invalid": "INVALID_VARIABLE: %s"},
        }
    ]
)


@pytest.mark.parametrize(("component", "args", "context"), _SYNCED_CALLS, ids=["alert", "button", "badge", "toast"])
@_MARKER_ENGINE
def test_shipped_templates_normalise_an_unset_option_before_calling_bw_options(
    component: str, args: str, context: dict[str, object]
) -> None:
    # The shipped templates write `{% firstof x '' as x %}` before the call, so
    # an unset variable arrives as "" (omitted) even when the engine's
    # string_if_invalid would otherwise substitute a marker string, which is
    # outside every closed set. icvoss/brickwork#331 brings _badge, _button and
    # _toast in line with that; without the normalisation the marker raises.
    variables = [pair.split("=")[1] for pair in args.split()]
    normalise = "".join(f"{{% firstof {name} '' as {name} %}}" for name in variables)
    source = f'{{% load brickwork_components %}}{normalise}{{% bw_options component="{component}" {args} %}}'
    assert engines["django"].from_string(source).render({}) == ""
    bare = f'{{% load brickwork_components %}}{{% bw_options component="{component}" {args} %}}'
    with pytest.raises(TemplateSyntaxError, match="INVALID_VARIABLE"):
        engines["django"].from_string(bare).render({})


@_MARKER_ENGINE
def test_bw_badge_renders_under_string_if_invalid_with_the_vendored_template() -> None:
    html = engines["django"].from_string('{% load brickwork_components %}{% bw_badge "x" %}').render({})
    assert "INVALID_VARIABLE" not in html
    assert "bw-badge" in html

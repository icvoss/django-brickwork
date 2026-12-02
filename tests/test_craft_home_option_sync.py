"""The sync proof for the icvoss/brickwork ``{% bw_options %}`` calls.

icvoss/django-brickwork#800, the Python half of icvoss/brickwork#320. icvoss/brickwork
validates every documented closed option inside its own template:

    {% firstof x '' as x %}{% bw_options component="<its own path>" x=x %}

When this package vendors that release, every (template, axis) it names must be
known to ``appearance.validate_options``, or the vendored template raises
"unknown appearance axis" or "declares no size subset" at render time.

``tests/fixtures/craft_home_option_calls.json`` records every such pair with the
closed set the template header documents, and the icvoss/brickwork commit it was read
from. It is a checked-in fixture rather than a read of the sibling repository
because that checkout is not available on the CI runner. The vendor PR
regenerates it (``scripts/refresh_craft_home_option_calls.py`` lists what
changed), so a pair added upstream fails here loudly until it is registered.

Every assertion renders the real ``{% bw_options %}`` tag, the path an
``{% include %}`` of the vendored template takes.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from django.template import Context, Template
from django.template.exceptions import TemplateSyntaxError

from brickwork.appearance import COMPONENT_OPTIONS, OPTION_VOCABULARIES

_FIXTURE = json.loads((Path(__file__).parent / "fixtures" / "craft_home_option_calls.json").read_text("utf-8"))
_CALLS: dict[str, dict[str, list[str]]] = _FIXTURE["calls"]
_DIVERGENCES: dict[str, dict[str, dict[str, object]]] = _FIXTURE["known_divergences"]

_PAIRS: list[tuple[str, str]] = [(template, axis) for template, axes in sorted(_CALLS.items()) for axis in sorted(axes)]
_IDS = [f"{template.split('/', 1)[1]}:{axis}" for template, axis in _PAIRS]
_NOT_A_VALUE = "zz-not-a-documented-value"


def _is_divergent(template: str, axis: str) -> bool:
    return axis in _DIVERGENCES.get(template, {})


def _call(template: str, axis: str, value: str) -> str:
    # The axis name is a literal in the tag, exactly as the icvoss/brickwork templates write it.
    source = "{% load brickwork_components %}{% bw_options component=template " + axis + "=value %}"
    return Template(source).render(Context({"template": template, "value": value}))


def _registered(template: str, axis: str) -> frozenset[str] | None:
    return COMPONENT_OPTIONS.get(template, {}).get(axis) or OPTION_VOCABULARIES.get(axis)


def test_the_fixture_is_not_vacuous_and_records_its_source() -> None:
    assert len(_CALLS) >= 45
    assert len(_PAIRS) >= 100
    assert len(_FIXTURE["source"]["commit"]) == 40
    assert all(values for axes in _CALLS.values() for values in axes.values())


@pytest.mark.parametrize(("template", "axis"), _PAIRS, ids=_IDS)
def test_every_craft_home_pair_is_registered(template: str, axis: str) -> None:
    assert _registered(template, axis), (
        f"{template} {axis}= is validated by icvoss/brickwork but unknown here; "
        "register it in appearance.COMPONENT_OPTIONS (or OPTION_VOCABULARIES)"
    )


@pytest.mark.parametrize(("template", "axis"), _PAIRS, ids=_IDS)
def test_the_registered_set_is_the_set_the_header_documents(template: str, axis: str) -> None:
    documented = frozenset(_CALLS[template][axis])
    registered = _registered(template, axis)
    assert registered is not None
    if _is_divergent(template, axis):
        # A recorded disagreement must stay a real one: resolving it means
        # deleting the fixture entry in the same change.
        assert registered == frozenset(_DIVERGENCES[template][axis]["registered"])  # type: ignore[arg-type]
        assert registered != documented, f"{template} {axis}: divergence resolved, drop it from known_divergences"
    else:
        assert registered == documented


@pytest.mark.parametrize(("template", "axis"), _PAIRS, ids=_IDS)
def test_every_registered_value_renders_without_error(template: str, axis: str) -> None:
    registered = _registered(template, axis)
    assert registered is not None
    for value in sorted(registered):
        assert _call(template, axis, value) == ""


@pytest.mark.parametrize(("template", "axis"), _PAIRS, ids=_IDS)
def test_a_value_outside_the_set_raises(template: str, axis: str) -> None:
    with pytest.raises(TemplateSyntaxError) as caught:
        _call(template, axis, _NOT_A_VALUE)
    assert _NOT_A_VALUE in str(caught.value)


@pytest.mark.parametrize(("template", "axis"), _PAIRS, ids=_IDS)
def test_an_omitted_value_is_skipped(template: str, axis: str) -> None:
    # The templates pass `{% firstof x '' as x %}`, so an unset option arrives as "".
    assert _call(template, axis, "") == ""


@pytest.mark.parametrize(
    ("template", "axis"),
    [(template, axis) for template, axes in sorted(_DIVERGENCES.items()) for axis in sorted(axes)],
)
def test_a_documented_value_the_registry_does_not_accept_raises_until_resolved(template: str, axis: str) -> None:
    unaccepted = sorted(set(_CALLS[template][axis]) - set(_DIVERGENCES[template][axis]["registered"]))  # type: ignore[arg-type]
    assert unaccepted
    for value in unaccepted:
        with pytest.raises(TemplateSyntaxError, match=axis):
            _call(template, axis, value)

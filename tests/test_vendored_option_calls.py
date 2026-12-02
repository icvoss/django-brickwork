"""Every closed option a vendored template validates is registered here.

The vendored templates (``src/brickwork/templates`` and the marketing tree) call

    {% bw_options component="<own path>" axis=axis %}

An axis that ``appearance`` does not know raises ``unknown appearance axis`` on
every render with a value, valid or not, so registration is a hard prerequisite
of vendoring a release (icvoss/django-brickwork#800).

This test reads the templates themselves, so a call added by the next vendor is
checked with no hand-kept list. It also checks the literal option values the
templates use: the ones they pass to ``bw_options`` and the ones they pass when
they include a validating template (``{% include "_empty_state.html" with
size="sm" %}``).

The scanner is itself tested: it must find a known call in the real tree, and it
must flag a synthetic unregistered axis, an unregistered component value and a
call it cannot parse. Without those a scanner that matched nothing would pass.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from brickwork.appearance import COMPONENT_OPTIONS, OPTION_VOCABULARIES

ROOT = Path(__file__).resolve().parents[1]
TREES = (
    ROOT / "src" / "brickwork" / "templates",
    ROOT / "src" / "brickwork" / "marketing" / "templates",
)

_COMMENT = re.compile(r"\{% comment %\}[\s\S]*?\{% endcomment %\}")
_OPTIONS_TAG = re.compile(r"\{% bw_options\b([^%]*)%\}")
_OPTIONS_CALL = re.compile(r'\{% bw_options component="([^"]+)"([^%]*)%\}')
_INCLUDE = re.compile(r'\{% include "([^"]+)" with ([^%]*)%\}')
_KWARG = re.compile(r"""\b([a-z_][a-z0-9_]*)=("([^"]*)"|'([^']*)'|[^\s"']+)""")


@dataclass(frozen=True)
class Use:
    """One axis a template validates, or one literal option value it passes."""

    template: str
    component: str
    axis: str
    value: str | None  # a literal value, or None when the value is a variable
    via: str  # "bw_options" or "include"


def _literal(match: re.Match[str]) -> str | None:
    if match.group(3) is not None:
        return match.group(3)
    if match.group(4) is not None:
        return match.group(4)
    return None


def scan_source(template: str, source: str) -> tuple[list[Use], list[str]]:
    """Return the option uses in ``source`` and the ``bw_options`` tags it could not parse."""
    body = _COMMENT.sub("", source)
    uses: list[Use] = []
    unparsed: list[str] = []
    parsed_tags = 0
    for component, rest in _OPTIONS_CALL.findall(body):
        parsed_tags += 1
        for match in _KWARG.finditer(rest):
            uses.append(Use(template, component, match.group(1), _literal(match), "bw_options"))
    tags = _OPTIONS_TAG.findall(body)
    if len(tags) != parsed_tags:
        unparsed = [tag.strip() for tag in tags if 'component="' not in tag]
    for path, rest in _INCLUDE.findall(body):
        if path not in COMPONENT_OPTIONS:
            continue
        for match in _KWARG.finditer(rest):
            axis = match.group(1)
            if axis in COMPONENT_OPTIONS[path]:
                uses.append(Use(template, path, axis, _literal(match), "include"))
    return uses, unparsed


def scan_trees() -> tuple[list[Use], list[str]]:
    uses: list[Use] = []
    unparsed: list[str] = []
    for tree in TREES:
        for path in sorted(tree.rglob("*.html")):
            found, bad = scan_source(path.relative_to(tree).as_posix(), path.read_text(encoding="utf-8"))
            uses.extend(found)
            unparsed.extend(f"{path.name}: {tag}" for tag in bad)
    return uses, unparsed


def registered(component: str, axis: str) -> frozenset[str] | None:
    """The closed set ``validate_options`` resolves for this component and axis."""
    return COMPONENT_OPTIONS.get(component, {}).get(axis) or OPTION_VOCABULARIES.get(axis)


def problems(uses: list[Use]) -> list[str]:
    """Every use ``appearance`` cannot honour: an unknown axis, or a literal outside its set."""
    found: list[str] = []
    for use in uses:
        vocabulary = registered(use.component, use.axis)
        if vocabulary is None:
            found.append(f"{use.template}: {use.component} {use.axis}= is not registered")
        elif use.value and use.value not in vocabulary:
            found.append(
                f"{use.template}: {use.component} {use.axis}={use.value!r} ({use.via}) is not in {sorted(vocabulary)}"
            )
    return found


_USES, _UNPARSED = scan_trees()


def test_the_scanner_finds_the_real_calls() -> None:
    validated = {(use.component, use.axis) for use in _USES if use.via == "bw_options"}
    assert ("brickwork/components/_chip.html", "size") in validated
    assert ("brickwork/components/_button.html", "variant") in validated
    assert any(component.startswith("brickwork_marketing/") for component, _ in validated)
    assert len({component for component, _ in validated}) >= 45
    assert len(validated) >= 100
    assert any(use.via == "include" and use.value for use in _USES), "no literal include option found"


def test_every_bw_options_tag_in_the_vendored_templates_is_parseable() -> None:
    assert _UNPARSED == []


def test_every_axis_and_literal_value_the_vendored_templates_use_is_registered() -> None:
    assert problems(_USES) == []


def test_the_scanner_parses_a_known_call() -> None:
    source = (
        "{% comment %}{% bw_options component=\"x/in_comment.html\" ghost=ghost %}{% endcomment %}"
        "{% firstof size '' as size %}"
        '{% bw_options component="brickwork/components/_chip.html" variant=variant size="sm" %}'
        '{% include "brickwork/components/_empty_state.html" with size="sm" heading=h %}'
    )
    uses, unparsed = scan_source("probe.html", source)
    assert unparsed == []
    assert [(u.component, u.axis, u.value, u.via) for u in uses] == [
        ("brickwork/components/_chip.html", "variant", None, "bw_options"),
        ("brickwork/components/_chip.html", "size", "sm", "bw_options"),
        ("brickwork/components/_empty_state.html", "size", "sm", "include"),
    ]
    assert problems(uses) == []


def test_the_checker_flags_an_unregistered_axis() -> None:
    source = '{% bw_options component="brickwork/components/_chip.html" zz_made_up_axis=zz_made_up_axis %}'
    uses, _ = scan_source("probe.html", source)
    assert [u.axis for u in uses] == ["zz_made_up_axis"]
    assert problems(uses) == ["probe.html: brickwork/components/_chip.html zz_made_up_axis= is not registered"]


def test_the_checker_flags_an_unregistered_component() -> None:
    source = '{% bw_options component="brickwork/components/_zz_new.html" variant=variant %}'
    uses, _ = scan_source("probe.html", source)
    assert problems(uses) == ["probe.html: brickwork/components/_zz_new.html variant= is not registered"]


def test_the_checker_flags_a_literal_value_outside_the_set() -> None:
    source = '{% include "brickwork/components/_empty_state.html" with size="xl" %}'
    uses, _ = scan_source("probe.html", source)
    assert len(problems(uses)) == 1
    assert "'xl'" in problems(uses)[0]


def test_an_unparseable_bw_options_tag_is_reported() -> None:
    uses, unparsed = scan_source("probe.html", "{% bw_options component=path size=size %}")
    assert uses == []
    assert unparsed == ["component=path size=size"]


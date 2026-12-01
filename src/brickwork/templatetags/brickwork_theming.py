"""``{% bw_theme_switch %}``: the live root-level control over the shell's axes.

icvoss/django-brickwork#117, owner ruling 2026-08-07 (option 3: ship the tag
AND document the recipe in docs/BRANDING.md). The four axes (theme, density,
direction, brand) are runtime attributes on the shell root <html>, and the
live color-mix() derivation means switching any of them re-themes the page
instantly with no rebuild. This tag is the shipped, tested control that
demonstrates that property, so every consumer does not hand-roll the a11y
semantics (a fieldset of radios, not buttons; each axis announced; no focus
trap) themselves and get some of them wrong.

Root-level: the tag writes attributes onto <html>, exactly where the shell
already reads bw_theme / bw_density / bw_dir / bw_brand from context and
where the compiled tokens.css derives every colour (owner ruling
2026-08-25, issue comment #5411464485: this is the whole of #117's scope).

``layout`` (ADR-060 structural carve-out, icvoss/django-brickwork#235): closed
set "inline" (default, unchanged) | "compact" | "cycle". "inline" renders
every fieldset side by side, exactly as before this option existed. "compact"
wraps the same fieldsets in a native <details>/<summary> disclosure (APG
Disclosure, deliberately no ARIA menu roles, the _account_menu.html
doctrine), sized for a header actions cluster. "cycle" is one button that
steps theme through light, then dark, then system, and requires
``axes="theme"``. The theme value "system" is the stored preference;
``<html data-theme>`` is always the resolved light or dark.
``placement`` ("start" | "end", default "end") is only meaningful once
"compact" wraps the fieldsets in a panel to anchor; passing it alongside
"inline" or "cycle" is a render error, not a silently ignored option.

``axes`` (ADR-060: a closed, space-separated vocabulary, one name per
concept, no new axis invented): "theme density dir" by default, per the
ruling's constraint that brand is opt-in, never a default axis (a
data-bw-brand switch is only meaningful once the consumer has authored a
[data-bw-brand=...] stylesheet, BRANDING.md Recipe 3; offering it by default
would render a control that does nothing on most sites). Requesting "brand"
requires ``brands=`` (brickwork cannot invent brand slugs a consumer never
declared).

No-JS floor (BR-BW-HTMX-001, ONE deliberate departure from the package's
usual "the floor renders a real working control" doctrine, per the ruling):
the server-rendered page is ALREADY correctly themed, so a theme switch with
no JS is a control that visibly does nothing, which is worse than absent.
The floor here is therefore "render nothing" rather than "render a working
no-JS control": the fieldset ships with the hidden attribute (the same
hidden-until-init shape bw_alert/bw_badge's dismiss button and bw_toggle's
sibling dismissible amendment use, frontend/src/js/dismissible.js), and
bwThemeSwitch removes it at init. A JS-disabled visitor, and one whose
JavaScript has not yet run, sees nothing: not a dead fieldset, not an
unstyled flash of controls with no behaviour behind them.

Persistence (SHL-003, applied here per the ruling, generalising
frontend/src/js/sidebar_collapse.js's own rule): localStorage is this
component's OWN DEFAULT persistence, itself overridable by the host. The
precedence resolves per axis, using bw_theme_locked_axes (from
brickwork.context_processors.theme, #117): an axis the resolver itself
asserted this request renders as a disabled radio group (a real server
preference exists and a client default must never clobber it); every other
axis is a free client toggle that persists to localStorage.

Locking defaults from context (takes_context=True, review fix): the tag
reads bw_theme_locked_axes from the template context itself when
locked_axes= is not passed, so the documented bare {% bw_theme_switch %}
call is safe by default on a resolver-backed page. A tag that instead
required the caller to pass locked_axes=bw_theme_locked_axes explicitly
left every axis writable on the documented call path, which defeats the
whole precedence rule for anyone following the docs.

Server-emitted validation payload (review fix): the tag computes each
axis's closed value set here (valid_values, below) and the template emits
it as a json_script the client reads at init. bwThemeSwitch validates
every value it is about to apply or persist against THIS payload, never
against whatever radios happen to be rendered in the DOM: the validation
contract must not depend on the DOM's own shape, or a consumer's mistaken
override template (a duplicated, omitted, or retyped <input>) could
silently widen or narrow what the client accepts.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from uuid import uuid4

from django import template
from django.template.exceptions import TemplateSyntaxError
from django.utils.translation import gettext

from brickwork.appearance import PLACEMENTS, THEME_SWITCH_LAYOUTS
from brickwork.services.token_manifest import is_overridable, load_bearing
from brickwork.services.tokens import BRAND_SLUG_RE
from brickwork.templatetags.brickwork_components import bw_data_attrs

register = template.Library()

# Same id-safe token rule bw_tabs / bw_toast enforce (letters, digits, hyphen,
# underscore; letter-led). Used only when the caller passes a stable id=;
# auto-generated instance ids already satisfy it by construction.
_ID_TOKEN_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_-]*$")

_TOKEN_SPECIMEN_THEMES = ("light", "dark")

# ADR-060: one name per concept. "brand" stays opt-in per the ruling; the
# other three are the always-available axes. Order here is the order the
# fieldsets render in (theme, density, direction, brand), independent of
# axes='s own token order or the shell's <html> attribute-writing order, so
# two calls naming the same set never disagree on layout.
_AXES = ("theme", "density", "dir", "brand")

# Each axis's closed vocabulary, matching brickwork's own settings
# (BRICKWORK_DEFAULT_THEME/-DENSITY/-DIR in conf.py) and BRANDING.md's
# documented four-axis contract. brand has no closed set here: its values
# are the consumer's own slugs, supplied via brands=.
_AXIS_VALUES = {
    "theme": ("light", "dark", "system"),
    "density": ("compact", "comfortable", "spacious"),
    "dir": ("ltr", "rtl"),
}

# The context variable brickwork.context_processors.theme sets for each
# axis, the SAME names shell/base.html reads to write <html>'s own
# attributes. A locked axis's checked radio is resolved from THESE at
# render time, never from <html> itself: with more than one switch
# instance on a page (a fully ordinary, documented pattern, not a misuse),
# reading a shared, mutable <html> attribute at each instance's own JS init
# time is order-dependent (an earlier-initialising unlocked sibling on the
# SAME axis can already have changed it by the time a locked instance's
# own init runs), so a locked axis must resolve from context, not from a
# runtime DOM read that a sibling instance can race.
_AXIS_CONTEXT_VARS = {
    "theme": "bw_theme",
    "density": "bw_density",
    "dir": "bw_dir",
    "brand": "bw_brand",
}

# ADR-060 structural carve-out (icvoss/django-brickwork#235, design confirmed
# 2026-08-26): a closed presentation vocabulary. "inline" is the pre-existing,
# still-default render (every fieldset laid out side by side); "compact"
# wraps the SAME fieldsets in a native <details>/<summary> disclosure (APG
# Disclosure, deliberately no ARIA menu roles, the _account_menu.html
# doctrine), for a header-safe collapsed presentation (the issue's own
# evidence: a content-heavy header cannot fit the full three-fieldset control
# until roughly 1240px, and phone-width targets measured 53x21..100x21 px,
# both well under the 44px floor).
_LAYOUTS = THEME_SWITCH_LAYOUTS

# Which edge the compact disclosure's panel aligns to, the same vocabulary
# and default ("end") bw_dropdown/_account_menu already use. Only meaningful
# once layout="compact" wraps the fieldsets in a details/summary disclosure;
# an inline render has no panel to anchor, so placement= passed alongside
# layout="inline" is a render error rather than a silently ignored option
# (the strictest existing precedent: _shape_menu_item in
# brickwork_interactions.py rejects a divider item's own extra/inapplicable
# keys outright rather than accepting and discarding them).
_PLACEMENTS = PLACEMENTS


# gettext() calls are made INSIDE bw_theme_switch(), never at module import
# time here: a module-level gettext() call resolves once, at process start,
# against whichever locale happened to be active then, and never again (the
# bw_search precedent in brickwork_components.py makes the same choice for
# the same reason). These are plain functions returning the translatable
# strings on demand, not pre-resolved values.
def _axis_label(axis: str) -> str:
    return {
        "theme": gettext("Theme"),
        "density": gettext("Density"),
        "dir": gettext("Direction"),
        "brand": gettext("Brand"),
    }[axis]


def _value_label(axis: str, value: str) -> str:
    return {
        "theme": {
            "light": gettext("Light"),
            "dark": gettext("Dark"),
            "system": gettext("System"),
        },
        "density": {
            "compact": gettext("Compact"),
            "comfortable": gettext("Comfortable"),
            "spacious": gettext("Spacious"),
        },
        "dir": {"ltr": gettext("Left to right"), "rtl": gettext("Right to left")},
    }[axis][value]


def _parse_axes(axes: str) -> tuple[str, ...]:
    tokens = axes.split()
    if not tokens:
        raise TemplateSyntaxError("bw_theme_switch axes= must name at least one axis.")
    seen: list[str] = []
    for token in tokens:
        if token not in _AXES:
            raise TemplateSyntaxError(f"bw_theme_switch axes= must be drawn from {sorted(_AXES)}, got {token!r}.")
        if token in seen:
            raise TemplateSyntaxError(f"bw_theme_switch axes= names {token!r} more than once.")
        seen.append(token)
    # Render in the conventional theme/density/dir/brand order regardless of
    # the caller's axes= ordering, so two calls with the same set never
    # disagree on layout.
    return tuple(axis for axis in _AXES if axis in seen)


@register.inclusion_tag("brickwork/components/_theme_switch.html", takes_context=True)
def bw_theme_switch(
    context,
    *,
    axes: str = "theme density dir",
    brands: Mapping[str, str] | None = None,
    label: str = "",
    locked_axes: str | None = None,
    layout: str = "inline",
    placement: str | None = None,
    data: object = None,
    id: str = "",
) -> dict:
    """The live root-level axis switch (icvoss/django-brickwork#117).

    ``axes`` (ADR-060 closed vocabulary, space-separated): which of
    theme/density/dir/brand this instance offers. Default "theme density
    dir"; "brand" is opt-in only (the ruling's constraint) and requires
    ``brands=``.

    ``brands``: required when "brand" is in ``axes``, a mapping of
    ``{slug: display label}`` for the consumer's own data-bw-brand values
    (brickwork ships no brand slugs of its own to offer). Every key is
    validated against the same attribute-safe slug rule
    ``resolve_theme_attributes`` applies to ``bw_brand``: a bad slug raises
    here, at render time, rather than shipping a broken
    ``[data-bw-brand="..."]`` selector or an unsafe attribute value.

    ``label``: optional accessible name for the control's own landmark;
    falls back to a translated default ("Display settings").

    ``locked_axes``: which axes render as a disabled, read-only radio group,
    because a real server-resolved preference exists for them this request
    and the client must never offer to override it (SHL-003 precedence,
    #117 ruling). Defaults to ``bw_theme_locked_axes`` from the template
    CONTEXT (set by ``brickwork.context_processors.theme``) when omitted, so
    the documented bare ``{% bw_theme_switch %}`` call is safe by default on
    a resolver-backed page with no extra argument required. Pass an empty
    string explicitly to force every axis writable regardless of context
    (there is no ordinary reason to); passing a string overrides the context
    value entirely rather than merging with it.

    ``layout`` (ADR-060 structural carve-out, #235): "inline" (default) |
    "compact" | "cycle". "inline" is the pre-existing render, byte-identical
    to before this option existed. "compact" wraps the same fieldsets in a
    native <details>/<summary> disclosure sized for a header actions cluster.
    "cycle" renders one button for the theme axis only (pass ``axes="theme"``)
    and steps light, then dark, then system. "system" is stored as the
    preference. ``<html data-theme>`` stays the resolved light or dark.

    ``placement`` ("start" | "end", default "end"): which edge the compact
    disclosure's panel aligns to. Only meaningful with ``layout="compact"``;
    passing it with ``layout="inline"`` raises, since inline has no panel to
    anchor and there is no established precedent in this package for a
    silently-ignored, inapplicable option.

    ``data`` (icvoss/django-brickwork#253, ADR-083): a mapping of
    consumer-owned ``data-*`` attributes for the control root, via the same
    ``bw_data_attrs`` seam ``bw_ranked_list`` / ``bw_stat`` / ``bw_gauge``
    already use. Package ``data-bw-*`` names stay reserved and raise. A str
    value (an unset context variable under ``string_if_invalid``) is treated
    as "not supplied", never an error. This is identification and test /
    composition hooks only: open ``class=`` passthrough remains undecided
    package-wide (#280) and is deliberately not offered here.

    ``id``: optional stable DOM id for this instance. Must be an id-safe
    token (letters, digits, hyphen, underscore; letter-led), the same rule
    ``bw_tabs`` / ``bw_toast`` enforce. When supplied it becomes the root
    ``id`` and the namespace for radio ``name=`` / values-script ids, so
    consumer tests and composition CSS can address a specific instance
    without depending on the uuid-derived default. Omitted (the default)
    keeps the auto-generated ``bw-theme-switch-<hex>`` instance id.
    """
    if layout not in _LAYOUTS:
        raise TemplateSyntaxError(f"bw_theme_switch layout= must be one of {sorted(_LAYOUTS)}, got {layout!r}")
    if placement is not None:
        if layout != "compact":
            raise TemplateSyntaxError(
                'bw_theme_switch placement= is only meaningful with layout="compact" '
                f"(it anchors the compact panel); got layout={layout!r} with placement={placement!r}."
            )
        if placement not in _PLACEMENTS:
            raise TemplateSyntaxError(
                f"bw_theme_switch placement= must be one of {sorted(_PLACEMENTS)}, got {placement!r}"
            )
    resolved_placement = placement or "end"

    axis_list = _parse_axes(axes)
    if layout == "cycle" and list(axis_list) != ["theme"]:
        raise TemplateSyntaxError('bw_theme_switch layout="cycle" cycles the theme axis only. Pass axes="theme".')
    if "brand" in axis_list:
        if not brands:
            raise TemplateSyntaxError(
                'bw_theme_switch axes= includes "brand", which requires brands= (a mapping of '
                "{slug: label} for the consumer's own data-bw-brand values; brickwork ships none "
                "of its own)."
            )
        if not isinstance(brands, Mapping):
            raise TemplateSyntaxError(f"bw_theme_switch brands= must be a mapping of slug -> label, got {brands!r}")
        bad_slugs = [slug for slug in brands if not BRAND_SLUG_RE.match(slug)]
        if bad_slugs:
            raise TemplateSyntaxError(
                f"bw_theme_switch brands= keys must be attribute-safe slugs "
                f"([A-Za-z][A-Za-z0-9_-]*), got: {sorted(bad_slugs)!r}."
            )

    if locked_axes is None:
        locked_axes = context.get("bw_theme_locked_axes") or ""
    locked = set(locked_axes.split())
    unknown_locked = locked - set(_AXES)
    if unknown_locked:
        raise TemplateSyntaxError(f"bw_theme_switch locked_axes= names an unknown axis: {sorted(unknown_locked)}")

    if id:
        if not isinstance(id, str) or not _ID_TOKEN_RE.match(id):
            raise TemplateSyntaxError(
                f"bw_theme_switch id {id!r} must be an id-safe token (letters, digits, hyphen, "
                "underscore): it is the DOM id and the radio/values-script namespace for this instance."
            )
        instance_id = id
    else:
        instance_id = f"bw-theme-switch-{uuid4().hex[:10]}"

    groups = []
    # The server-emitted closed set per axis (icvoss/django-brickwork#117
    # review): bwThemeSwitch validates every value it is about to apply or
    # persist against THIS, never against whatever radios happen to be
    # rendered. A consumer's own override of _theme_switch.html (or a typo
    # that duplicates/omits an <input>) can then never widen or narrow what
    # the client accepts, and the validation contract stops depending on
    # the DOM at all. Emitted as a plain dict so Django's json_script (via
    # the template) turns it into the actual payload; ordinary dict keys
    # here, never anything a caller-controlled axis name could collide with
    # (axis_list is _parse_axes' own closed vocabulary, not user input).
    valid_values: dict[str, list[str]] = {}
    for axis in axis_list:
        if axis == "brand":
            values = list(brands.items())  # type: ignore[union-attr]  # guarded above
        else:
            values = [(value, _value_label(axis, value)) for value in _AXIS_VALUES[axis]]
        valid_values[axis] = [value for value, _label in values]
        is_locked = axis in locked
        # A locked axis's current value is resolved from context (see
        # _AXIS_CONTEXT_VARS above), never from <html> at JS runtime: two
        # switch instances on one page sharing an axis would otherwise let
        # an earlier-initialising UNLOCKED sibling's own value leak into a
        # later-initialising locked one (review-adjacent finding, #117: the
        # locked branch must resolve independently of DOM read order).
        locked_value = context.get(_AXIS_CONTEXT_VARS[axis], "") if is_locked else ""
        groups.append(
            {
                "axis": axis,
                "legend": _axis_label(axis),
                "name": f"{instance_id}-{axis}",
                "locked": is_locked,
                "locked_value": locked_value,
                "options": [{"value": value, "label": value_label} for value, value_label in values],
            }
        )

    return {
        "instance_id": instance_id,
        "values_element_id": f"{instance_id}-values",
        "label": label or gettext("Display settings"),
        "groups": groups,
        "valid_values": valid_values,
        "layout": layout,
        "cycle_labels": {value: _value_label("theme", value) for value in _AXIS_VALUES["theme"]},
        "cycle_labels_id": f"{instance_id}-cycle-labels",
        "placement": resolved_placement,
        "attrs_html": bw_data_attrs(data, "theme switch"),
    }


_SPECIMEN_LEVELS = frozenset({"L1", "L2", "L3", "L4"})
_SPECIMEN_HEADING_LEVELS = frozenset({"sm", "md", "lg"})


def _specimen_kind(name: str) -> str:
    """How the specimen should visualise this token (colour swatch vs material)."""
    if name.startswith("--bw-color-"):
        return "colour"
    if name.startswith("--bw-radius-"):
        return "radius"
    if name.startswith("--bw-elevation-"):
        return "elevation"
    if name.startswith("--bw-font-family-"):
        return "type"
    if name.startswith("--bw-space-") or name.startswith("--bw-density-"):
        return "space"
    return "other"


def _normalise_token_name(name: object) -> str:
    """Accept ``--bw-color-accent`` or ``bw-color-accent``; reject anything else."""
    if not isinstance(name, str) or not name.strip():
        raise TemplateSyntaxError(f"bw_token_specimen tokens= entries must be non-empty --bw-* names, got {name!r}.")
    cleaned = name.strip()
    if not cleaned.startswith("--"):
        cleaned = f"--{cleaned}"
    if not cleaned.startswith("--bw-"):
        raise TemplateSyntaxError(f"bw_token_specimen tokens= must name a --bw-* custom property, got {name!r}.")
    if not is_overridable(cleaned):
        raise TemplateSyntaxError(
            f"bw_token_specimen tokens= names {cleaned!r}, which is not in the overridable "
            f"token vocabulary (see brickwork.services.token_manifest)."
        )
    return cleaned


def _annotate_row(row: dict[str, object]) -> dict[str, object]:
    name = row["name"]
    assert isinstance(name, str)
    row["kind"] = _specimen_kind(name)
    return row


def _rows_from_load_bearing() -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for entry in load_bearing():
        row: dict[str, object] = {"name": entry["name"]}
        if entry.get("contrastPair"):
            row["contrast_pair"] = entry["contrastPair"]
            row["min_contrast"] = entry.get("minContrast", 4.5)
        if entry.get("conditional"):
            row["conditional"] = True
        if entry.get("authoredPerTheme"):
            row["authored_per_theme"] = True
        if entry.get("collapsesTo"):
            row["collapses_to"] = entry["collapsesTo"]
        rows.append(_annotate_row(row))
    return rows


def _rows_from_token_names(tokens: object) -> list[dict[str, object]]:
    if isinstance(tokens, str) or not hasattr(tokens, "__iter__"):
        raise TemplateSyntaxError(
            f"bw_token_specimen tokens= must be a sequence of --bw-* names (list/tuple), got {type(tokens).__name__}."
        )
    names = [_normalise_token_name(item) for item in tokens]
    if not names:
        raise TemplateSyntaxError("bw_token_specimen tokens= must not be empty.")
    # Preserve load-bearing metadata when the caller re-lists a known name.
    by_name = {entry["name"]: entry for entry in load_bearing()}
    rows: list[dict[str, object]] = []
    for name in names:
        entry = by_name.get(name)
        if entry is None:
            rows.append(_annotate_row({"name": name}))
            continue
        row: dict[str, object] = {"name": name}
        if entry.get("contrastPair"):
            row["contrast_pair"] = entry["contrastPair"]
            row["min_contrast"] = entry.get("minContrast", 4.5)
        if entry.get("conditional"):
            row["conditional"] = True
        if entry.get("authoredPerTheme"):
            row["authored_per_theme"] = True
        if entry.get("collapsesTo"):
            row["collapses_to"] = entry["collapsesTo"]
        rows.append(_annotate_row(row))
    return rows


def _rows_from_level(level: str) -> list[dict[str, object]]:
    from brickwork.services.theme_profile import recommended_tokens_for_level

    normalised = level.strip().upper()
    if normalised not in _SPECIMEN_LEVELS:
        raise TemplateSyntaxError(f"bw_token_specimen level= must be one of {sorted(_SPECIMEN_LEVELS)}, got {level!r}.")
    names = sorted(recommended_tokens_for_level(normalised))  # type: ignore[arg-type]
    return _rows_from_token_names(names)


@register.inclusion_tag("brickwork/components/_token_specimen.html", takes_context=True)
def bw_token_specimen(
    context,
    tokens: object | None = None,
    *,
    heading: str | None = None,
    show_heading: bool = True,
    heading_level: str = "md",
    level: str | None = None,
    brand: str | None = None,
) -> dict[str, object]:
    """Live visual specimen for brand token values (THM-016, #268).

    Defaults to the manifest load-bearing set. Pass ``tokens=`` (a sequence of
    ``--bw-*`` names) to present a custom list; each name must be overridable.
    Pass ``level=`` (``L1`` to ``L4``) to render ``recommended_tokens_for_level``
    so radius, elevation, and type axes are visible for L3/L4 packs. ``tokens``
    and ``level`` are mutually exclusive.

    Pass ``show_heading=False`` when a page header already titles the surface
    (icvoss/django-brickwork#736). ``heading_level`` is ``sm`` / ``md`` (default) /
    ``lg`` and sizes the specimen heading one step under the page title at ``md``.

    ``brand`` (icvoss/django-brickwork#787) stamps ``data-bw-brand`` on each
    pane, next to its ``data-theme``, so a brand pack scoped on
    ``[data-bw-brand]`` resolves inside the pane. A pane is its own theme
    scope and does not see the ``<html data-bw-brand>`` the shell sets, so
    without it a branded site's specimen would show the package default
    values. When ``brand`` is omitted it is read from the ``bw_brand`` context
    variable the shell itself reads; an explicit ``brand=`` overrides it, and
    ``brand=""`` suppresses the attribute. An explicit value must be an
    attribute-safe slug (the rule ``resolve_theme_attributes`` applies to
    ``bw_brand``).
    """
    if tokens is not None and level is not None:
        raise TemplateSyntaxError("bw_token_specimen accepts tokens= or level=, not both.")
    if brand is None:
        brand = str(context.get("bw_brand") or "").strip()
    else:
        brand = str(brand).strip()
        if brand and not BRAND_SLUG_RE.match(brand):
            raise TemplateSyntaxError(
                f"bw_token_specimen brand= must be an attribute-safe slug (letters, digits, hyphen, underscore, "
                f"starting with a letter), got {brand!r}."
            )
    normalised_level = heading_level.strip().lower()
    if normalised_level not in _SPECIMEN_HEADING_LEVELS:
        raise TemplateSyntaxError(
            f"bw_token_specimen heading_level= must be one of {sorted(_SPECIMEN_HEADING_LEVELS)}, got {heading_level!r}."
        )
    if level is not None:
        rows = _rows_from_level(level)
        default_heading = gettext("Theme tokens (%(level)s)") % {"level": level.strip().upper()}
    elif tokens is None:
        rows = _rows_from_load_bearing()
        default_heading = gettext("Brand tokens")
    else:
        rows = _rows_from_token_names(tokens)
        default_heading = gettext("Brand tokens")
    if not show_heading:
        resolved_heading = ""
    elif heading is not None:
        resolved_heading = heading
    else:
        resolved_heading = default_heading
    return {
        "heading": resolved_heading,
        "heading_level": normalised_level,
        "rows": rows,
        "themes": _TOKEN_SPECIMEN_THEMES,
        "brand": brand,
    }

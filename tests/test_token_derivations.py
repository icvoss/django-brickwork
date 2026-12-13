"""Derivation-layer contract tests (DESIGN.md section 3).

Every derived token carries a live CSS expression in $extensions.bw.derived and
keeps its resolved default as $value. These tests recompute each expression by
linear interpolation and assert the result stays within a small tolerance of
the $value baseline, guarding both the tuned percentage constants and future
default-value edits. The mixes run in OKLAB (rectangular, no hue-angle
interpolation): browsers give oklch(1 0 0) an explicit hue of 0, so an oklch
mix rotates every tint's hue toward 0 (amber 58 lands at 4, pink); in oklab an
achromatic partner (black, white, transparent, a chroma-0 token) scales chroma
and preserves the source hue exactly, which is the model implemented here. Hue
IS asserted whenever the computed chroma is perceptible (>= 0.02): a $value
baseline carrying a ramp-step hue instead of the true resolved hue is
dishonest (DESIGN.md section 3).

A second guard asserts the shipped component CSS only references token names the
build actually emits, so a rename or a missed source addition cannot ship a
dangling var().
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parent.parent
_SOURCE = _ROOT / "src" / "brickwork" / "tokens" / "source"
_DIST = _ROOT / "src" / "brickwork" / "static" / "brickwork" / "dist"
_FRONTEND = _ROOT / "frontend" / "src"

# Per-instance CSS hooks set inline by templates; not emitted in tokens.css.
# A var() reference with a fallback is exempt only when the name is listed here.
_PER_INSTANCE_VAR_HOOKS = frozenset(
    {
        "--bw-progress-value",
        "--bw-ranked-list-value",
        "--bw-gauge-dash-array",
        "--bw-gauge-dash-offset",
        "--bw-skeleton-w",
        "--bw-skeleton-h",
        "--bw-icon-size",
        "--bw-form-grid-columns",
        "--bw-text-heading-md-tracking",
        "--bw-component-stat-tile-value-size",
        "--bw-chart-mount-min-height",
        "--bw-chart-mount-aspect-ratio",
        "--bw-chart-mount-height",
        "--bw-overlay-frost",
        "--bw-overlay-line",
        "--bw-overlay-ink",
        # Optional zebra-fill override hook on the data table (@bwui 0.1.17);
        # deliberately not declared by default, the rule falls back to
        # --bw-color-surface-sunken.
        "--bw-component-table-stripe-bg",
        # @bwui 0.5.0 local hooks, each read with a fallback: the data-table
        # max block size override (not declared by default), the sparkline
        # trend ink, the gauge label size per size modifier, and the chart
        # legend swatch colour.
        "--bw-component-table-max-block-size",
        "--bw-sparkline-ink",
        "--bw-gauge-label-size",
        "--bw-chart-swatch",
        # @bwui 0.6.0 per-instance inputs, each read with a fallback: rating
        # and meter values, bar values, chart tooltip and crosshair positions,
        # the area chart reference line and the colour swatch.
        "--bw-rating-value",
        "--bw-area-chart-ref",
        "--bw-chart-tooltip-x",
        "--bw-chart-tooltip-y",
        "--bw-meter-value",
        "--bw-bar-chart-value-room",
        "--bw-rating-max",
        "--bw-bar-value",
        "--bw-chart-crosshair-x",
        "--bw-chart-crosshair-y",
        "--bw-swatch-color",
        # Local track widths for [data-layout="regions"] empty-suppression
        # (brickwork#700 / #703); set on .bw-app, not emitted as design tokens.
        "--bw-shell-rail-track",
        "--bw-shell-sidebar-track",
        # Local chip block size on .bw-combobox (CMB-038); derived from density and
        # space tokens per instance, referenced with a 1.5rem fallback.
        "--bw-combobox-chip-size",
        # Inline geometry hooks (0.1.11): templates / Alpine set these per instance.
        "--bw-chip-inset",
        "--bw-component-card-inset",
        "--bw-progress-elapsed",
        "--bw-slider-percent",
        "--bw-switch-offset",
        # @bwui 0.8.0 motion and visual layers: per-instance hooks that the
        # behaviours set from pointer, scroll or drag position (or the page
        # sets on one element), always read with a fallback.
        "--bw-cursor-x",
        "--bw-cursor-y",
        "--bw-digit",
        "--bw-flip-x",
        "--bw-flip-y",
        "--bw-magnetic-x",
        "--bw-magnetic-y",
        "--bw-pointer-x",
        "--bw-pointer-y",
        "--bw-spotlight-size",
        "--bw-swipe-progress",
        "--bw-swipe-x",
        "--bw-tab-w",
        "--bw-tab-x",
        "--bw-tilt-x",
        "--bw-tilt-y",
        "--bw-vt-name",
        "--bw-auto-contrast-bg",
        "--bw-glass-blur",
        "--bw-grain-strength",
        "--bw-squircle-radius",
        "--bw-tint",
    }
)

# Component-local custom properties the stylesheet declares itself and reads
# WITHOUT a fallback (so the comma rule above cannot cover them): the end gutter
# and the clear-control square on .bw-combobox (CMB-038), derived from the
# control role variables per instance so a size step re-points them with no
# token of their own. The test below requires each to be declared in the same
# file, so a misspelled read still fails.
_LOCALLY_DECLARED_VARS = frozenset(
    {
        # @bwui 0.9.0 page layout grid tracks, declared on the .bw-site grid
        # (and set to 0px when a sidebar is empty).
        "--bw-page-start-track",
        "--bw-page-end-track",
        # @bwui 0.10.0 contained page frame, declared on the same grid.
        "--bw-page-frame",
        # @bwui 0.6.0 component-local properties, declared on the component
        # itself: rating, meter, area and bar chart, swatch, delta badge,
        # chart swatch, the syntax highlight palette, the photo hero scrim
        # and ink, and the device frame bezel.
        "--bw-rating-star",
        "--bw-rating-track",
        "--bw-rating-fill-to",
        "--bw-rating-target",
        "--bw-rating-fill",
        "--bw-rating-glyph",
        "--bw-chart-tooltip-muted",
        "--bw-meter-color",
        "--bw-meter-size",
        "--bw-area-chart-color",
        "--bw-area-chart-height",
        "--bw-area-chart-rows",
        "--bw-bar-chart-height",
        "--bw-bar-chart-color",
        "--bw-bar-chart-bar-size",
        "--bw-swatch-size",
        "--bw-badge-delta-glyph",
        "--bw-chart-swatch",
        "--bw-code-syntax-keyword",
        "--bw-code-syntax-string",
        "--bw-code-syntax-comment",
        "--bw-code-syntax-number",
        "--bw-code-syntax-function",
        "--bw-code-syntax-punctuation",
        "--bw-code-syntax-type",
        "--bw-code-syntax-property",
        "--bw-code-syntax-tag",
        "--bw-code-syntax-inserted",
        "--bw-code-syntax-deleted",
        "--bw-hero-scrim",
        "--bw-hero-media-ink",
        "--bw-device-frame-bezel",
        "--bw-choice-box",
        "--bw-choice-edge",
        "--bw-choice-fill",
        "--bw-choice-inset",
        "--bw-choice-target",
        # @bwui 0.8.0 motion and visual layers: knobs each component declares
        # on itself (reveal poses, stagger index, carousel, marquee, sticky
        # stack, pinned panels, parallax, tilt, scroll shadow, tint states).
        "--bw-carousel-gap",
        "--bw-carousel-per-view",
        "--bw-cursor-scale",
        "--bw-gradient-angle",
        "--bw-index",
        "--bw-marquee-duration",
        "--bw-marquee-gap",
        "--bw-parallax-speed",
        "--bw-pin-panels",
        "--bw-reveal-distance",
        "--bw-reveal-from-clip",
        "--bw-reveal-from-filter",
        "--bw-reveal-from-opacity",
        "--bw-reveal-from-transform",
        "--bw-reveal-step",
        "--bw-scroll-shadow-bg",
        "--bw-scroll-shadow-ink",
        "--bw-sticky-stack-count",
        "--bw-sticky-stack-gap",
        "--bw-sticky-stack-step",
        "--bw-sticky-stack-top",
        "--bw-tilt-max",
        "--bw-tint-active",
        "--bw-tint-hover",
        "--bw-combobox-end-gutter",
        "--bw-combobox-clear-size",
        "--bw-chip-inset",
        "--bw-switch-inset",
        "--bw-switch-offset",
        "--bw-switch-thumb",
        "--bw-switch-track-block",
        "--bw-switch-track-inline",
        "--bw-switch-travel",
        "--bw-slider-fill-dir",
        "--bw-slider-percent",
        "--bw-compare-position",
        "--bw-slider-thumb",
        "--bw-slider-track-block",
        # Site-header overlay palette (marketing.css); set on the ready host.
        "--bw-overlay-frost",
        "--bw-overlay-line",
        "--bw-overlay-ink",
        "--bw-overlay-ink-muted",
    }
)

# Tolerances for the linear oklab-model recomputation against the baseline.
_TOL_L = 0.015
_TOL_C = 0.02
_TOL_ALPHA = 0.01
# Hue honesty: asserted only when the computed chroma is perceptible; below the
# floor the hue is visually powerless and ramp-step baselines are harmless.
_TOL_H = 4.0
_HUE_CHROMA_FLOOR = 0.02

_OKLCH = re.compile(r"^oklch\(\s*([\d.]+%?)\s+([\d.]+)\s+(none|[\d.]+)\s*(?:/\s*([\d.]+)\s*)?\)$")
_ALIAS = re.compile(r"^\{([a-z0-9.-]+)\}$")
# The full derivation grammar (DESIGN.md section 3): a single color-mix over a
# --bw-color-* reference with an achromatic or token partner, or a plain alias.
_MIX = re.compile(
    r"^color-mix\(in oklab, var\((--bw-color-[a-z0-9-]+)\) (\d+(?:\.\d+)?)%, "
    r"(black|white|transparent|var\(--bw-color-[a-z0-9-]+\))\)$"
)
_VAR = re.compile(r"^var\((--bw-color-[a-z0-9-]+)\)$")


def _load(name: str) -> dict:
    return json.loads((_SOURCE / f"{name}.tokens.json").read_text())


_PURE_BW_HEX = {
    "#000": (0.0, 0.0, 0.0, 1.0),
    "#000000": (0.0, 0.0, 0.0, 1.0),
    "#fff": (1.0, 0.0, 0.0, 1.0),
    "#ffffff": (1.0, 0.0, 0.0, 1.0),
}


def _parse_oklch(value: str) -> tuple[float, float, float, float]:
    # ADR-128: pure black/white may ship as hex; treat as achromatic oklch.
    hex_key = value.strip().lower()
    if hex_key in _PURE_BW_HEX:
        return _PURE_BW_HEX[hex_key]
    m = _OKLCH.match(value)
    assert m, f"not an oklch literal: {value!r}"
    lightness, chroma, hue, alpha = m.groups()
    lightness_value = float(lightness[:-1]) / 100.0 if lightness.endswith("%") else float(lightness)
    hue_value = 0.0 if hue == "none" else float(hue)
    return (lightness_value, float(chroma), hue_value, float(alpha) if alpha else 1.0)


def _resolve_alias(value: str, primitives: dict) -> str:
    """Resolve a {primitive.*} alias to its oklch literal (aliases never chain)."""
    m = _ALIAS.match(value)
    if not m:
        return value
    node = primitives
    for part in m.group(1).split("."):
        node = node[part]
    return node["$value"]


class _Theme:
    """One theme file's tokens: baselines (resolved $value) plus derivations."""

    def __init__(self, name: str) -> None:
        primitives = _load("primitive")
        data = _load(f"semantic.{name}")
        self.name = name
        self.baseline: dict[str, str] = {}
        self.derived: dict[str, str] = {}
        for group_key, group in data.items():
            for token_key, token in group.items():
                if token_key.startswith("$"):
                    continue
                css_name = f"--bw-{group_key}-{token_key}"
                self.baseline[css_name] = _resolve_alias(token["$value"], primitives)
                derived = token.get("$extensions", {}).get("bw", {}).get("derived")
                if derived is not None:
                    self.derived[css_name] = derived

    def components(self, css_name: str) -> tuple[float, float, float, float]:
        return _parse_oklch(self.baseline[css_name])


def _themes() -> list[_Theme]:
    return [_Theme("light"), _Theme("dark")]


def _hue_distance(h1: float, h2: float) -> float:
    """Circular distance between two hue angles in degrees."""
    d = abs(h1 - h2) % 360.0
    return min(d, 360.0 - d)


def _evaluate(theme: _Theme, expression: str) -> tuple[float, float, float, float]:
    """Cartesian oklab interpolation of a derived expression: (L, C, H, alpha).

    Baseline $values (never other derived expressions) resolve the var()
    references, so each token's tolerance is checked independently rather than
    compounding down a chain. ``color-mix(in oklab, ...)`` interpolates the
    RECTANGULAR (L, a, b) triple per CSS Color 4: there is no polar hue angle
    inside oklab itself, only the a/b pair, so the mix is a linear blend of a
    and b and the resulting hue is whatever ``atan2(b, a)`` says afterwards.
    This naturally reproduces "an achromatic partner (black, white,
    transparent, a chroma-0 token) passes the source hue through": achromatic
    means a == b == 0, which leaves the source's own a/b, scaled by its
    mix fraction, untouched by any hue-angle special case. A circular
    shortest-arc hue interpolation (the previous model here) is an oklch
    approximation and diverges from real color-mix(in oklab) once the
    partner carries even a small nonzero chroma (e.g. the authored ink
    token's C=0.005), which is why this function computes a/b directly
    rather than interpolating L/C/H as three independent scalars.
    """
    var_match = _VAR.match(expression)
    if var_match:
        lightness, chroma, hue, alpha = theme.components(var_match.group(1))
        return (lightness, chroma, hue, alpha)
    mix_match = _MIX.match(expression)
    assert mix_match, (
        f"[{theme.name}] derived expression does not match the DESIGN.md section 3 grammar: {expression!r}"
    )
    base_name, percent, partner = mix_match.groups()
    p = float(percent) / 100.0
    l1, c1, h1, a1 = theme.components(base_name)
    a_1, b_1 = c1 * math.cos(math.radians(h1)), c1 * math.sin(math.radians(h1))
    if partner == "transparent":
        # Premultiplied-alpha interpolation: the transparent side contributes no
        # colour, so the components pass through and only alpha scales.
        return (l1, c1, h1, p * a1)
    if partner == "black":
        l2, a_2, b_2, a2 = 0.0, 0.0, 0.0, 1.0
    elif partner == "white":
        l2, a_2, b_2, a2 = 1.0, 0.0, 0.0, 1.0
    else:
        l2, c2, h2, a2 = theme.components(partner[len("var(") : -1])
        a_2, b_2 = c2 * math.cos(math.radians(h2)), c2 * math.sin(math.radians(h2))
    lightness = p * l1 + (1 - p) * l2
    a_mix = p * a_1 + (1 - p) * a_2
    b_mix = p * b_1 + (1 - p) * b_2
    chroma = math.hypot(a_mix, b_mix)
    hue = math.degrees(math.atan2(b_mix, a_mix)) % 360.0 if chroma > 0.0 else h1
    return (lightness, chroma, hue, p * a1 + (1 - p) * a2)


@pytest.mark.parametrize("theme", _themes(), ids=lambda t: t.name)
def test_every_derived_expression_reproduces_its_baseline(theme: _Theme) -> None:
    assert theme.derived, f"expected derived tokens in semantic.{theme.name}"
    for css_name, expression in theme.derived.items():
        if expression.startswith("var(--bw-elevation-"):
            # @bwui 0.1.18: --bw-elevation-floating aliases the elevation ramp. A
            # shadow, not a colour, so the oklab colour grammar does not apply.
            continue
        lightness, chroma, hue, alpha = _evaluate(theme, expression)
        base_l, base_c, base_h, base_a = theme.components(css_name)
        assert abs(lightness - base_l) <= _TOL_L, (
            f"[{theme.name}] {css_name}: derived L {lightness:.4f} vs baseline "
            f"{base_l:.4f} (tolerance {_TOL_L}); expression {expression!r}"
        )
        assert abs(chroma - base_c) <= _TOL_C, (
            f"[{theme.name}] {css_name}: derived C {chroma:.4f} vs baseline "
            f"{base_c:.4f} (tolerance {_TOL_C}); expression {expression!r}"
        )
        assert abs(alpha - base_a) <= _TOL_ALPHA, (
            f"[{theme.name}] {css_name}: derived alpha {alpha:.4f} vs baseline "
            f"{base_a:.4f} (tolerance {_TOL_ALPHA}); expression {expression!r}"
        )
        if chroma >= _HUE_CHROMA_FLOOR:
            assert _hue_distance(hue, base_h) <= _TOL_H, (
                f"[{theme.name}] {css_name}: derived hue {hue:.1f} vs baseline "
                f"{base_h:.1f} (tolerance {_TOL_H} degrees at chroma >= "
                f"{_HUE_CHROMA_FLOOR}); the $value baseline must carry the true "
                f"resolved hue; expression {expression!r}"
            )


def test_evaluate_mixes_toward_a_chromatic_partner_in_cartesian_oklab() -> None:
    """Direct model check (brickwork#306): a chromatic partner must move the hue.

    Every assertion elsewhere in this module runs against real token data, so a
    future edit that happened to make every mix partner achromatic again (as
    every derivation was before #289) would silently stop exercising this
    property, exactly as it did before #306 was found. This test is independent
    of the token source: it builds a synthetic theme with two colours of
    different, non-opposite hue and asserts the mix lands at the true Cartesian
    (L, a, b) blend rather than on a shortest-arc polar interpolation between
    the two hues.

    Base is red-ish (H 30), partner is blue-ish (H 260); a 60% mix under the
    correct Cartesian model lands near H 0.6 (verified below against a
    hand-computed a/b blend), against roughly H 338 on the polar shortest-arc
    path (which wraps through 0 the "short way" rather than the long way round
    through the two sources' own hues). The two models diverge by around 22.6
    degrees here, several times the module's own 4-degree hue tolerance, so
    this is a clean model discriminator rather than a borderline case.
    """
    theme = _Theme.__new__(_Theme)
    theme.name = "synthetic"
    theme.baseline = {
        "--bw-color-base": "oklch(0.6 0.2 30)",
        "--bw-color-partner": "oklch(0.5 0.15 260)",
    }
    theme.derived = {}

    lightness, chroma, hue, alpha = _evaluate(
        theme, "color-mix(in oklab, var(--bw-color-base) 60%, var(--bw-color-partner))"
    )

    # Hand-computed Cartesian expectation, independent of _evaluate's own code path.
    a1, b1 = 0.2 * math.cos(math.radians(30)), 0.2 * math.sin(math.radians(30))
    a2, b2 = 0.15 * math.cos(math.radians(260)), 0.15 * math.sin(math.radians(260))
    expected_l = 0.6 * 0.6 + 0.4 * 0.5
    expected_a = 0.6 * a1 + 0.4 * a2
    expected_b = 0.6 * b1 + 0.4 * b2
    expected_c = math.hypot(expected_a, expected_b)
    expected_h = math.degrees(math.atan2(expected_b, expected_a)) % 360.0

    assert lightness == pytest.approx(expected_l, abs=1e-9)
    assert chroma == pytest.approx(expected_c, abs=1e-9)
    assert hue == pytest.approx(expected_h, abs=1e-9)
    assert alpha == pytest.approx(1.0, abs=1e-9)

    # The polar shortest-arc model this replaced would land here instead; assert
    # the real result is nowhere near it, so a regression to that model is caught.
    polar_shortest_arc_hue = 30.0 + 0.4 * (((260.0 - 30.0 + 180.0) % 360.0) - 180.0)
    assert _hue_distance(hue, polar_shortest_arc_hue % 360.0) > 15.0, (
        "the Cartesian result should diverge sharply from the polar shortest-arc "
        f"model ({polar_shortest_arc_hue % 360.0:.1f} degrees); got hue {hue:.1f}, "
        "too close to the polar answer to be discriminating the two models"
    )


def test_dark_theme_contains_a_chromatic_partner_mix() -> None:
    """Coverage guard for brickwork#306: dark must exercise the Cartesian model.

    The defect in #306 never fired in either theme because every mix partner
    was exactly achromatic (black, white, or a zero-chroma grey), where polar
    and Cartesian interpolation agree. Light gained a chromatic-partner case
    with the four status -fg tokens (#289: mixed toward --bw-color-status-fg-ink,
    C 0.005). This asserts dark independently carries at least one derivation
    whose partner is genuinely chromatic (chroma above the tokens.css
    quantisation noise floor) AND whose base and partner hues differ enough
    that the Cartesian and polar models produce measurably different results,
    so the coverage this issue asks for cannot silently regress to
    achromatic-only again without this test failing.

    --bw-color-surface-marketing-tint in dark currently supplies this: it mixes
    var(--bw-color-accent) toward var(--bw-color-surface) (dark surface C
    0.005, a different hue to accent), and the two models diverge by roughly
    7.7 degrees on it, per the token's own $description.
    """
    dark = _Theme("dark")
    # Capture BOTH operands and the mix fraction. The polar comparator must be
    # built from the two INPUT colours; building it from the token's own
    # resolved baseline would run the polar formula on the Cartesian answer and
    # compare a number to a perturbation of itself, which passes for the wrong
    # reason.
    mix_pattern = re.compile(
        r"^color-mix\(in oklab, var\((--bw-color-[a-z0-9-]+)\) ([\d.]+)%, "
        r"var\((--bw-color-[a-z0-9-]+)\)\)$"
    )
    chromatic_hue_divergent: list[str] = []
    for css_name, expression in dark.derived.items():
        m = mix_pattern.match(expression)
        if not m:
            continue
        base_name, pct, partner_name = m.group(1), float(m.group(2)), m.group(3)
        _, base_c, base_h, _ = dark.components(base_name)
        _, partner_c, partner_h, _ = dark.components(partner_name)
        # Both operands must carry hue for a hue comparison to mean anything.
        if base_c < 0.002 or partner_c < 0.002:
            continue
        lightness, chroma, hue, alpha = _evaluate(dark, expression)
        if chroma < _HUE_CHROMA_FLOOR:
            continue
        d = (partner_h - base_h + 180) % 360 - 180
        p = pct / 100.0
        polar_hue = (base_h + (1 - p) * d) % 360.0
        if _hue_distance(hue, polar_hue) > _TOL_H:
            chromatic_hue_divergent.append(css_name)

    assert chromatic_hue_divergent, (
        "dark theme has no derived token mixing toward a chromatic partner whose "
        "Cartesian and polar results differ by more than _TOL_H, so nothing here "
        "can distinguish a correct _evaluate() from the shortest-arc bug it "
        "replaced (brickwork#306).\n"
        "TWO DIFFERENT CHANGES CAUSE THIS, and the fix differs:\n"
        "  1. Every mix partner became achromatic, the original #306 shape.\n"
        "  2. A qualifying mix survived but its operands' hues moved closer "
        "together. The divergence scales with the hue gap: this guard has rested "
        "on --bw-color-surface-marketing-tint (accent H 254 toward surface H 265, "
        "an 11 degree gap, 7.69 degrees of divergence), and it stops qualifying "
        "below roughly a 6 degree gap. A routine 5 degree palette retune is "
        "enough, and is not a defect.\n"
        "In case 2 the model is still correct and only this guard's subject "
        "moved: point it at another chromatic mix, or widen the dark palette's "
        "hue spread, rather than relaxing _TOL_H."
    )


def test_derived_expressions_contain_no_dtcg_braces() -> None:
    # Style Dictionary treats {a.b} inside a value as a reference; a brace in a
    # derived expression would be resolved (or crash) instead of passing through.
    for theme in _themes():
        for css_name, expression in theme.derived.items():
            assert "{" not in expression and "}" not in expression, (
                f"[{theme.name}] {css_name}: derived expression contains a brace "
                f"Style Dictionary would treat as a reference: {expression!r}"
            )


def test_frontend_css_only_references_emitted_token_names() -> None:
    """Every fallback-less var(--bw-*) in the component CSS must be emitted.

    References with a fallback are exempt only when the name is a documented
    per-instance hook in ``_PER_INSTANCE_VAR_HOOKS``; a comma alone must not
    hide a misspelled token. Nested fallback references are still collected
    and checked.
    """
    emitted = set(re.findall(r"^\s*(--bw-[a-z0-9-]+):", (_DIST / "tokens.css").read_text(), re.M))
    assert emitted, "no custom properties found in dist/tokens.css"
    missing: dict[str, set[str]] = {}
    for css_path in sorted(_FRONTEND.glob("*.css")):
        for name, terminator in re.findall(r"var\((--bw-[a-z0-9-]+)\s*([,)])", css_path.read_text()):
            if name in emitted:
                continue
            if terminator == "," and name in _PER_INSTANCE_VAR_HOOKS:
                continue
            if name in _LOCALLY_DECLARED_VARS and re.search(rf"^\s*{re.escape(name)}\s*:", css_path.read_text(), re.M):
                continue
            missing.setdefault(css_path.name, set()).add(name)
    assert not missing, f"frontend CSS references token names tokens.css does not emit: {missing}"


def test_frontend_css_rejects_misspelled_tokens_hiding_behind_a_fallback() -> None:
    css_path = _FRONTEND / "components.css"
    original = css_path.read_text(encoding="utf-8")
    poisoned = original.replace(
        "var(--bw-color-surface-sunken)",
        "var(--bw-color-surface-sunkennn, 0)",
        1,
    )
    try:
        css_path.write_text(poisoned, encoding="utf-8")
        with pytest.raises(AssertionError, match="tokens.css does not emit"):
            test_frontend_css_only_references_emitted_token_names()
    finally:
        css_path.write_text(original, encoding="utf-8")


@pytest.mark.parametrize(
    "family_name", ["--bw-color-accent-hover", "--bw-color-accent-subtle", "--bw-color-focus-ring"]
)
def test_accent_family_stays_derived_from_var_accent_in_every_theme_scope(family_name: str) -> None:
    """The per-request accent guarantee (brickwork#76, BRANDING.md recipe 3).

    A resolver-driven accent (per role, per tenant, per any request state)
    only works with no rebuild if the shipped stylesheet keeps the accent
    family derived LIVE over var(--bw-color-accent) rather than baking any
    theme scope's value to a literal. Every emitted declaration of each family
    member, in every scope (:root and the [data-theme] blocks alike), must
    reference the accent variable, so an override on the root element
    recolours the family in light and dark both.
    """
    css = (_DIST / "tokens.css").read_text()
    declarations = re.findall(rf"{family_name}:\s*([^;]+);", css)
    assert declarations, f"{family_name} must be emitted in dist/tokens.css"
    for value in declarations:
        assert "var(--bw-color-accent)" in value, (
            f"{family_name} is baked to {value!r} in some scope; it must derive "
            f"from var(--bw-color-accent) so a per-request accent recolours it"
        )

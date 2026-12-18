"""Shared closed appearance vocabularies for include-consumed components.

Beautiful-defaults suite (icvoss/django-brickwork#533): one grammar for
surface / elevation / region recipes and the axes ADR-057 / ADR-060 already
named. Beat Phase B (icvoss/django-brickwork#542) adds tone / spacing /
shape, plus per-component ``variant`` sets. Components adopt only the axes
that apply. Unknown values raise ``TemplateSyntaxError`` via
``validate_options`` / ``{% bw_options %}``.

Docs: ``docs/APPEARANCE.md``.
"""

from __future__ import annotations

from typing import Final

from django.template.exceptions import TemplateSyntaxError

# Shared closed sets. A component may expose a subset; silence in a template
# header means unsupported, never "supported and ignored".
SURFACES: Final[frozenset[str]] = frozenset({"default", "raised", "tint", "inverse", "muted"})
ELEVATIONS: Final[frozenset[str]] = frozenset({"0", "1", "2", "3"})
# ADR-125 section 6: one closed five-step size grammar for the whole kit. It is
# the CEILING, never a default: a component earns steps and declares its own
# subset explicitly (``size_subset``). A step the stylesheet does not ship for a
# component is a silent no-op if accepted, so nothing inherits this full set.
SIZE_STEPS: Final[tuple[str, ...]] = ("xs", "sm", "md", "lg", "xl")
RADII: Final[frozenset[str]] = frozenset({"default", "sm", "lg", "xl", "none"})
HEADER_RECIPES: Final[frozenset[str]] = frozenset({"none", "plain", "bordered", "muted", "inverse", "accent"})
FOOTER_RECIPES: Final[frozenset[str]] = frozenset({"none", "plain", "muted", "actions"})
MEDIA_RECIPES: Final[frozenset[str]] = frozenset({"none", "bleed", "inset", "icon"})
BANDS: Final[frozenset[str]] = frozenset({"plain", "tint"})
WIDTHS: Final[frozenset[str]] = frozenset({"contained", "bleed"})
TONES: Final[frozenset[str]] = frozenset({"muted", "strong"})
SPACINGS: Final[frozenset[str]] = frozenset({"sm", "md", "lg"})
SHAPES: Final[frozenset[str]] = frozenset({"circle", "square"})
# The global density axis (ADR-125, ADR-060 rule 1): three values, one meaning.
# `{% bw_options density= %}` and `{% bw_form density= %}` share this set. A
# component that renders fewer densities declares its own subset.
DENSITIES: Final[frozenset[str]] = frozenset({"comfortable", "compact", "spacious"})


def size_subset(*steps: str, extra: tuple[str, ...] = ()) -> frozenset[str]:
    """A component's own closed size set: a subset of ``SIZE_STEPS``.

    ``extra`` names non-step values a component genuinely ships (modal ``full``).
    Raises ``ValueError`` at import time when a step is not one of the five, so
    a typo cannot ship as a silent vocabulary.
    """
    unknown = [step for step in steps if step not in SIZE_STEPS]
    if unknown:
        raise ValueError(f"size_subset: {unknown!r} are not in {SIZE_STEPS!r}")
    return frozenset((*steps, *extra))


# Explicit per-component size subsets. Each lists only the steps the shipped
# stylesheet renders for that component (ADR-125 section 6: xs and xl exist as
# tokens and appear on a component only when it earns them).
# Button earns all five steps (owner ruling 2026-11-16, docs/components/button.md
# BTN-003 in icvoss/brickwork): the stylesheet ships bw-btn--size-xs to -xl, so
# the set is the whole grammar, spelt out rather than inherited by omission.
BUTTON_SIZES: Final[frozenset[str]] = size_subset(*SIZE_STEPS)
GAUGE_SIZES: Final[frozenset[str]] = size_subset("sm", "md", "lg")
AVATAR_SIZES: Final[frozenset[str]] = size_subset("sm", "md", "lg")
# Combobox earns every step (docs/components/combobox.md CMB-002): frame, text,
# chips, rows, chevron and clear control all follow the control role variables.
COMBOBOX_SIZES: Final[frozenset[str]] = size_subset("xs", "sm", "md", "lg", "xl")

# Closed sets for the tag render targets (icvoss/django-brickwork#800, the
# Python half of icvoss/brickwork#320). Each set is referenced by both the tag
# that validates it and its COMPONENT_OPTIONS entry below, so a tag and an
# ``{% include %}`` of the same template cannot disagree about a value.
BUTTON_VARIANTS: Final[frozenset[str]] = frozenset({"primary", "secondary", "ghost", "danger"})
# ADR-126 section 3: width is a closed choice. "auto" sizes to the content and
# emits no class; "fill" takes the width of the container (bw-btn--fit-fill).
BUTTON_FITS: Final[frozenset[str]] = frozenset({"auto", "fill"})
BUTTON_TYPES: Final[frozenset[str]] = frozenset({"button", "submit", "reset"})
ALERT_VARIANTS: Final[frozenset[str]] = frozenset({"info", "success", "warning", "danger"})
# ADR-060 rule 2: every documented badge variant has a .bw-badge--<variant> rule.
BADGE_VARIANTS: Final[frozenset[str]] = frozenset({"neutral", "outline", "info", "success", "warning", "danger"})
# The closed inset subset the badge template documents (docs/components/badge.md).
BADGE_SIZES: Final[frozenset[str]] = size_subset("sm", "md")
# CMP-022: "neutral" is deliberately NOT a toast variant; a toast always
# carries a real outcome.
TOAST_VARIANTS: Final[frozenset[str]] = frozenset({"success", "warning", "danger", "info"})
TOAST_DURATIONS: Final[frozenset[str]] = frozenset({"short", "normal", "long", "persistent"})
# ADR-060 rule 1: `placement` is the settled name for edge anchoring. One set
# for bw_dropdown, bw_version_switch and bw_theme_switch.
PLACEMENTS: Final[frozenset[str]] = frozenset({"start", "end"})
# bw_nav orientation: a closed choice, not a coerced one.
NAV_ORIENTATIONS: Final[frozenset[str]] = frozenset({"horizontal", "vertical"})

# Closed sets the icvoss/brickwork templates validate through {% bw_options %}
# (icvoss/brickwork#320, registered here under icvoss/django-brickwork#800).
# Where a tag keeps the same axis it reads the set from here too, so a tag and
# an ``{% include %}`` of the same template cannot disagree.
TRIGGER_MODES: Final[frozenset[str]] = frozenset({"click", "hover"})
TAB_VARIANTS: Final[frozenset[str]] = frozenset({"underline", "pill"})
FILTER_MODES: Final[frozenset[str]] = frozenset({"server", "client"})
SKELETON_VARIANTS: Final[frozenset[str]] = frozenset({"text", "title", "row", "block"})
GAUGE_THRESHOLD_TOKENS: Final[frozenset[str]] = frozenset({"accent", "success", "warning", "danger"})
CHART_DATA_TABLE_MODES: Final[frozenset[str]] = frozenset({"hidden", "toggle", "visible"})
SPARKLINE_TONES: Final[frozenset[str]] = frozenset({"neutral", "trend"})
NAV_LABELS: Final[frozenset[str]] = frozenset({"truncate", "wrap"})
RAIL_VARIANTS: Final[frozenset[str]] = frozenset({"labelled", "icons"})
THEME_SWITCH_LAYOUTS: Final[frozenset[str]] = frozenset({"inline", "compact", "cycle"})
FORM_LAYOUTS: Final[frozenset[str]] = frozenset({"stacked", "grid"})
# Floating panels (popover, tooltip) anchor to any of four sides; the logical
# start/end pair alone is PLACEMENTS. Toast region anchors to a corner.
ANCHOR_PLACEMENTS: Final[frozenset[str]] = frozenset({"top", "bottom", "start", "end"})
TOAST_PLACEMENTS: Final[frozenset[str]] = frozenset({"top-end", "top-start", "bottom-end", "bottom-start"})
# Marketing section and hero atmosphere / enter-reveal axes (BR-BW-MKT-007, -009).
MARKETING_ATMOSPHERES: Final[frozenset[str]] = frozenset({"none", "soft-stage"})
MARKETING_REVEALS: Final[frozenset[str]] = frozenset({"none", "enter"})
# VIZ-002: direction of change, and the opt-in judgement colour (#388).
TREND_DIRECTIONS: Final[frozenset[str]] = frozenset({"up", "down", "flat"})
SENTIMENTS: Final[frozenset[str]] = frozenset({"good", "bad"})
STAT_SIZES: Final[frozenset[str]] = size_subset("sm", "md", "lg")

# Commerce and media picker (icvoss/brickwork docs/components/commerce.md and
# media-picker.md). Heading levels are strings because the templates read
# them through {% firstof %}, which renders to text.
HEADING_LEVELS: Final[frozenset[str]] = frozenset({"2", "3", "4"})
PRICE_SIZES: Final[frozenset[str]] = size_subset("sm", "md", "lg")
PRODUCT_CARD_LAYOUTS: Final[frozenset[str]] = frozenset({"stacked", "featured"})
PRODUCT_GRID_COLUMNS: Final[frozenset[str]] = frozenset({"auto", "2", "3", "4"})
EMPTY_STATE_VARIANTS: Final[frozenset[str]] = frozenset({"no_data", "no_results"})
PRODUCT_GALLERY_ASPECTS: Final[frozenset[str]] = frozenset({"square", "portrait"})
PRODUCT_GALLERY_FITS: Final[frozenset[str]] = frozenset({"contain", "cover"})
CHOICE_CARD_COLUMNS: Final[frozenset[str]] = frozenset({"1", "2", "3"})

# The two components whose stylesheet renders only comfortable and compact.
DENSITIES_COMFORTABLE_COMPACT: Final[frozenset[str]] = frozenset({"comfortable", "compact"})

# Axis name -> closed vocabulary. Used by {% bw_options %} keyword args.
OPTION_VOCABULARIES: Final[dict[str, frozenset[str]]] = {
    "surface": SURFACES,
    "elevation": ELEVATIONS,
    # No shared "size": every component declares its own subset in
    # COMPONENT_OPTIONS (ADR-125 section 6), so none inherits the full set.
    "radius": RADII,
    "header_recipe": HEADER_RECIPES,
    "footer_recipe": FOOTER_RECIPES,
    "media_recipe": MEDIA_RECIPES,
    "band": BANDS,
    "width": WIDTHS,
    "tone": TONES,
    "spacing": SPACINGS,
    "shape": SHAPES,
    "density": DENSITIES,
}

# Per-component closed sets for axes whose values are not shared (variant,
# and size subsets). Keyed by the template path passed as ``component=`` to
# ``{% bw_options %}``. An axis listed here overrides the shared vocabulary
# for that component only; ``variant`` has no shared set.
COMPONENT_OPTIONS: Final[dict[str, dict[str, frozenset[str]]]] = {
    # Tag render targets (icvoss/django-brickwork#800). The tags validate from
    # these same sets, and the templates call {% bw_options %} on them
    # (icvoss/brickwork#320), so tag and include share one source.
    "brickwork/components/_alert.html": {
        "variant": ALERT_VARIANTS,
    },
    "brickwork/components/_button.html": {
        "variant": BUTTON_VARIANTS,
        "size": BUTTON_SIZES,
        "fit": BUTTON_FITS,
        "type": BUTTON_TYPES,
    },
    "brickwork/components/_badge.html": {
        "variant": BADGE_VARIANTS,
        "size": BADGE_SIZES,
    },
    "brickwork/components/_toast.html": {
        "variant": TOAST_VARIANTS,
        "duration": TOAST_DURATIONS,
    },
    "brickwork/components/_chip.html": {
        "variant": frozenset({"neutral", "info", "success", "warning", "danger"}),
        "size": size_subset(*SIZE_STEPS),
    },
    "brickwork/components/_card.html": {
        "size": size_subset("sm", "md", "lg"),
    },
    "brickwork/components/_callout.html": {
        "variant": frozenset({"note", "info", "success", "warning", "danger", "neutral"}),
    },
    "brickwork/components/_button_group.html": {
        "variant": frozenset({"segmented", "attached"}),
        "size": size_subset("sm", "md", "lg"),
        "button_variant": BUTTON_VARIANTS,
    },
    "brickwork/components/_divider.html": {
        "tone": TONES,
        "spacing": SPACINGS,
        "label_align": frozenset({"center", "start"}),
    },
    "brickwork/components/_avatar.html": {
        "size": AVATAR_SIZES,
        "shape": SHAPES,
    },
    "brickwork/components/_empty_state.html": {
        "surface": frozenset({"framed", "plain"}),
        "variant": frozenset({"no_data", "no_results"}),
        "size": size_subset("sm", "md"),
    },
    "brickwork/components/_page_header.html": {
        "surface": frozenset({"default", "tint"}),
    },
    "brickwork/components/_data_table.html": {
        "density": DENSITIES_COMFORTABLE_COMPACT,
        "width": frozenset({"prose", "full"}),
        "variant": frozenset({"records", "definition"}),
        "responsive": frozenset({"scroll", "stack"}),
    },
    "brickwork/components/_list_item.html": {
        "density": DENSITIES_COMFORTABLE_COMPACT,
    },
    "brickwork/components/_modal.html": {
        "size": size_subset("sm", "md", "lg", extra=("full",)),
        "header_recipe": frozenset({"plain", "muted", "bordered"}),
        "footer_recipe": frozenset({"plain", "muted", "actions"}),
    },
    # Beat Phase E (icvoss/django-brickwork#540): same header/footer recipes
    # as modal. Size stays sm/md/lg (no full: a slide-over is edge-anchored).
    "brickwork/components/_slide_over.html": {
        "size": size_subset("sm", "md", "lg"),
        "header_recipe": frozenset({"plain", "muted", "bordered"}),
        "footer_recipe": frozenset({"plain", "muted", "actions"}),
        "placement": PLACEMENTS,
    },
    # Every remaining template under django/templates that documents a closed
    # option (icvoss/brickwork#320, icvoss/django-brickwork#800). Axes that
    # carry the shared vocabulary (card surface/elevation/radius/recipes, form
    # density, marketing band and width) are served by OPTION_VOCABULARIES and
    # are not repeated here.
    "brickwork/components/_account_menu.html": {"placement": PLACEMENTS},
    "brickwork/components/_banner.html": {
        "variant": frozenset({"info", "success", "warning", "danger", "neutral"}),
        "edge": frozenset({"top", "bottom"}),
    },
    "brickwork/components/_chart_card.html": {"legend_position": frozenset({"top", "bottom", "side"})},
    "brickwork/components/_chart_data_table.html": {"mode": CHART_DATA_TABLE_MODES},
    "brickwork/components/_combobox.html": {"size": COMBOBOX_SIZES, "filter_mode": FILTER_MODES},
    "brickwork/components/_disclosure.html": {"variant": frozenset({"bordered", "divided"})},
    "brickwork/components/_dropdown.html": {
        "placement": PLACEMENTS,
        "trigger_variant": BUTTON_VARIANTS,
        "trigger_mode": TRIGGER_MODES,
    },
    "brickwork/components/_gauge.html": {"size": GAUGE_SIZES, "threshold_token": GAUGE_THRESHOLD_TOKENS},
    "brickwork/components/_popover.html": {"placement": ANCHOR_PLACEMENTS, "trigger_variant": BUTTON_VARIANTS},
    "brickwork/components/_preview_frame.html": {"scale": frozenset({"full", "card"})},
    "brickwork/components/_skeleton.html": {"variant": SKELETON_VARIANTS},
    "brickwork/components/_sparkline.html": {
        "tone": SPARKLINE_TONES,
        "direction": TREND_DIRECTIONS,
    },
    "brickwork/components/_stat.html": {
        "trend": TREND_DIRECTIONS,
        "sentiment": SENTIMENTS,
        "size": STAT_SIZES,
        "chrome": frozenset({"card", "plain", "bordered"}),
    },
    "brickwork/components/_stat_comparison.html": {
        "trend": TREND_DIRECTIONS,
        "sentiment": SENTIMENTS,
        "size": STAT_SIZES,
    },
    "brickwork/components/_price.html": {"size": PRICE_SIZES},
    "brickwork/components/_product_card.html": {
        "layout": PRODUCT_CARD_LAYOUTS,
        "heading_level": HEADING_LEVELS,
    },
    "brickwork/components/_product_grid.html": {
        "columns": PRODUCT_GRID_COLUMNS,
        "heading_level": HEADING_LEVELS,
    },
    "brickwork/components/_cart_summary.html": {"heading_level": HEADING_LEVELS},
    "brickwork/components/_media_picker.html": {"empty_variant": EMPTY_STATE_VARIANTS},
    "brickwork/components/_product_gallery.html": {
        "aspect": PRODUCT_GALLERY_ASPECTS,
        "fit": PRODUCT_GALLERY_FITS,
    },
    "brickwork/components/_choice_cards.html": {"columns": CHOICE_CARD_COLUMNS},
    "brickwork/components/_stepper.html": {
        "orientation": NAV_ORIENTATIONS,
        "mode": frozenset({"progress", "sequence"}),
    },
    "brickwork/components/_tabs.html": {"variant": TAB_VARIANTS},
    "brickwork/components/_theme_switch.html": {"layout": THEME_SWITCH_LAYOUTS, "placement": PLACEMENTS},
    "brickwork/components/_toast_region.html": {"placement": TOAST_PLACEMENTS},
    "brickwork/components/_tooltip.html": {"placement": ANCHOR_PLACEMENTS},
    "brickwork/components/_trend_indicator.html": {"trend": TREND_DIRECTIONS, "sentiment": SENTIMENTS},
    "brickwork/components/_version_switch.html": {"placement": PLACEMENTS},
    # Validated on include as well as by their tags (icvoss/brickwork#296).
    "brickwork/components/_filter_bar.html": {"submit_variant": BUTTON_VARIANTS},
    "brickwork/components/_token_specimen.html": {"heading_level": frozenset({"sm", "md", "lg"})},
    "brickwork/forms/_form.html": {"layout": FORM_LAYOUTS},
    "brickwork/nav/_nav.html": {"orientation": NAV_ORIENTATIONS, "labels": NAV_LABELS},
    "brickwork/nav/_nav_rail.html": {"variant": RAIL_VARIANTS},
    "brickwork/shell/app.html": {"layout": frozenset({"sidebar", "topbar", "regions"})},
    "brickwork_marketing/components/_cta.html": {"align": frozenset({"center", "start"})},
    # columns arrives as an int or a digit string; the template normalises it
    # through {% firstof %}, which renders a string (icvoss/brickwork#344).
    "brickwork_marketing/components/_feature_grid.html": {
        "variant": frozenset({"cards", "bordered"}),
        "columns": frozenset({"2", "3", "4"}),
    },
    "brickwork_marketing/components/_hero.html": {
        "align": frozenset({"start", "center", "end"}),
        "eyebrow_marker": frozenset({"none", "rule"}),
        "eyebrow_tone": frozenset({"accent", "sentence"}),
        "media_placement": frozenset({"below", "behind", "beside", "above"}),
        "media_shape": frozenset({"default", "circle"}),
        "atmosphere": MARKETING_ATMOSPHERES,
        "reveal": MARKETING_REVEALS,
    },
    "brickwork_marketing/components/_portrait.html": {"align": frozenset({"start", "end"})},
    # heading_level keeps the tier names in the page outline (WCAG 1.3.1):
    # _pricing_table.html passes "3" under its own h2 and "2" without one.
    "brickwork_marketing/components/_pricing_tier.html": {"heading_level": HEADING_LEVELS},
    "brickwork_marketing/components/_product_shot.html": {"window": frozenset({"none", "light"})},
    "brickwork_marketing/components/_proof_collage.html": {"layout": frozenset({"collage", "page"})},
    "brickwork_marketing/components/_section.html": {
        "atmosphere": MARKETING_ATMOSPHERES,
        "reveal": MARKETING_REVEALS,
    },
    "brickwork_marketing/components/_stat_band.html": {
        "align": frozenset({"center", "start"}),
        "chrome": frozenset({"card", "plain"}),
    },
}


def _is_omitted(value: object) -> bool:
    """True when the caller did not supply an option (use the authored default).

    Django resolves missing template variables to ``""``. Whitespace-only is
    omitted. ``False`` / ``0`` are not appearance options here.
    """
    if value is None:
        return True
    if isinstance(value, str):
        return not value.strip()
    return False


def validate_options(*, component: str = "component", **options: object) -> None:
    """Raise ``TemplateSyntaxError`` when a supplied option is outside its set.

    Omitted values (missing / empty string) are skipped so existing call sites
    stay byte-identical. An explicit value must be a string in the closed set.
    Per-component vocabularies in ``COMPONENT_OPTIONS`` win over the shared
    ``OPTION_VOCABULARIES`` for the same axis name.
    """
    component_sets = COMPONENT_OPTIONS.get(component, {})
    for name, value in options.items():
        if _is_omitted(value):
            continue
        vocabulary = component_sets.get(name) or OPTION_VOCABULARIES.get(name)
        if vocabulary is None and name == "size":
            raise TemplateSyntaxError(
                f"bw_options on {component}: this component declares no size subset, so size= is unsupported. "
                f"Size steps are {list(SIZE_STEPS)} but each component declares the ones it renders "
                f"(COMPONENT_OPTIONS)."
            )
        if vocabulary is None:
            known = sorted({*OPTION_VOCABULARIES, *component_sets})
            raise TemplateSyntaxError(
                f"bw_options on {component}: unknown appearance axis {name!r}. Known axes: {known}."
            )
        if not isinstance(value, str):
            raise TemplateSyntaxError(
                f"{component} {name}= must be a string drawn from {sorted(vocabulary)}, got {value!r}."
            )
        if value not in vocabulary:
            raise TemplateSyntaxError(f"{component} {name}= must be one of {sorted(vocabulary)}, got {value!r}.")

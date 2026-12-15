"""Unit tests for the {% bw_nav_header %} and {% bw_nav_rail %} renderers.

Two additional renderers over the SAME prepared NavItem tree bw_nav consumes
(brickwork#102 the horizontal marketing-header row, brickwork#82 the compact
two-tier rail). Both share bw_nav's prepare pipeline (URL resolution, the
BRICKWORK_NAV_FALLBACK handling, active/ancestor state, the NAV-019 href
seam), so these tests cover the render contracts that differ per renderer:
the flat-by-design flattening rules, the per-renderer class vocabulary, and
aria-current placement. bw_nav's own output stays byte-compatible; the guard
test at the bottom pins that no new class vocabulary leaks into it.
"""

from __future__ import annotations

import re

import pytest
from django.template import Context, Template, TemplateSyntaxError
from django.test import RequestFactory, override_settings

from brickwork.models import NavItem


def _render(tag: str, items, *, path: str | None = None, active: NavItem | None = None) -> str:
    source = "{% load brickwork_nav %}{% " + tag + " items=items active=active %}"
    ctx = {"items": items, "active": active}
    if path is not None:
        ctx["request"] = RequestFactory().get(path)
    return Template(source).render(Context(ctx))


# --- {% bw_nav_header %}: the marketing-header row (#102) ------------------


def test_header_renders_its_own_class_vocabulary() -> None:
    out = _render("bw_nav_header", (NavItem(key="d", label="Docs", href="/docs/"),))
    assert "bw-nav-header__list" in out
    assert "bw-nav-header__link" in out
    # never the sidebar renderer's classes: the two skins are independent
    assert "bw-nav__list" not in out
    assert "bw-nav__link" not in out


def test_header_emits_a_list_not_a_nav_landmark() -> None:
    # callers place the tag inside a labelled <nav> (the marketing shell's
    # marketing_nav block already is one), so the renderer must not nest one.
    out = _render("bw_nav_header", (NavItem(key="d", label="Docs", href="/docs/"),))
    assert "<nav" not in out
    assert '<ul class="bw-nav-header__list" role="list">' in out


def test_header_href_item_active_by_path_with_aria_current() -> None:
    # the NAV-019 href seam (CMS menus) keeps active state in the header row
    out = _render(
        "bw_nav_header",
        (NavItem(key="d", label="Docs", href="/docs/"),),
        path="/docs/",
    )
    assert "bw-nav-header__link--active" in out
    assert 'aria-current="page"' in out


def test_header_href_item_inactive_on_other_path() -> None:
    out = _render(
        "bw_nav_header",
        (NavItem(key="d", label="Docs", href="/docs/"),),
        path="/pricing/",
    )
    assert "bw-nav-header__link--active" not in out
    assert 'aria-current="page"' not in out


def test_header_ancestor_gets_treatment_without_aria_current() -> None:
    child = NavItem(key="detail", label="Detail", href="/projects/detail/")
    parent = NavItem(key="projects", label="Projects", href="/projects/", children=(child,))
    out = _render("bw_nav_header", (parent,), active=child)
    assert "bw-nav-header__link--active-ancestor" in out
    # aria-current marks the exact page only; the ancestor is visual treatment
    assert 'aria-current="page"' not in out


def test_header_does_not_render_children_of_link_items() -> None:
    # flat by design: a link item's subtree belongs elsewhere (a drawer, the
    # page body); the header shows the parent with ancestor state only.
    child = NavItem(key="archived", label="Archived widgets", href="/projects/archived/")
    parent = NavItem(key="projects", label="Projects", href="/projects/", children=(child,))
    out = _render("bw_nav_header", (parent,))
    assert "Projects" in out
    assert "Archived widgets" not in out


def test_header_flattens_section_headers_to_top_level_items() -> None:
    header = NavItem(
        key="grp",
        label="Admin",
        section_header=True,
        children=(
            NavItem(key="settings", label="Settings", href="/settings/"),
            NavItem(key="billing", label="Billing", href="/billing/"),
        ),
    )
    out = _render("bw_nav_header", (header,))
    # the children join the row; the group label has no place in a one-line
    # header and is not rendered
    assert "Settings" in out
    assert "Billing" in out
    assert "Admin" not in out
    assert "bw-nav__section-label" not in out


def test_header_external_link_keeps_new_tab_and_affordance() -> None:
    out = _render("bw_nav_header", (NavItem(key="x", label="Docs", external_url="https://x.test"),))
    assert 'target="_blank"' in out
    assert 'rel="noopener noreferrer"' in out
    assert "bw-nav-header__external" in out


def test_header_badge_renders_as_chip() -> None:
    out = _render("bw_nav_header", (NavItem(key="i", label="Inbox", href="/inbox/", badge=7),))
    assert "bw-nav-header__badge" in out
    assert "7" in out


@override_settings(BRICKWORK_NAV_FALLBACK="disabled")
def test_header_disabled_fallback_renders_aria_disabled_span() -> None:
    out = _render("bw_nav_header", (NavItem(key="bad", label="Bad", url_name="does-not-exist"),))
    assert "bw-nav-header__link--disabled" in out
    assert 'aria-disabled="true"' in out


def test_header_bad_url_omitted_under_default_fallback() -> None:
    out = _render("bw_nav_header", (NavItem(key="bad", label="Bad", url_name="does-not-exist"),))
    assert "Bad" not in out


# --- {% bw_nav_rail %}: the compact two-tier rail (#82) --------------------


def test_rail_renders_icon_and_visible_label() -> None:
    out = _render("bw_nav_rail", (NavItem(key="h", label="Home", href="/", icon="home"),))
    assert "bw-nav-rail__list" in out
    assert "bw-nav-rail__icon" in out
    assert "bw-nav-rail__label" in out
    assert "Home" in out
    # the label is a designed visible caption, never clipped out of view
    assert "bw-visually-hidden" not in out


def test_rail_emits_a_list_not_a_nav_landmark() -> None:
    out = _render("bw_nav_rail", (NavItem(key="h", label="Home", href="/"),))
    assert "<nav" not in out
    # The default labelled variant marks its list so the regions layout can
    # size the rail track to it (icvoss/django-brickwork#838).
    assert '<ul class="bw-nav-rail__list bw-nav-rail__list--labelled" role="list">' in out


def test_rail_entry_is_a_real_link() -> None:
    # a rail entry navigates; it is never a JS-only trigger (BR-BW-HTMX-001)
    out = _render("bw_nav_rail", (NavItem(key="h", label="Home", href="/home/"),))
    assert '<a class="bw-nav-rail__link' in out
    assert 'href="/home/"' in out


def test_rail_href_item_active_by_path_with_aria_current() -> None:
    out = _render(
        "bw_nav_rail",
        (NavItem(key="h", label="Home", href="/home/"),),
        path="/home/",
    )
    assert "bw-nav-rail__link--active" in out
    assert 'aria-current="page"' in out


def test_rail_ancestor_area_gets_treatment_without_aria_current() -> None:
    # the rail highlights its AREA: a descendant route lights the rail entry,
    # while the exact aria-current lives in the contextual tier's render
    child = NavItem(key="detail", label="Detail", href="/projects/detail/")
    parent = NavItem(key="projects", label="Projects", href="/projects/", children=(child,))
    out = _render("bw_nav_rail", (parent,), active=child)
    assert "bw-nav-rail__link--active-ancestor" in out
    assert 'aria-current="page"' not in out


def test_rail_does_not_render_children_of_link_items() -> None:
    # children belong to the paired contextual {% bw_nav %}, never the rail
    child = NavItem(key="archived", label="Archived widgets", href="/projects/archived/")
    parent = NavItem(key="projects", label="Projects", href="/projects/", children=(child,))
    out = _render("bw_nav_rail", (parent,))
    assert "Projects" in out
    assert "Archived widgets" not in out


def test_rail_flattens_section_headers_to_rail_entries() -> None:
    header = NavItem(
        key="grp",
        label="Admin",
        section_header=True,
        children=(NavItem(key="settings", label="Settings", href="/settings/"),),
    )
    out = _render("bw_nav_rail", (header,))
    assert "Settings" in out
    # the collapsed-rail precedent (SHL-004): the group label is not rendered
    assert "Admin" not in out


def test_rail_badge_renders_as_corner_chip() -> None:
    out = _render("bw_nav_rail", (NavItem(key="i", label="Inbox", href="/inbox/", badge=12),))
    assert "bw-nav-rail__badge" in out
    assert "12" in out


def test_rail_external_link_keeps_new_tab_and_affordance() -> None:
    out = _render("bw_nav_rail", (NavItem(key="x", label="Docs", external_url="https://x.test"),))
    assert 'target="_blank"' in out
    assert 'rel="noopener noreferrer"' in out
    assert "bw-nav-rail__external" in out


@override_settings(BRICKWORK_NAV_FALLBACK="disabled")
def test_rail_disabled_fallback_renders_aria_disabled_span() -> None:
    out = _render("bw_nav_rail", (NavItem(key="bad", label="Bad", url_name="does-not-exist"),))
    assert "bw-nav-rail__link--disabled" in out
    assert 'aria-disabled="true"' in out


def test_rail_bad_url_omitted_under_default_fallback() -> None:
    out = _render("bw_nav_rail", (NavItem(key="bad", label="Bad", url_name="does-not-exist"),))
    assert "Bad" not in out


def test_rail_icons_variant_adds_modifier_class() -> None:
    # brickwork#701 / #745: variant="icons" is opt-in; labelled remains the default
    labelled = _render("bw_nav_rail", (NavItem(key="h", label="Home", href="/", icon="home"),))
    assert "bw-nav-rail__list--icons" not in labelled
    icons = Template("{% load brickwork_nav %}{% bw_nav_rail items=items variant='icons' %}").render(
        Context({"items": (NavItem(key="h", label="Home", href="/", icon="home"),)})
    )
    assert "bw-nav-rail__list--icons" in icons
    assert "bw-nav-rail__label" in icons  # label stays in the tree for a11y
    assert "Home" in icons


def test_rail_variant_rejects_unknown_value() -> None:
    from django.template import TemplateSyntaxError

    with pytest.raises(TemplateSyntaxError, match="variant"):
        Template("{% load brickwork_nav %}{% bw_nav_rail items=items variant='wide' %}").render(
            Context({"items": (NavItem(key="h", label="Home", href="/"),)})
        )


def test_rail_variant_rejects_global_density_values() -> None:
    # ADR-125: "compact" is a value of the global density axis, never a rail variant
    from django.template import TemplateSyntaxError

    with pytest.raises(TemplateSyntaxError, match="variant"):
        Template("{% load brickwork_nav %}{% bw_nav_rail items=items variant='compact' %}").render(
            Context({"items": (NavItem(key="h", label="Home", href="/"),)})
        )


def test_rail_density_is_a_deprecated_spelling_of_variant() -> None:
    # #745: density="labelled|icons" keeps working for the deprecation window
    items = (NavItem(key="h", label="Home", href="/", icon="home"),)
    with pytest.warns(DeprecationWarning, match="variant"):
        out = Template("{% load brickwork_nav %}{% bw_nav_rail items=items density='icons' %}").render(
            Context({"items": items})
        )
    assert "bw-nav-rail__list--icons" in out


def test_rail_density_rejects_unknown_value_and_names_variant() -> None:
    from django.template import TemplateSyntaxError

    with pytest.warns(DeprecationWarning), pytest.raises(TemplateSyntaxError, match="variant"):
        Template("{% load brickwork_nav %}{% bw_nav_rail items=items density='wide' %}").render(
            Context({"items": (NavItem(key="h", label="Home", href="/"),)})
        )


def test_rail_variant_and_conflicting_density_raises() -> None:
    from django.template import TemplateSyntaxError

    with pytest.warns(DeprecationWarning), pytest.raises(TemplateSyntaxError, match="pass variant"):
        Template("{% load brickwork_nav %}{% bw_nav_rail items=items variant='icons' density='labelled' %}").render(
            Context({"items": (NavItem(key="h", label="Home", href="/"),)})
        )


def test_rail_menu_trigger_renders_a_disclosure_button_without_menu_semantics() -> None:
    # brickwork#702: menu triggers are buttons, not links; pair with {% bw_flyout %}.
    # icvoss/brickwork#289: the flyout is a disclosure (aria-controls +
    # aria-expanded), so the trigger promises no menu.
    out = _render(
        "bw_nav_rail",
        (
            NavItem(
                key="channels",
                label="Channels",
                menu_trigger=True,
                icon="folder",
                children=(NavItem(key="email", label="Email", href="/channels/email/"),),
            ),
        ),
    )
    assert "<button" in out
    assert 'aria-controls="bw-flyout-channels"' in out
    assert "aria-haspopup" not in out
    assert 'aria-expanded="false"' in out
    assert "bw-nav-rail__trigger" in out
    assert 'data-bw-nav-menu-trigger="channels"' in out
    assert "<a " not in out
    assert "Channels" in out


def test_rail_menu_trigger_does_not_render_children() -> None:
    child = NavItem(key="email", label="Email", href="/channels/email/")
    parent = NavItem(key="channels", label="Channels", menu_trigger=True, children=(child,))
    out = _render("bw_nav_rail", (parent,))
    assert "Channels" in out
    assert "Email" not in out


def test_bw_nav_renders_menu_trigger_as_section_for_no_js_floor() -> None:
    # mobile / sidebar tree: trigger label + reachable children (no button)
    child = NavItem(key="email", label="Email", href="/channels/email/")
    parent = NavItem(key="channels", label="Channels", menu_trigger=True, children=(child,))
    out = _render("bw_nav", (parent,))
    assert "bw-nav__section-label" in out
    assert "Channels" in out
    assert 'href="/channels/email/"' in out
    assert "<button" not in out


# --- byte-compat guard: bw_nav is untouched by the new renderers -----------


def test_bw_nav_output_carries_no_new_renderer_vocabulary() -> None:
    # the sibling renderers are additive: the existing renderer's DOM keeps
    # its exact class vocabulary for existing callers (and their CSS)
    items = (
        NavItem(key="d", label="Docs", href="/docs/"),
        NavItem(
            key="grp",
            label="Admin",
            section_header=True,
            children=(NavItem(key="s", label="Settings", href="/settings/"),),
        ),
    )
    out = _render("bw_nav", items)
    assert "bw-nav__list" in out
    assert "bw-nav__link" in out
    assert "bw-nav__section-label" in out
    assert "bw-nav-header" not in out
    assert "bw-nav-rail" not in out


# --- {% bw_flyout %}: rail flyout companion (#758) -------------------------


def test_bw_flyout_from_panels_mapping() -> None:
    source = "{% load brickwork_nav %}{% bw_flyout panels=panels %}"
    panels = {
        "channels": (
            {"href": "/channels/email/", "label": "Email", "badge": 3},
            {"href": "/channels/sms/", "label": "SMS"},
        ),
    }
    out = Template(source).render(Context({"panels": panels}))
    assert 'class="bw-flyout"' in out
    assert 'x-data="bwNavFlyout()"' in out
    assert 'data-bw-flyout-panel="channels"' in out
    assert 'href="/channels/email/"' in out
    assert "bw-flyout__badge" in out
    assert "Email" in out
    assert "SMS" in out


def test_bw_flyout_from_menu_trigger_items() -> None:
    child = NavItem(key="email", label="Email", href="/channels/email/")
    parent = NavItem(key="channels", label="Channels", menu_trigger=True, children=(child,))
    source = "{% load brickwork_nav %}{% bw_flyout items=items %}"
    out = Template(source).render(Context({"items": (parent,)}))
    assert 'data-bw-flyout-panel="channels"' in out
    assert 'href="/channels/email/"' in out
    assert "Email" in out


def test_bw_flyout_rejects_both_panels_and_items() -> None:
    with pytest.raises(TemplateSyntaxError, match="not both"):
        Template("{% load brickwork_nav %}{% bw_flyout panels=panels items=items %}").render(
            Context({"panels": {}, "items": ()})
        )


def test_bw_flyout_requires_panels_or_items() -> None:
    with pytest.raises(TemplateSyntaxError, match="requires panels"):
        Template("{% load brickwork_nav %}{% bw_flyout %}").render(Context())


def test_rail_menu_trigger_always_carries_aria_controls() -> None:
    # The mirrored rail template emits aria-controls unconditionally, so a
    # trigger whose panel comes from the panels= form (no NavItem children)
    # still points at its panel.
    out = _render(
        "bw_nav_rail",
        (NavItem(key="channels", label="Channels", menu_trigger=True, icon="folder"),),
    )
    assert 'aria-controls="bw-flyout-channels"' in out
    assert "aria-haspopup" not in out


def test_rail_aria_controls_targets_the_id_the_flyout_renders() -> None:
    child = NavItem(key="email", label="Email", href="/channels/email/")
    parent = NavItem(key="channels", label="Channels", menu_trigger=True, children=(child,))
    rail = _render("bw_nav_rail", (parent,))
    flyout = _render("bw_flyout", (parent,))
    assert 'aria-controls="bw-flyout-channels"' in rail
    assert 'id="bw-flyout-channels"' in flyout


# --- {% bw_flyout %}: disclosure navigation pattern (icvoss/brickwork#289) ---


def test_bw_flyout_panel_is_a_labelled_nav_with_no_menu_roles() -> None:
    out = Template("{% load brickwork_nav %}{% bw_flyout panels=panels %}").render(
        Context({"panels": {"channels": ({"href": "/channels/email/", "label": "Email"},)}})
    )
    assert re.search(r'<nav\s+class="bw-flyout__panel"', out)
    assert 'id="bw-flyout-channels"' in out
    assert 'aria-label="channels"' in out
    assert "<a " in out
    assert 'role="menu"' not in out
    assert 'role="menuitem"' not in out
    assert 'role="none"' not in out
    assert "aria-haspopup" not in out


def test_bw_flyout_panels_mapping_label_names_the_landmark() -> None:
    out = Template("{% load brickwork_nav %}{% bw_flyout panels=panels %}").render(
        Context(
            {
                "panels": {
                    "channels": {
                        "label": "Channels",
                        "links": ({"href": "/channels/email/", "label": "Email"},),
                    }
                }
            }
        )
    )
    assert 'aria-label="Channels"' in out
    assert 'data-bw-flyout-panel="channels"' in out
    assert 'href="/channels/email/"' in out


def test_bw_flyout_menu_trigger_label_names_the_landmark_not_the_key() -> None:
    child = NavItem(key="email", label="Email", href="/channels/email/")
    parent = NavItem(key="chan-1", label="Customer channels", menu_trigger=True, children=(child,))
    out = _render("bw_flyout", (parent,))
    assert 'aria-label="Customer channels"' in out
    assert 'aria-label="chan-1"' not in out
    assert 'id="bw-flyout-chan-1"' in out


def test_bw_flyout_childless_menu_trigger_builds_no_panel() -> None:
    other = NavItem(key="a", label="A", menu_trigger=True, children=(NavItem(key="b", label="B", href="/b/"),))
    bare = NavItem(key="bare", label="Bare", menu_trigger=True)
    out = _render("bw_flyout", (bare, other))
    assert 'id="bw-flyout-bare"' not in out
    assert 'id="bw-flyout-a"' in out


@pytest.mark.parametrize("key", ["has space", "", "   ", "a\tb"])
def test_bw_flyout_rejects_a_panel_key_that_is_empty_or_has_whitespace(key: str) -> None:
    with pytest.raises(TemplateSyntaxError, match="not id-safe"):
        Template("{% load brickwork_nav %}{% bw_flyout panels=panels %}").render(
            Context({"panels": {key: ({"href": "/x/", "label": "X"},)}})
        )


@pytest.mark.parametrize("key", ["12", "sales.orders", "app:orders", "a_b-c"])
def test_bw_flyout_accepts_any_whitespace_free_panel_key(key: str) -> None:
    out = Template("{% load brickwork_nav %}{% bw_flyout panels=panels %}").render(
        Context({"panels": {key: ({"href": "/x/", "label": "X"},)}})
    )
    assert f'id="bw-flyout-{key}"' in out
    assert f'data-bw-flyout-panel="{key}"' in out


def test_bw_flyout_panel_key_is_stripped() -> None:
    out = Template("{% load brickwork_nav %}{% bw_flyout panels=panels %}").render(
        Context({"panels": {" channels ": ({"href": "/x/", "label": "X"},)}})
    )
    assert 'id="bw-flyout-channels"' in out


def test_bw_flyout_blank_panel_label_falls_back_to_the_key() -> None:
    out = Template("{% load brickwork_nav %}{% bw_flyout panels=panels %}").render(
        Context({"panels": {"channels": {"label": "   ", "links": ({"href": "/x/", "label": "X"},)}}})
    )
    assert 'aria-label="channels"' in out


def test_bw_flyout_rejects_a_whitespace_menu_trigger_key() -> None:
    child = NavItem(key="email", label="Email", href="/channels/email/")
    parent = NavItem(key="has space", label="Channels", menu_trigger=True, children=(child,))
    with pytest.raises(TemplateSyntaxError, match="not id-safe"):
        _render("bw_flyout", (parent,))


@pytest.mark.parametrize(
    "bad",
    [{"label": "Channels"}, {"links": (), "title": "x"}],
    ids=["missing-links", "unknown-key"],
)
def test_bw_flyout_rejects_a_malformed_panel_mapping(bad: dict) -> None:
    with pytest.raises(TemplateSyntaxError, match=r"takes exactly the keys label \(optional\) and links \(required\)"):
        Template("{% load brickwork_nav %}{% bw_flyout panels=panels %}").render(Context({"panels": {"channels": bad}}))

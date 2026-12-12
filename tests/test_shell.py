"""App-shell render tests (SHL region + the no-JS floor, BR-BW-HTMX-001).

The shell must render a complete, navigable document with NO JavaScript required:
no <script> tag is emitted by the shell itself, the sidebar toggle and mobile
drawer are native <details>, and a skip link is always present. These render the
shipped templates through Django's engine directly (no testapp needed for a pure
structural render).
"""

from __future__ import annotations

import re

import pytest
from django.template.loader import render_to_string

SHELLS = ["brickwork/shell/app.html", "brickwork/shell/auth.html", "brickwork/shell/centred.html"]


def _render(template: str, **context: object) -> str:
    return render_to_string(template, context)


# --- the no-JS floor (BR-BW-HTMX-001) -------------------------------------


@pytest.mark.parametrize("template", SHELLS)
def test_shell_emits_no_script_tag(template: str) -> None:
    # The shell itself loads no JS. A consumer adds Alpine/htmx via the head_js/
    # body_js blocks; the bare shell must be script-free so the no-JS floor holds.
    # (The one exception is the DEBUG-only registration detector, brickwork#87,
    # gated on bw_debug and absent here; see the detector tests below.)
    html = _render(template)
    assert "<script" not in html.lower(), f"{template} emitted a <script> tag"


# --- the DEBUG-only registration detector (brickwork#87) --------------------


def test_registration_detector_absent_without_bw_debug() -> None:
    # Production posture: bw_debug unset (or False) ships zero script bytes,
    # so the no-JS floor and CSP posture of a production page are untouched.
    assert "data-bw-registration-check" not in _render("brickwork/shell/app.html")
    assert "data-bw-registration-check" not in _render("brickwork/shell/app.html", bw_debug=False)


@pytest.mark.parametrize("template", SHELLS)
def test_registration_detector_renders_with_bw_debug(template: str) -> None:
    # With bw_debug on (the theme context processor maps settings.DEBUG onto
    # it), every shell carries the inline detectors that turn silent wiring
    # traps into console warnings (registration #87, CSS duplicate #271).
    html = _render(template, bw_debug=True)
    assert "data-bw-registration-check" in html
    assert "registerBrickworkComponents(Alpine)" in html
    assert "data-bw-css-duplicate-check" in html
    assert "brickwork/dist/brickwork.css" in html
    assert "console.warn" in html
    # it keys on the marker registerBrickworkComponents stamps on <html>
    assert "data-bw-js-registered" in html


def test_css_duplicate_detector_absent_without_bw_debug() -> None:
    assert "data-bw-css-duplicate-check" not in _render("brickwork/shell/app.html")
    assert "data-bw-css-duplicate-check" not in _render("brickwork/shell/app.html", bw_debug=False)


def test_registration_detector_block_can_be_overridden_away() -> None:
    # The documented CSP escape hatch: a consumer overrides the block (to add
    # a nonce or to empty it) without forking the shell. Emptying it removes
    # both DEBUG detectors (#87 and #271).
    from django.template import Context, Template

    child = Template("{% extends 'brickwork/shell/app.html' %}{% block bw_js_registration_check %}{% endblock %}")
    html = child.render(Context({"bw_debug": True}))
    assert "data-bw-registration-check" not in html
    assert "data-bw-css-duplicate-check" not in html


@pytest.mark.parametrize("template", SHELLS)
def test_shell_leaks_no_template_comment_text(template: str) -> None:
    # A multi-line {# ... #} inline comment is NOT stripped by Django (inline
    # comments are single-line only), so it renders literally to the page. This
    # shipped as a visible-comment bug in 0.1.1 (seen on demo.vendablyconnect.com).
    # The rendered output must contain no comment markers and none of the known
    # comment prose.
    html = _render(template)
    assert "{#" not in html and "#}" not in html, f"{template} leaked a {{# #}} comment marker"
    for phrase in ("Skip link:", "first focusable element", "the audit found"):
        assert phrase not in html, f"{template} leaked comment text: {phrase!r}"


def test_no_shipped_template_uses_a_multiline_inline_comment() -> None:
    # Source-level guard against the whole bug class: Django's {# #} inline comment
    # is single-line only; a {# that spans to a later line is NOT stripped and
    # renders literally. Every multi-line comment must use {% comment %} instead.
    # This scans every shipped template (not just src/brickwork/templates/) so the
    # bug cannot recur in one we do not have an explicit render test for: examples/,
    # marketing/templates/, and any future template-bearing directory are covered
    # by construction rather than by an enumerated list of roots (issue #384).
    import pathlib

    package_dir = pathlib.Path(__file__).resolve().parent.parent / "src" / "brickwork"
    offenders: list[str] = []
    for path in package_dir.rglob("*.html"):
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            # an opening {# with no closing #} on the same line = multi-line comment
            if "{#" in line and "#}" not in line.split("{#", 1)[1]:
                offenders.append(f"{path.relative_to(package_dir)}:{lineno}")
    assert not offenders, (
        f"multi-line {{# #}} inline comments render literally; use {{% comment %}} instead. Offenders: {offenders}"
    )


@pytest.mark.parametrize("template", SHELLS)
def test_shell_has_a_skip_link_to_main(template: str) -> None:
    html = _render(template)
    assert 'class="bw-skip-link"' in html
    assert 'href="#bw-main"' in html
    assert 'id="bw-main"' in html


@pytest.mark.parametrize("template", SHELLS)
def test_shell_is_a_complete_document(template: str) -> None:
    html = _render(template)
    assert html.lstrip().lower().startswith("<!doctype html>")
    assert "<html" in html and "</html>" in html
    assert "</body>" in html


# --- toast region wiring (BR-BW-HTMX-005) -----------------------------------


@pytest.mark.parametrize("template", SHELLS)
def test_shell_toast_region_defaults_to_top_end(template: str) -> None:
    # _toast_region.html renders its placement modifier off a `placement`
    # context variable (the ADR-060 rename). shell/base.html resolves
    # bw_toast_position and must include with placement=, not the old
    # `position=` key, or every shell page silently loses the ability to
    # move the toast region and always renders the top-end default.
    html = _render(template)
    assert "bw-toast-region--top-end" in html


@pytest.mark.parametrize("template", SHELLS)
def test_shell_bw_toast_position_context_var_moves_the_region(template: str) -> None:
    html = _render(template, bw_toast_position="bottom-start")
    assert "bw-toast-region--bottom-start" in html
    assert "bw-toast-region--top-end" not in html


# --- theme / density / direction attributes (four axes) --------------------


def test_shell_defaults_are_light_comfortable_ltr() -> None:
    html = _render("brickwork/shell/app.html")
    assert 'data-theme="light"' in html
    assert 'data-density="comfortable"' in html
    assert 'dir="ltr"' in html


def test_shell_honours_theme_density_dir_context() -> None:
    html = _render(
        "brickwork/shell/app.html",
        bw_theme="dark",
        bw_density="compact",
        bw_dir="rtl",
    )
    assert 'data-theme="dark"' in html
    assert 'data-density="compact"' in html
    assert 'dir="rtl"' in html


def test_shell_links_the_stable_css_artefact() -> None:
    html = _render("brickwork/shell/app.html")
    # referenced by plain {% static %}, stable filename (no hash)
    assert re.search(r'href="[^"]*brickwork/dist/brickwork\.css"', html)


# --- app shell structure (SHL region) --------------------------------------


def test_app_shell_has_sidebar_topbar_workspace() -> None:
    html = _render("brickwork/shell/app.html")
    assert 'class="bw-sidebar"' in html
    assert 'class="bw-topbar"' in html
    assert 'class="bw-workspace"' in html


def test_app_shell_mobile_drawer_is_native_details() -> None:
    # SHL-015/016: the mobile nav is a native <details>/<summary>, so it works
    # with zero JS. Assert the drawer is a real <details>, not a JS widget.
    html = _render("brickwork/shell/app.html")
    assert "<details" in html
    assert "<summary" in html
    assert 'class="bw-drawer"' in html


def test_app_shell_named_blocks_render_content() -> None:
    # A page filling a block gets its content in the right region. Use the
    # template engine with a child template extending the shell.
    from django.template import Context, Template

    child = Template(
        "{% extends 'brickwork/shell/app.html' %}"
        "{% block content %}<p id='probe'>hello workspace</p>{% endblock %}"
        "{% block topbar_search %}<input id='search'>{% endblock %}"
    )
    html = child.render(Context({}))
    assert "<p id='probe'>hello workspace</p>" in html
    assert "<input id='search'>" in html
    # the probe lands inside the workspace/content region
    assert html.index('id="bw-main"') < html.index("id='probe'")


def test_app_shell_wraps_brand_blocks_for_collapse(  # brickwork#93
) -> None:
    # brand_logo and brand_wordmark render inside brickwork-owned wrapper
    # elements (.bw-sidebar__brand-mark / __brand-wordmark) so the collapsed
    # rail can keep the mark and hide the wordmark without knowing the
    # consumer's own inner markup or classes. The wrappers must contain the
    # filled block content.
    from django.template import Context, Template

    child = Template(
        "{% extends 'brickwork/shell/app.html' %}"
        "{% block brand_logo %}<img id='mark' src='/m.svg'>{% endblock %}"
        "{% block brand_wordmark %}<span id='word'>Acme</span>{% endblock %}"
    )
    html = child.render(Context({}))
    assert "<span class=\"bw-sidebar__brand-mark\"><img id='mark' src='/m.svg'></span>" in html
    assert "<span class=\"bw-sidebar__brand-wordmark\"><span id='word'>Acme</span></span>" in html
    # both wrappers sit inside the sidebar header, before the toggle
    assert html.index("bw-sidebar__header") < html.index("bw-sidebar__brand-mark")
    assert html.index("bw-sidebar__brand-mark") < html.index("bw-sidebar__brand-wordmark")
    assert html.index("bw-sidebar__brand-wordmark") < html.index("bw-sidebar__toggle")


def test_app_shell_brand_wrappers_exist_even_when_blocks_unfilled(  # brickwork#93
) -> None:
    # The wrappers are always emitted (empty when a block is unfilled); the CSS
    # collapses an :empty wrapper to nothing, so a consumer filling neither
    # block still gets a clean header. Structural guarantee: both wrappers are
    # present in the default shell render.
    html = _render("brickwork/shell/app.html")
    assert 'class="bw-sidebar__brand-mark"' in html
    assert 'class="bw-sidebar__brand-wordmark"' in html


def test_layout_arg_selects_sidebar_vs_topbar(  # SHL-001
) -> None:
    sidebar = _render("brickwork/shell/app.html", layout="sidebar")
    topbar = _render("brickwork/shell/app.html", layout="topbar")
    assert 'data-layout="sidebar"' in sidebar
    assert 'data-layout="topbar"' in topbar


def test_layout_arg_selects_regions(  # brickwork#700
) -> None:
    html = _render("brickwork/shell/app.html", layout="regions")
    assert 'data-layout="regions"' in html
    assert 'class="bw-rail"' in html
    assert 'id="bw-rail"' in html
    assert 'class="bw-app__body"' in html


def test_regions_layout_exposes_rail_and_sidebar_sibling_blocks() -> None:
    # Sibling regions under a full-width topbar: rail and sidebar are not
    # nested inside one another (brickwork#700).
    from django.template import Context, Template

    child = Template(
        "{% extends 'brickwork/shell/app.html' %}"
        "{% block rail %}<a id='rail-probe' href='/r/'>Rail</a>{% endblock %}"
        "{% block sidebar %}<a id='side-probe' href='/s/'>Side</a>{% endblock %}"
        "{% block content %}<p id='ws-probe'>Workspace</p>{% endblock %}"
    )
    html = child.render(Context({"layout": "regions"}))
    assert html.index('id="bw-rail"') < html.index('id="bw-sidebar"')
    assert html.index('id="bw-sidebar"') < html.index('class="bw-topbar"')
    assert "id='rail-probe'" in html
    assert "id='side-probe'" in html
    assert html.index("bw-rail__nav") < html.index("id='rail-probe'")
    assert html.index("bw-sidebar__nav") < html.index("id='side-probe'")
    # empty-suppression contract: unfilled wrappers stay :empty-capable
    assert 'class="bw-rail__nav"' in html


def test_regions_empty_rail_and_sidebar_blocks_leave_empty_nav_slots() -> None:
    # brickwork#703: unfilled blocks leave :empty nav containers so CSS can
    # collapse the matching track. Default sidebar layout still emits the
    # rail markup (hidden by CSS) with an empty nav.
    html = _render("brickwork/shell/app.html", layout="regions")
    assert 'class="bw-rail__nav" aria-label="' in html or 'class="bw-rail__nav"' in html
    # CSS :empty does not ignore whitespace. The template must therefore emit
    # literal adjacent tags, not a newline or indentation inside either nav.
    assert re.search(r'<nav class="bw-rail__nav"[^>]*></nav>', html)
    assert re.search(r'<nav class="bw-sidebar__nav"[^>]*></nav>', html)


@pytest.mark.parametrize(
    ("region_block", "absent_aside"),
    [
        ("rail_region", "bw-rail"),
        ("sidebar_region", "bw-sidebar"),
    ],
)
def test_regions_outer_block_override_omits_its_aside(region_block: str, absent_aside: str) -> None:
    # Prove the template extension seam; the browser suite checks width reclaim.
    from django.template import Context, Template

    html = Template(f"{{% extends 'brickwork/shell/app.html' %}}{{% block {region_block} %}}{{% endblock %}}").render(
        Context({"layout": "regions"})
    )
    assert f'<aside class="{absent_aside}"' not in html


def test_layout_defaults_to_sidebar_when_unset() -> None:  # SHL-001
    html = _render("brickwork/shell/app.html")
    assert 'data-layout="sidebar"' in html
    # rail region exists but stays empty for the default layout
    assert 'class="bw-rail"' in html
    assert re.search(r'<nav class="bw-rail__nav"[^>]*></nav>', html)


def test_layout_context_renders_through_an_extending_page() -> None:  # SHL-001
    # The layout ARG is a plain context var, so it must flow through a
    # consuming page's {% extends %} chain to the shell's data-layout hook
    # (the CSS-only topbar restyle keys off that attribute, 0.6.0).
    from django.template import Context, Template

    child = Template("{% extends 'brickwork/shell/app.html' %}{% block content %}<p id='probe'>x</p>{% endblock %}")
    html = child.render(Context({"layout": "topbar"}))
    assert 'data-layout="topbar"' in html
    assert "<p id='probe'>x</p>" in html


def test_app_shell_mobile_nav_trigger_defaults_to_a_visible_menu_icon() -> None:
    # icvoss/django-brickwork#520: an empty mobile_nav_trigger left a 44x44
    # invisible hit target on every app phone topbar.
    html = _render("brickwork/shell/app.html")
    trigger_start = html.index('class="bw-drawer__trigger"')
    trigger_end = html.index("</summary>", trigger_start)
    trigger = html[trigger_start:trigger_end]
    assert 'class="bw-icon' in trigger
    assert "bw-drawer__trigger" in html


# --- the site-chrome parent and layouts (ADR-130) ---------------------------
#
# AC-BW-113 to AC-BW-115. shell/site.html carries the shared header and footer
# inline (blocks inside an include cannot be overridden), the two layouts own
# <main>, and pages extend a layout, never site.html.

from pathlib import Path  # noqa: E402

from django.template import engines  # noqa: E402
from django.template.loader_tags import BlockNode  # noqa: E402
from django.test import override_settings  # noqa: E402

_SITE = "brickwork/shell/site.html"
_LAYOUTS = {
    "brickwork/layout/docs.html": ("bw-docs", "docs"),
    "brickwork_marketing/layout/marketing.html": ("bw-marketing__content", "marketing"),
}
_L0_PASSTHROUGHS = {"body_js", "head_extra", "head_js", "page_title", "shell_variant", "skip_link_label"}
_PACKAGE_ROOT = Path(__file__).resolve().parent.parent / "src" / "brickwork"


def _from_string(source: str, **context: object) -> str:
    return engines["django"].from_string(source).render(context)


def _normalise(markup: str) -> str:
    markup = re.sub(r"\s+", " ", markup)
    markup = markup.replace('class="bw-site-header "', 'class="bw-site-header"')
    return re.sub(r">\s+<", "><", markup).strip()


def _element(html: str, tag: str, cls: str) -> str:
    match = re.search(rf'<{tag} class="{cls}[\s\S]*?</{tag}>', html)
    assert match, f"no <{tag} class={cls}> in render"
    return match.group(0)


def _block_names(template_name: str) -> set[str]:
    template = engines["django"].engine.get_template(template_name)
    return {node.name for node in template.nodelist.get_nodes_by_type(BlockNode)}


@pytest.mark.parametrize("modifiers", ["", "bw-site-header--sticky"])
def test_site_html_header_and_footer_match_the_shared_partials(modifiers: str) -> None:
    page = _from_string('{% extends "brickwork/shell/site.html" %}', site_header_modifiers=modifiers)
    header = render_to_string("brickwork/components/_site_header.html", {"site_header_modifiers": modifiers})
    footer = render_to_string("brickwork/components/_site_footer.html", {})
    assert _normalise(_element(page, "header", "bw-site-header")) == _normalise(
        _element(header, "header", "bw-site-header")
    )
    assert _normalise(_element(page, "footer", "bw-site-footer")) == _normalise(
        _element(footer, "footer", "bw-site-footer")
    )


@pytest.mark.parametrize("layout", list(_LAYOUTS))
def test_layout_renders_one_landmark_of_each_kind(layout: str) -> None:
    main_class, variant = _LAYOUTS[layout]
    html = _render(layout)
    assert html.count("<header") == 1, "one banner"
    assert len(re.findall(r"<main\b", html)) == 1, "one main"
    assert f'<main id="bw-main" class="{main_class}" tabindex="-1">' in html
    assert len(re.findall(r'<footer class="bw-site-footer"', html)) == 1, "one contentinfo"
    assert f"bw-shell--{variant}" in html
    assert '<div class="bw-site">' in html
    assert 'href="#bw-main"' in html


def test_marketing_layout_loads_the_overlay_script_and_takes_the_overlay_modifier() -> None:
    html = _from_string(
        '{% extends "brickwork_marketing/layout/marketing.html" %}'
        "{% block site_header_modifiers %}bw-site-header--overlay{% endblock %}"
        "{% block content %}<p>Body</p>{% endblock %}"
    )
    assert 'class="bw-site-header bw-site-header--overlay"' in html
    assert "brickwork/js/marketing-overlay.js" in html
    assert html.count("<p>Body</p>") == 1


def test_site_header_modifiers_context_and_block_super_both_work() -> None:
    html = _from_string(
        '{% extends "brickwork_marketing/layout/marketing.html" %}'
        "{% block site_header_modifiers %}{{ block.super }} extra{% endblock %}",
        site_header_modifiers="from-context",
    )
    assert 'class="bw-site-header from-context extra"' in html


def test_docs_layout_keeps_article_before_rail_with_one_child_of_main() -> None:
    html = _render("brickwork/layout/docs.html")
    main = re.search(r'<main id="bw-main" class="bw-docs" tabindex="-1">([\s\S]*)</main>', html)
    assert main
    inner = main.group(1).strip()
    assert inner.startswith('<div class="bw-docs-layout">') and inner.endswith("</div>")
    assert inner.index("bw-docs-layout__main") < inner.index("bw-docs-layout__nav")
    assert 'aria-label="Documentation"' in inner


def test_docs_layout_does_not_render_the_docs_shell_site_seams() -> None:
    html = _from_string(
        '{% extends "brickwork/layout/docs.html" %}'
        "{% block docs_site_header %}SHELL-ONLY-HEADER{% endblock %}"
        "{% block docs_site_footer_region %}SHELL-ONLY-FOOTER{% endblock %}"
        "{% block content %}<p>Article</p>{% endblock %}"
    )
    assert "SHELL-ONLY" not in html
    assert "<p>Article</p>" in html


@pytest.mark.parametrize("layout", list(_LAYOUTS))
def test_site_and_layout_block_names_are_disjoint(layout: str) -> None:
    shared = _block_names(_SITE) & (_block_names(layout) - {"layout"} - _L0_PASSTHROUGHS)
    assert shared == set(), f"{layout} redefines site.html block(s) {shared}"


def test_only_layouts_extend_site_html() -> None:
    extenders = set()
    for path in _PACKAGE_ROOT.rglob("templates/**/*.html"):
        if re.match(r'\s*{%\s*extends\s+"brickwork/shell/site\.html"\s*%}', path.read_text(encoding="utf-8")):
            extenders.add(path.relative_to(_PACKAGE_ROOT).as_posix())
    assert extenders == {
        "templates/brickwork/layout/docs.html",
        "templates/brickwork/layout/page.html",
        "marketing/templates/brickwork_marketing/layout/marketing.html",
    }


def test_a_page_extending_site_html_directly_renders_no_main() -> None:
    # Negative control (AC-BW-114): this is why pages extend a layout.
    html = _from_string('{% extends "brickwork/shell/site.html" %}{% block content %}<p>Lost</p>{% endblock %}')
    assert "<main" not in html
    assert "bw-shell--base" in html
    assert "<p>Lost</p>" not in html


def test_existing_shells_are_unchanged_by_the_layouts() -> None:
    # Additive (ADR-130): the shells still render their own chrome classes.
    assert '<div class="bw-docs-shell">' in _render("brickwork/shell/docs.html")
    assert '<div class="bw-marketing">' in _render("brickwork_marketing/shell/marketing.html")


def _project_templates(tmp_path: Path) -> list[dict]:
    return [
        {
            "BACKEND": "django.template.backends.django.DjangoTemplates",
            "APP_DIRS": True,
            "DIRS": [str(tmp_path)],
            "OPTIONS": {"context_processors": ["django.template.context_processors.request"]},
        }
    ]


@pytest.mark.parametrize("layout", list(_LAYOUTS))
def test_a_project_site_override_supplies_the_chrome_once(tmp_path: Path, layout: str) -> None:
    # The fixed-path override (BR-BW-TPL-002): the project's file has the same
    # name as the package's, extends it, and fills the chrome once.
    override = tmp_path / "brickwork" / "shell" / "site.html"
    override.parent.mkdir(parents=True)
    override.write_text(
        '{% extends "brickwork/shell/site.html" %}'
        "{% block brand_wordmark %}ACME-BRAND{% endblock %}"
        '{% block site_nav %}<a href="/pricing/">Pricing</a>{% endblock %}'
        "{% block footer_legal %}ACME-LEGAL{% endblock %}",
        encoding="utf-8",
    )
    page = '{% extends "' + layout + '" %}{% block content %}<p>PAGE-BODY</p>{% endblock %}'
    with override_settings(TEMPLATES=_project_templates(tmp_path)):
        html = engines["django"].from_string(page).render({})
    assert html.count("ACME-BRAND") == 1
    assert html.count("ACME-LEGAL") == 1
    assert html.count("PAGE-BODY") == 1
    assert len(re.findall(r"<main\b", html)) == 1

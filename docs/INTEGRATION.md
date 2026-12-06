# Integrating brickwork into a consuming project

A seam-by-seam cookbook for wiring a real Django app onto brickwork, in the
order you hit each seam. [BRANDING.md](BRANDING.md) covers *theming* (overriding
tokens); [DESIGN.md](DESIGN.md) is the authoritative token reference; this guide
covers *plumbing*: the settings, the nav config, the context processor, a
worked HTMX form (the 422 loop and the success redirect), the "brickwork owns
the chrome, you own the body" boundary for JS-bearing pages, and the auth-aware
marketing header. It is the greenfield companion to
[ADOPTION.md](ADOPTION.md) (strangling an existing kit onto brickwork).

Every code snippet here is a real seam a consuming app must wire; each maps to a
finding from a pilot integration, so this is the walkthrough that would have
saved those pilots their discovery time.

**Starting a project from nothing?** `python -m brickwork startsite` (see
[QUICKSTART.md](QUICKSTART.md#path-a-from-an-empty-directory)) wires every seam
below into a small running project automatically, from an empty directory:
settings, the nav config, the brand file, and the pages of one of two starters
(`public-site`, or the database-backed `data-app`). It is not a substitute for
this guide, it is a substitute for typing what this guide describes by hand.
Come here once you are past what it emits: adding another page, wiring the HTMX
422 loop, or understanding WHY a seam is shaped the way it is. Its output
carries no semver guarantee (ADR-095); this guide, and the shells and
components it wires, do.

**Wiring an existing project?** QUICKSTART's
[Path B](QUICKSTART.md#path-b-an-existing-project-one-complete-page) is every
seam below, once, as one complete page: the settings lines, the URL, the view
and its context, the template and the static brand stylesheet, in one place and
tested as written. This guide is the reasoning behind each of those lines.

## 1. Settings and static

### INSTALLED_APPS and templates

brickwork is a plain Django app on `APP_DIRS` template resolution. Add it, and
the context processor that wires the shell (see section 3):

```python
INSTALLED_APPS = [
    # ...
    "brickwork",
]

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                # ... Django's defaults ...
                "brickwork.context_processors.theme",
            ],
        },
    },
]
```

### Static files and where your override stylesheet loads

brickwork ships its compiled `brickwork.css` (tokens plus component classes) as
a static asset. Run `collectstatic` as usual; the shell references the stylesheet
for you. Your brand override stylesheet must load **after** `brickwork.css` so
your `--bw-*` overrides win the cascade (BRANDING.md). The shell exposes a
`head_extra` block for exactly this:

```django
{% extends "brickwork/shell/app.html" %}

{% block head_extra %}
  {{ block.super }}
  <link rel="stylesheet" href="{% static 'yourapp/brand.css' %}">
{% endblock %}
```

That single `<link>`, holding your ~7-14 token brand delta, is the whole visual
rebrand. Do not fork brickwork's stylesheet or reach into its component classes;
override tokens only.

### What `brickwork.css` provides, and what it does not (brickwork#64)

`brickwork.css` styles the **substrate**: the `bw-*` component and shell classes
(`.bw-card`, `.bw-data-table`, `.bw-page-header`, the shell layout) and the token
definitions they consume. It does **not** ship a general Tailwind utility layer:
it contains no `.grid`, `.gap-4`, `.px-3`, `.sm:grid-cols-2` and the like.

This matters for your **page content** (everything inside `{% block content %}`).
brickwork gives you the chrome and the components; the layout and spacing of your
own content is yours to author, and if you write it in Tailwind utilities you must
generate those utilities yourself. Two supported paths:

1. **Import brickwork's projection into your own Tailwind build** (recommended):
   import `dist/tailwind-theme.css` after your `tailwindcss` import, and your
   utilities (`bg-accent`, `p-4`, `rounded-md`, `text-heading-lg`) inherit
   brickwork's defaults and any active brand automatically (DESIGN.md section 12).
   Your Tailwind build then emits the utility classes your content uses.
2. **Link your own CSS bundle** on every brickwork-shell page (via `head_extra`),
   carrying whatever utility or component classes your content needs.

Either way, `brickwork.css` alone will not style content authored in plain
Tailwind utilities. (Through 0.9.0 an app-facing utility layer happened to ship
inside `brickwork.css`; 0.10.0 moved utility generation out to the projection, so
a consumer implicitly relying on it must adopt path 1 or 2. See the 0.10.0
migration note in the CHANGELOG.)

### 1.3 Vite + Tailwind 4 consumer recipe (Brickwork Theme Phase F)

This is the supported path for **theme + page layout** without reading three
ADRs. Copy-paste tree: [examples/vite-tailwind/](examples/vite-tailwind/).
Depth ladder and honesty rules: [THEME.md](THEME.md). Token projection
mechanics: [DESIGN.md](DESIGN.md) section 12.

**Cascade (load order is load-bearing):**

1. Shell serves `{% static "brickwork/dist/brickwork.css" %}` (base tokens +
   every `.bw-*` class). Do not route this file through Vite.
2. Your Vite build emits a second stylesheet with Tailwind utilities and,
   optionally, your brand pack. Link it in `head_extra` **after** brickwork.
3. Brand `--bw-*` overrides win the cascade for both kit chrome and projected
   utilities (`bg-accent`, `rounded-md`, `p-4`, …).

**Entry CSS:**

```css
@import "tailwindcss";

/* brickwork themes via data-theme, not prefers-color-scheme */
@custom-variant dark (&:where([data-theme="dark"], [data-theme="dark"] *));

@source "../../templates";
@source "../js";

@import "../src/brickwork-theme.css"; /* vendored projection; see sync below */

/* Optional Brickwork Theme profile (L1 to L4) */
@import "../brands/your-brand/tokens.css";
```

**Vendor the projection (do not hand-copy from site-packages):**

```bash
python manage.py sync_brickwork_projection frontend/src/brickwork-theme.css
```

That command stamps the installed `tailwind-theme.css` into your frontend tree
so Node can `@import` it. Re-run after every `django-brickwork` bump. The
Python API is `brickwork.services.css_delivery.sync_tailwind_theme` (same
bytes). This is the supported answer to the AgentPM-style vendor-copy tax;
dual npm publish is not required and is out of scope (ADR-110).

**Vite sketch** (`@tailwindcss/vite` + stable output name your templates
reference via `{% static %}`):

```js
import { defineConfig } from "vite";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig({
  plugins: [tailwindcss()],
  build: {
    outDir: "static/dist",
    emptyOutDir: true,
    rollupOptions: {
      input: "frontend/css/main.css",
      output: { assetFileNames: "app.css" },
    },
  },
});
```

**Alpine / htmx** stay host-owned: register brickwork against your Alpine
instance, then `Alpine.start()` (section 5). Do not import `tokens.css` into
Vite when the shell already links `brickwork.css`; the projection's
`var(--bw-*)` references resolve from that cascade at runtime.

**Non-goals of this recipe:** shipping Tailwind utilities inside
`brickwork.css`; forking `.bw-*`; multi-framework adapters.

### Static include-linters: allowlist the `brickwork/` namespace (brickwork#34)

brickwork ships its shell, component, and form templates **inside the installed
package**, resolved at runtime via `APP_DIRS`. If your project runs a static
template-include linter (a guard that checks every `{% include %}` / `{% extends %}`
target resolves under a known template root), it will fail on every brickwork
reference, because the package templates are not in your project tree.

Allowlist the `brickwork/` namespace in that linter. If the guard runs in more
than one place (a local Makefile target and a separate CI invocation are the
classic pair), update **every** invocation; a guard that passes locally and
fails only in CI is almost always a second copy you missed. This is a heads-up,
not a brickwork bug: the templates genuinely live in the package, by design.

## 2. The nav config

Navigation is a declarative `NavItem` tree, validated once at import, resolved
against the active route per request. The shell renders it via `{% bw_nav %}`.

```python
# yourapp/nav.py
from brickwork.models import NavItem
from brickwork.services.navigation import validate_nav_config

NAV = [
    NavItem(label="Dashboard", url_name="dashboard"),
    NavItem(
        label="Projects",
        url_name="project-list",
        # a section that stays "active" across several detail views:
        active_url_names=("project-list", "project-detail", "project-edit"),
        children=[
            NavItem(label="All projects", url_name="project-list"),
            NavItem(label="Archived", url_name="project-list-archived"),
        ],
    ),
]

# Fail fast at import, not at first render:
validate_nav_config(NAV)
```

Wire visibility and active state in a context processor (or a view). Pass a
`NavContext` into `visible_items`, not a bare `HttpRequest`; the resolver reads
permission and feature callables from that object. Pass `request.resolver_match`
into `resolve_active_item`, not the request itself:

```python
# yourapp/context_processors.py
from brickwork.models import NavContext
from brickwork.services.navigation import resolve_active_item, visible_items

from yourapp.nav import NAV


def nav(request):
    perm = getattr(getattr(request, "user", None), "has_perm", lambda _p: True)
    context = NavContext(request=request, permission_checker=perm)
    items = visible_items(NAV, context)
    active = resolve_active_item(items, request.resolver_match)
    return {
        "bw_nav_items": items,
        "bw_active_nav_item": active,
    }
```

Gating is per item via `visibility_policy` and the callables on `NavContext`;
`active_url_names` is how a section stays highlighted across the several views
that belong to it (multi-view active).

### Route parameters: `kwarg_name` and the resolver-match hook (brickwork#19)

Nav items that reverse a parameterised route (a project-scoped sidebar) pull the
parameter from the **active route's** kwargs. Two ergonomics tiers:

- **The common case, one renamed kwarg.** When a route names the shared
  parameter differently from your nav's default (your nested routes use
  `project_slug` but the detail route captures it as `slug`), set
  `kwarg_name` on the item rather than writing a callable:

  ```python
  NavItem(label="Documents", url_name="project-documents", kwarg_name="project_slug")
  ```

  `kwarg_name` also accepts a `(reverse_name, capture_name)` tuple for the
  "this one route calls it something else" mapping, so a single item set resolves
  on both a nested route and a differently-named detail route.

- **The complex case.** For anything `kwarg_name` cannot express, set
  `url_kwargs_from_request(resolver_match) -> dict`. Its signature is
  **resolver-match-only**: it receives `request.resolver_match`, reads
  `.kwargs` / `.url_name`, and returns the kwargs to reverse with. When both are
  set, `url_kwargs_from_request` wins.

  ```python
  def project_kwargs(resolver_match):
      slug = resolver_match.kwargs.get("project_slug") or resolver_match.kwargs.get("slug")
      return {"project_slug": slug} if slug else {}

  NavItem(label="Documents", url_name="project-documents",
          url_kwargs_from_request=project_kwargs)
  ```

### href trust boundary (icvoss/django-brickwork#274)

brickwork styles markup and does not sanitise caller-supplied content, but an
`href` on an anchor the package constructs is still caller-owned input emitted
into attribute position. Components and nav renderers do **not** validate URL
schemes: pass only URLs you have already validated, especially when the value
comes from user input. Each href-bearing component docstring states this
boundary; `NavItem.external_url` and `NavItem.href` document it on the nav
configuration side.

### Three renderers over one tree (brickwork#82, brickwork#102)

One `NavItem` tree feeds every renderer; the tags differ only in the render
target, so URL resolution, visibility gating, the fallback handling, and
active state can never drift between them. All three take the same arguments
(`items`, `active`, `resolver_match`) and all emit a `<ul>` only: place each
inside a labelled `<nav>` landmark (the shells already provide one per slot).

- **`{% bw_nav %}`**: the recursive sidebar/tree render. One render is shared
  by the desktop sidebar and the mobile drawer, and the shell's
  `data-layout="topbar"` and collapsed-sidebar states restyle this same DOM.
- **`{% bw_nav_header %}`**: the horizontal marketing-header row. Plain-anchor
  visual weight matching the marketing shell's own header links, plus the
  active state (an accent underline and full ink; `aria-current="page"` on the
  exact item) that plain anchors lose. This is the supported path for a
  menu-driven header nav, including CMS menus on the `href` seam:

  ```django
  {% block marketing_nav %}
    {% bw_nav_header items=bw_nav_items active=bw_active_nav_item %}
  {% endblock %}
  ```

  Flat by design: a section header's children join the row (its label is not
  rendered) and a link item's own children are not rendered; the item carries
  the active-ancestor treatment when a descendant is the current route.
- **`{% bw_nav_rail %}`**: the compact icon+label rail, tier one of the
  capability-rail + contextual-sidebar (two-tier) layout. Navigable entries
  are real links; `menu_trigger=True` items render as
  `<button aria-expanded="false" aria-controls="bw-flyout-<key>">` (brickwork#702;
  a disclosure control, not a menu, so no `aria-haspopup`, icvoss/brickwork#289).
  Pair with the optional `{% bw_flyout %}` companion (brickwork#758)
  for the panel, or keep host Alpine wiring; `bwNavFlyout` syncs `aria-expanded`
  against `data-bw-nav-menu-trigger`. Each flyout panel is a `<nav>` landmark
  named by the trigger's label (`items=` form) or by the `label` of a
  `{key: {"label": ..., "links": [...]}}` panel mapping (`panels=` form); a
  panel key must be non-empty and contain no whitespace (it becomes the DOM id). Keyboard: Enter or Space opens (focus stays on the trigger),
  Tab moves into the panel links, Shift+Tab on the first link returns to the
  trigger, Tab on the last link closes and moves on, Escape closes and returns
  focus to the trigger. Children are never rendered by the rail: they
  belong to the contextual second tier / mobile tree / flyout panels.
  `variant` defaults to `"labelled"` (caption labels always visible); pass
  `variant="icons"` for an icon-only resting rail that expands on
  hover/focus-within (brickwork#701). The former `density="labelled|icons"`
  spelling still works for the deprecation window (it raises a
  `DeprecationWarning`) and is removed in the next major: `density` names the
  global comfortable, compact and spacious axis (ADR-125, #745).

  **Nested two-tier** (default `layout="sidebar"`): pair the tiers inside
  `{% block sidebar %}` and widen the sidebar to seat both:

  ```django
  {% block sidebar %}
    <div class="bw-nav-two-tier">
      {% bw_nav_rail items=bw_nav_items active=bw_active_nav_item %}
      {% bw_nav items=contextual_items active=bw_active_nav_item %}
    </div>
  {% endblock %}
  ```

  ```css
  /* brand.css: seat both tiers */
  :root { --bw-density-sidebar-width: 22rem; }
  ```

  **Sibling regions** (`layout="regions"`, brickwork#700): full-width topbar
  above a capability rail, contextual sidebar, and workspace as siblings.
  Put the rail and contextual nav in their own blocks (do not use
  `.bw-nav-two-tier` here). An unfilled `{% block rail %}` or
  `{% block sidebar %}` collapses that column and reclaims the width, as does
  overriding `rail_region` or `sidebar_region` to omit the corresponding
  markup (brickwork#703). With `variant="icons"`, the rail expands its grid
  column on hover or keyboard focus so its labels remain visible:

  ```django
  {# context: layout="regions" #}
  {% block rail %}
    {% bw_nav_rail items=bw_nav_items active=bw_active_nav_item variant="icons" %}
  {% endblock %}
  {% block sidebar %}
    {% bw_nav items=contextual_items active=bw_active_nav_item %}
  {% endblock %}
  {% block mobile_nav %}
    {% bw_nav items=bw_nav_items active=bw_active_nav_item %}
  {% endblock %}
  ```

  Mobile keeps **one** drawer tree below `--bw-breakpoint-md`: both desktop
  columns hide; fill `{% block mobile_nav %}` with the full reachable tree
  (including children of any `menu_trigger` items). That drawer tree is the
  no-JS floor for flyout destinations; `{% bw_flyout %}` is progressive
  enhancement beside the rail, never a requirement.

### Forge chrome seams (brickwork#758)

Three forge-chrome gaps that first showed up on ui.vendably.com
(`layout="regions"`). Package versus host split:

| Seam | Package owns | Host owns | Tracker |
|---|---|---|---|
| Command palette / cmdk | Not in this slice; composition lands under #156 (`bw_command` over `bw_search`) | Shortcut contract, suggestion data, Able/AI sections until #156 ships | [#156](https://github.com/icvoss/django-brickwork/issues/156) |
| Rail flyout | Kit CSS (`.bw-flyout*`), `{% bw_flyout %}`, `bwNavFlyout` Alpine PE | Panel link data (or pass `items=` with `menu_trigger` children); may keep host JS when the flyout must share state with host chrome | #758 |
| Notifications | Kit CSS (`.bw-notifications*`), `{% bw_notifications %}` trigger/panel shell with empty default body | Rich notification list / feed models; fill `{% block body %}` via extends when needed | #758 (shell now; rich list later) |

```django
{% block rail %}
  {% bw_nav_rail items=rail_items active=nav_active variant="icons" %}
{% endblock %}
{# Place the flyout once per page, typically near the topbar / shell root #}
{% bw_flyout panels=flyout_panels %}
{# or: {% bw_flyout items=rail_items %} #}

{% block topbar_notifications %}
  {% bw_notifications count=notification_count %}
{% endblock %}
```

`panels` is a mapping of trigger key (matching `data-bw-nav-menu-trigger`) to
a sequence of `{href, label, badge?}` dicts. Kit CSS for these classes lands
with the next `@bwui/css` pin after the craft Unreleased cut; until then the
source mirrors carry the rules and class-contract tests allowlist the pending
pin.

## 3. The context processor (the sharp edge, brickwork#22)

The shell reads its `<html>` axis attributes from the context variables
`bw_theme` / `bw_density` / `bw_dir` / `bw_lang` / `bw_brand` / `bw_page_title`.
The theme service, `resolve_theme_attributes`, returns a dict keyed
`{theme, density, dir, brand, logo}` which **does not** match those `bw_*` names
and carries no language. Dropping the service output straight into context gives
you a silently unstyled shell.

This edge is no longer silent (brickwork#101): a Django system check,
`brickwork.W001`, warns at startup when `brickwork` is installed but no
DjangoTemplates backend lists `brickwork.context_processors.theme`. If your
project deliberately uses only the component or marketing layers and never
renders a shell, silence it with `SILENCED_SYSTEM_CHECKS = ["brickwork.W001"]`.

A second system check, `brickwork.E001` (ADR-101 decision 3), is an Error: it
fails `manage.py check`, `runserver` and `migrate` when no logging handler can
receive records from the `brickwork` logger (a handler on `brickwork` or on the
root logger, with `propagate` left on). Add one to `LOGGING`, for example a
root `StreamHandler`, or silence it with
`SILENCED_SYSTEM_CHECKS = ["brickwork.E001"]` if you accept that those records
are discarded.

Do not hand-map it. Add the shipped processor and the mapping is done for you:

```python
"context_processors": [
    # ...
    "brickwork.context_processors.theme",
],
```

It sets `bw_theme` / `bw_density` / `bw_dir` (from `resolve_theme_attributes`,
honouring `BRICKWORK_THEME_RESOLVER` if set), `bw_lang` (from Django's active
language, so `<html lang>` follows `LocaleMiddleware` / `i18n_patterns` with no
extra wiring), plus `bw_logo` / `bw_brand` when the resolver supplies them. It
does **not** set `bw_page_title`; that stays view-owned (set it per view).

To drive theme / density / direction / brand per user or per tenant, point
`BRICKWORK_THEME_RESOLVER` at a dotted path to a
`Callable[[HttpRequest], ThemeAttributes]`; the processor imports and applies it.
Per-request density and RTL, and per-tenant runtime brand-token injection, are
worked recipes in [BRANDING.md](BRANDING.md#dynamic-theming) (brickwork#36).

## 4. A worked HTMX form, end to end: the 422 loop and the success path (brickwork#24, brickwork#84)

brickwork ships the field renderer (`forms/_field.html`), the per-field error
container (`id="{{ field.auto_id }}_errors"`, `role="alert"`), and the
`is_htmx_validation_request(request)` helper. It does **not** ship the swap
wiring: the form-level `hx-post` / `hx-target` / `hx-swap`, the stable
swappable-region id, and the partial re-rendered on 422 are yours to own. Here is
the whole loop so you do not reverse-engineer it. The no-JS full-page POST is the
floor and must keep working (BR-BW-HTMX-001).

**Wrap the form region in a Django 6.0 template partial** (`{% partialdef %}`,
[Django's own built-in](https://docs.djangoproject.com/en/6.0/ref/templates/builtins/#partials)),
so the full-page render and the 422 re-render come from the same block of
markup in the same file. brickwork mandates Django 6.0 (BR-BW-TPL-004 refuses
pre-6.0 compatibility), so there is no reason to hand-split the form into a
separate `yourapp/partials/_project_form_region.html` template that the page
and the view both have to reference and keep in sync: `{% partialdef %}`
removes that seam entirely. The `{% partialdef %}...{% endpartialdef %}` pair
below belongs in **your** page template, `yourapp/project_form.html`; it is
your form, not a brickwork template, so it is not something brickwork ships or
owns:

```django
{# yourapp/project_form.html #}
{% extends "brickwork/shell/app.html" %}
{% block content %}
  <h1 class="bw-page-header__title">Edit project</h1>
  {% partialdef form_region inline %}
  <form id="project-form" method="post"
        hx-post="{{ request.path }}"
        hx-target="this"
        hx-swap="outerHTML">
    {% csrf_token %}
    {% for field in form %}
      {% include "brickwork/forms/_field.html" with field=field %}
    {% endfor %}
    {% bw_button label="Save" type="submit" variant="primary" %}
  </form>
  {% endpartialdef %}
{% endblock %}
```

`inline` makes the partial render in place, so the full page still renders
normally on a plain GET; the same block is separately addressable by the view
as `"yourapp/project_form.html#form_region"`. Partials take no arguments (
`{% partial form_region with form=form %}` is a syntax error): the fragment
inherits whatever context the view passes in, exactly like the full-page
render does.

**The view branches twice**: in `form_invalid` on `is_htmx_validation_request`
(the 422 loop: 422 + the `#form_region` fragment for an htmx submission, so the
targeted `outerHTML` swap re-renders just the form region with its errors; a
normal 200 full page otherwise, the no-JS floor), and in `form_valid` on
`is_htmx_request` (the success path). A valid non-htmx submission redirects
(302) as always; a valid htmx submission must NOT return that bare 302, it
returns `HX-Redirect` instead (the trap this avoids is worked through below):

```python
from django.http import HttpResponse

from brickwork.services.forms import is_htmx_request, is_htmx_validation_request

class ProjectUpdateView(UpdateView):
    template_name = "yourapp/project_form.html"

    def form_valid(self, form):
        response = super().form_valid(form)  # saves; a 302 to the success URL
        if is_htmx_request(self.request):
            # htmx success: a client-side full navigation, never a swapped 302.
            htmx_response = HttpResponse(status=204)
            htmx_response["HX-Redirect"] = response["Location"]
            return htmx_response
        return response  # non-htmx: plain POST-redirect-GET (the no-JS floor)

    def form_invalid(self, form):
        if is_htmx_validation_request(self.request):
            return render(
                self.request,
                "yourapp/project_form.html#form_region",
                {"form": form},
                status=422,
            )
        return super().form_invalid(form)  # 200, full page
```

That is the complete contract, all four legs: htmx invalid returns 422 and
swaps the region; non-htmx invalid returns a working 200 full page; non-htmx
valid returns a plain 302; htmx valid returns `HX-Redirect` so htmx performs a
full client navigation to the success URL. `is_htmx_validation_request`
currently delegates to `is_htmx_request` (the `HX-Request` header, or a
duck-typed `request.htmx` when you run django-htmx); what stays yours is
everything above: the partial, the `hx-*` attributes, the region id, and both
branches. Because the fragment and the page are one file, there is no second
template to keep in sync and nothing for the two renders to drift apart on.

### htmx 2 must opt 422 into responseHandling (icvoss/django-brickwork#567)

htmx 2.0.x still treats `[45]..` as `swap: false, error: true` by default.
A view that returns 422 with the form region is not enough: without an
explicit 422 entry, the browser discards the body and the loop never
visibly re-renders. Opt in once at boot, for example:

```js
htmx.config.responseHandling = [
  { code: "204", swap: false },
  { code: "422", swap: true },
  { code: "[23]..", swap: true },
  { code: "[45]..", swap: false, error: true },
];
```

An `htmx-config` meta tag or an `htmx:beforeSwap` handler that forces swap
on 422 is equivalent. Flagship wiring lives in brickworkui.com's
`frontend/js/main.js`. See section 6 for the htmx version floor.

brickwork uses the same built-in for its own shipped fragments: see
`tab_panel` in `_tabs.html`, a semver-public partial exercised cross-file by
its test, for the pattern applied to a component rather than a consumer form.

### The success path: never let htmx swap a redirect's full page (brickwork#84)

The natural Django idiom for a valid POST is `return redirect(...)`
(POST-redirect-GET), and under a partial-targeted htmx form it is exactly
wrong. With `hx-target="this"` / `hx-swap="outerHTML"` on the form, the
browser's fetch follows the 302 transparently, htmx receives the redirected
**full page**, and swaps the whole document (shell, nav, sidebar, topbar) into
the form element's slot. The symptom is unmistakable: after "Save", the entire
app shell renders nested inside the content region, two sidebars, two "Log
out"s. This is the full-page-into-partial trap, and it is easy to hit
precisely because the 422 half above works: wiring the documented invalid loop
and finishing it with a plain `redirect()` feels complete, and is not.

The rules:

- **Success navigates elsewhere** (the normal POST-redirect-GET shape): under
  htmx, return a response carrying the **`HX-Redirect`** header, as in
  `form_valid` above. htmx sees the header and performs a full client-side
  navigation to that URL instead of swapping. If you run django-htmx,
  `django_htmx.http.HttpResponseClientRedirect(url)` is the same thing
  ready-made. Non-htmx submissions keep the plain `redirect()`; the no-JS
  floor (BR-BW-HTMX-001) never changes.
- **Success stays in place** (an inline edit, save-and-continue): return the
  form region partial at 200 with the saved state, so the same targeted swap
  that renders errors renders the success. Add an `HX-Trigger` response header
  for any toast (the server-authoritative toast contract, BR-BW-HTMX-007), and
  `HX-Push-Url` when the URL should change without a navigation.
- **Never** return a bare `redirect()` to a full page on the htmx branch of a
  partial-targeted form. If you see the shell nested inside itself after a
  save, this is why.

## 5. A JS-bearing page: the chrome/body boundary and asset coexistence (brickwork#33)

For any page that mounts a chart, a rich editor, or other app-owned JavaScript,
Brickwork owns the surrounding interface contract: layout, tokens, states,
controls and accessibility. Your project supplies the charting engine (or other
specialist renderer); Brickwork supplies the chrome, tokens and adapter recipe.
Mount the engine inside the content block against a plain element you control
(prefer `{% bw_chart_mount %}` inside `_chart_card.html`):

```django
{% extends "brickwork/shell/app.html" %}
{% block content %}
  <div class="bw-card">
    <div id="revenue-chart" data-series="{{ series_json }}"></div>
  </div>
{% endblock %}
{% block body_js %}
  {{ block.super }}
  <script type="module" src="{% static 'yourapp/charts.js' %}"></script>
{% endblock %}
```

**Asset-pipeline coexistence.** brickwork ships its own assets through plain
`{% static %}`. Your app can run a separate bundler (django-vite with hashed
bundles, an esbuild step, whatever) alongside it with no conflict: brickwork
never touches your pipeline and does not expect to be inside it. Load your
bundle from the shell's `body_js` block (or `head_extra` for stylesheets) and the two
coexist. This works but is not obvious, so: expect it to work, and do not try to
route brickwork's static through your bundler.

### 5a. Chart adapter recipe (CHT-006, icvoss/django-brickwork#301)

Brickwork does not bundle Chart.js, ApexCharts or any other engine (CHT-011;
ADR-082 Decision 9 forbids an engine-named Python extra). It does ship a
tested adapter module that reads the chart token vocabulary and returns an
engine-shaped options fragment with the tooltip series swatch suppressed.

**Why suppression is mandatory.** Engines paint a series-colour swatch inside
the tooltip by default. Several series fail WCAG 1.4.11 against
`--bw-color-chart-tooltip-bg`. A conforming adapter turns the swatch off
(`displayColors: false` / `tooltip.marker.show: false`) rather than retinting
the palette. See `docs/DESIGN.md` section 4.8.

**Adopt the recipe:**

1. Load the module from the package static tree (ESM, no build step required):

```django
{% load static %}
<script type="module">
  import {
    brickworkChartTheme,
    brickworkChartTokens,
  } from "{% static 'brickwork/js/chart-theme.js' %}";
  // Your engine import stays yours (CDN, npm bundle, …).
</script>
```

2. Call once per page (or after a theme switch) against `document.documentElement`
   or the chart card root, then merge into the engine:

```js
// Chart.js
const theme = brickworkChartTheme("chartjs");
new Chart(canvas, {
  type: "line",
  data: {
    labels,
    datasets: series.map((s, i) => ({
      ...s,
      borderColor: theme.color[i],
      backgroundColor: theme.color[i],
    })),
  },
  options: {
    ...theme,
    // your scales/plugins overrides; do not set displayColors back to true
  },
});

// ApexCharts
const theme = brickworkChartTheme("apexcharts");
new ApexCharts(el, {
  ...theme,
  series,
  chart: { type: "line", ...(theme.chart || {}) },
}).render();
// Style .apexcharts-tooltip from --bw-color-chart-tooltip-* (Apex has no
// first-class tooltip bg/text/border options comparable to Chart.js).
```

3. Prefer `brickworkChartTokens(el)` when you only need the resolved colours
   (maps, network graphs, custom renderers). Re-read after a theme switch;
   `getComputedStyle` follows live token values.

**Supported engines in the shipped module:** `chartjs` and `apexcharts`.
Other engines follow the same recipe (read tokens, map chrome, suppress the
swatch). An engine that cannot suppress its tooltip swatch is not a supported
adapter target until that pairing is solved.

If you run Alpine yourself (host-owned `Alpine.start()`), brickwork's interaction
components register against your Alpine instance; do not start Alpine twice.

The same boundary covers a second **component framework** (django-components
and the like) rendering inside `{% block content %}`: that is a supported
arrangement, stated as an explicit contract with a do/do-not list in
[ADOPTION.md](ADOPTION.md) (brickwork#75).

### Forgetting `registerBrickworkComponents(Alpine)` is no longer silent (brickwork#87)

The classic trap: your bundle calls `Alpine.start()` but never
`registerBrickworkComponents(Alpine)` first, and every interactive brickwork
component (sidebar collapse, dropdowns, modals, tabs) renders as dead markup
with no error at all. Three aids now exist:

- `registerBrickworkComponents(Alpine)` stamps `data-bw-js-registered` on
  `<html>` when it runs.
- With `DEBUG = True`, the shell appends a small inline detector script (gated
  on the `bw_debug` context variable the theme context processor sets from
  `settings.DEBUG`): if interactive `x-data="bw..."` markup is present, Alpine
  is running, and the stamp is absent, it emits a console warning naming the
  fix. Production pages (`DEBUG = False`) ship no script at all. If your dev
  CSP forbids un-nonced inline scripts, override the
  `{% block bw_js_registration_check %}` block to add your nonce, or empty the
  block to opt out.
- `assertBrickworkRegistered()` (exported beside `registerBrickworkComponents`)
  throws unless registration has run, for consumers who want a hard check in
  their own bundle or smoke tests.

The correct wiring remains unchanged: `Alpine.plugin(focus)`, then
`registerBrickworkComponents(Alpine)`, then `Alpine.start()`.

### Command palette over search (icvoss/django-brickwork#156)

`{% bw_command %}` is progressive enhancement over `{% bw_search %}`, not a
replacement. Keep the plain search GET form in the topbar; place the palette
once per page (typically near the end of the shell). Without JavaScript the
palette stays `display: none` (kit CSS needs `[data-bw-open]`), so search never
depends on the overlay.

```django
{% load brickwork_components %}

{# No-JS floor: always keep this #}
{% bw_search action="/search/" value=request.GET.q %}

{# Optional visible open affordance (inert without Alpine) #}
<button type="button" class="bw-btn bw-btn--ghost bw-btn--size-sm" data-bw-cmdk-open>
  <span class="bw-cmdk__hint" aria-hidden="true">
    <kbd class="bw-kbd">Ctrl</kbd><kbd class="bw-kbd">K</kbd>
  </span>
  <span class="bw-visually-hidden">Open command palette</span>
</button>

{% bw_command action="/search/" items=command_items %}
```

**Items contract.** Pass a list or tuple of mappings:

| Key | Required | Meaning |
|---|---|---|
| `label` | yes | Primary text; also the default filter haystack |
| `href` | yes | Navigation target (`url` is accepted as an alias) |
| `group` | no | Consecutive items with the same group share one group label |
| `hint` | no | Secondary trailing text |
| `keywords` | no | Extra filter text, not shown |

Flatten a prepared `NavItem` tree or a search-suggestion list into that shape
yourself (resolve hrefs and visibility in the host). Optional `action` / `name`
mirror `bw_search`: a non-empty query reveals a search row that navigates to
`action?name=<query>`.

**Open / close.** Cmd/Ctrl+K toggles; Escape and scrim click close; focus is
trapped in the panel via `x-trap` (host `@alpinejs/focus`). Any
`[data-bw-cmdk-open]` click opens. Events: `bw:command:open`,
`bw:command:close`, `bw:command:select`. Chrome uses the shipped `.bw-cmdk*`
kit classes already in `brickwork.css`.

### A second brickwork.css link silently undoes your brand (brickwork#271)

Brand overrides win only because they load **after** the single package
stylesheet. A second `<link>` to `brickwork/dist/brickwork.css` (often from an
embedded shell fragment that re-emits `<head>`) wins the cascade again and
reverts every `--bw-*` token to package defaults with no Django error. Name
the failure in [BRANDING.md](BRANDING.md) (symptom, mechanism, one-line
`document.styleSheets` check). With `DEBUG = True`, the same
`bw_js_registration_check` block also emits a stylesheet-duplicate console
warning (`data-bw-css-duplicate-check`). Emptying that block for CSP opts out
of both detectors.

### Missing include context is silent unless you opt into DEBUG loudness (brickwork#482)

An include-only component cannot raise when a required context variable is
omitted or misspelt: Django renders the region empty and the page still
looks structurally valid. Tags that wrap a Python function already raise
`TemplateSyntaxError`; the include-only majority cannot. The package answer
is `{% bw_require name=name %}` at the top of those templates (opt-in per
component, starting with `_page_header.html` and `_empty_state.html`).

With `DEBUG = True` (and therefore `bw_debug`), a missing or empty required
value emits a `console.warn` script naming the template and the keys. With
`DEBUG = False` the tag emits nothing. It never overlays the page and never
500s production. Pair this with Django's `string_if_invalid` in a smoke leg
if you want CI to catch the same class of miss (`tests/test_string_if_invalid.py`).

```django
{% load brickwork_components %}
{% bw_require title=title %}
```

### Marketing mobile nav without reproducing the header (brickwork#263)

The marketing shell's `marketing_nav_region` lets you insert a sibling of the
`<nav>` without filling the outer `marketing_header` and copying brand/nav/
actions markup. Include the package toggle and keep your nav content:

```django
{% block marketing_nav_region %}
  {% include "brickwork_marketing/components/_mobile_nav_toggle.html" %}
  <nav class="bw-site-header__nav" aria-label="{% translate 'Primary' %}">
    {% block marketing_nav %}
      <a href="{% url 'features' %}">Features</a>
      <a href="{% url 'pricing' %}">Pricing</a>
    {% endblock %}
  </nav>
{% endblock %}
```

`marketing.css` owns the collapse (hidden below `--bw-breakpoint-lg` / 64rem
until `[open]`, inline bar at that breakpoint and up). No Alpine. Wave
ownership: the region seam shipped with Wave 2 shell work; the package-owned
collapse behaviour closes the rest of #263 under Wave 3 public-navigation
craft.

### Marketing header overlay (ADR-105, brickwork#565)

Opt in on any page that extends the marketing shell. Default sticky solid
header is unchanged.

```django
{% block marketing_header_modifiers %}bw-site-header--overlay{% endblock %}
{% block marketing_header_attrs %} data-bw-nav-context="dark"{% endblock %}

{% block content %}
  <section data-bw-nav-context="dark">
    {% include "brickwork_marketing/components/_hero.html" with heading=... %}
  </section>
  <section data-bw-nav-context="light">
    ...
  </section>
{% endblock %}
```

Package CSS fixes the header over the first band and clears that first child's
top padding. The shell loads `brickwork/js/marketing-overlay.js` (vanilla,
no Alpine): after enhancement the header goes transparent, frosts on scroll
(`data-bw-scrolled`), and flips ink with `data-bw-nav-context` on marked
bands. Without JS the overlay header stays opaque and readable. ADR-057
`media_placement` is unchanged and composes with overlay.

## 6. The htmx version floor (brickwork#48)

brickwork's interaction contracts (the 422 form swap, toast delivery via
`hx-swap-oob`, modal dismissal via the `HX-Trigger: bw:modal:close` response
header, combobox server filtering) are built and CI-gated on **htmx >= 2.0**
only. That is the declared floor (BR-BW-HTMX-010): htmx 1.9 is out of contract.
htmx 2 alone does **not** make 422 swap: its default `responseHandling` still
marks `[45]..` as non-swapping errors. Consumers must opt 422 in (section 4),
or use an equivalent `htmx:beforeSwap` / meta `htmx-config` path. brickwork
does not test the htmx 1.x `beforeSwap` workaround.

A brownfield app on htmx 1.9 should treat the htmx 1 -> 2 upgrade as a
prerequisite workstream before the brickwork cutover, not something to reconcile
mid-migration. See [ADOPTION.md](ADOPTION.md) for sequencing.

## 7. Icons: bulk-registering a project set (brickwork#49, brickwork#77)

`{% bw_icon %}` renders from a name registry seeded with canonical Lucide names.
To vendor your own project set (your app carries more glyphs than the seed, or
its own names), register them in bulk at app-ready time with `register_icons`:

```python
# yourapp/apps.py
from django.apps import AppConfig

class YourAppConfig(AppConfig):
    name = "yourapp"

    def ready(self):
        from brickwork.icons.registry import register_icons
        register_icons(
            {
                # values are the INNER paint markup only, no <svg> wrapper:
                "invoice": '<path d="M4 2h12l4 4v16H4z" /><path d="M8 10h8" />',
                "shipment": '<path d="M3 7h13v10H3z" /><path d="M16 10h5v7h-5" />',
            },
            # names whose glyph should mirror under dir="rtl":
            directional=("shipment",),
        )
```

`register_icons(mapping, *, directional=())` takes a `{name: inner_svg_markup}`
dict and merges it into the registry; `directional` lists names that should flip
under RTL. Registering once at `ready()` makes every name available to
`{% bw_icon %}` across your templates.

### Icon registry trust boundary (ICO-002 / ICO-012, icvoss/django-brickwork#350)

Artwork is trusted verbatim. Icon paint content is inherently markup
(`<path>`, `<circle>`), so the package does not escape or allow-list what
`register_icons` stores: escaping would break the feature, and validation is
deliberately not the contract. Callers of `register_icons` own what they
register, the same shape as `django.utils.safestring.mark_safe`. Registering
untrusted markup (request bodies, CMS fields, third-party feeds) is an
injection. Register only project-authored or otherwise trusted glyphs.

Registry values are the paint content only (`<path>` / `<circle>` elements),
never a full `<svg>` document: the tag re-wraps every glyph in brickwork's own
`<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" ...>` wrapper,
which is where the size token, `aria` attributes, and RTL class are applied.
Strip the outer `<svg>` from whatever you vendor; a registered wrapper would
nest one `<svg>` inside another.

### Registration timing and collision semantics (brickwork#77)

- The registry is module-level and seeds itself at import from the vendored
  Lucide subset. `AppConfig.ready()` runs after imports resolve, so a `ready()`
  registration can never race the seed: the seed is always in place first, and
  your merge lands on top deterministically.
- **Re-registering an existing name overrides it.** That is the supported
  whole-glyph swap, not an error. Registering a new name augments the
  vocabulary. There is no unregister; to revert a swap, register the previous
  markup back.
- The directional flag only ever accumulates: a name the seed marks directional
  (`chevron-back`, `chevron-forward`, `external-link` and friends) stays
  directional when you override its glyph, so swap in artwork drawn for LTR and
  the RTL mirror keeps working.
- Register once at `ready()`, never per request: the registry is process-global
  shared state.

### The names brickwork's own chrome references (the minimum set)

brickwork's shipped templates hard-reference these registry names internally
(the nav collapse control, table sort affordances, dropzone, empty state,
alerts, and so on). Whatever family your app standardises on, these names must
stay registered (they are, out of the box, via the seed) for the chrome itself
to render:

<!-- chrome-icon-names:start -->
`arrow-down`, `arrow-up`, `bell`, `check`, `chevron-back`, `chevron-down`,
`chevron-forward`, `chevron-left`, `chevron-right`, `close`, `copy`,
`external-link`, `folder`, `info`, `menu`, `minus`, `search`, `sidebar`,
`sort`, `upload`
<!-- chrome-icon-names:end -->

Plus whatever names your own `NavItem.icon` values reference. A drift-guard
test in the brickwork suite asserts this list matches the shipped templates,
so it cannot rot silently.

### Heroicons, Lucide, and mixing families (brickwork#77)

The registry is a flat `name -> markup` mapping; nothing in brickwork cares
which family drew a glyph. Three supported shapes, in increasing effort:

1. **Mix families** (the low-effort default for a Heroicons app): keep the
   Lucide seed for the chrome names above, and register your app's set under
   its own names (`register_icons({"academic-cap": "..."})`), Heroicons names
   included. `{% bw_icon "academic-cap" %}` then renders your Heroicon while
   the nav chevron stays Lucide. Mixing is a visual-consistency judgement, not
   a mechanical constraint.
2. **Whole-family swap**: additionally re-register each chrome name in the
   list above with your family's glyph (override semantics, previous section).
   After that, every icon on the page, chrome included, is your family.
3. **Name-mapping**: there is no separate translation layer, and none is
   needed; registering your family's glyph under a brickwork chrome name IS
   the map. For the chrome set, the nearest Heroicons (v2, outline) names are:

   | brickwork chrome name | nearest Heroicons name |
   |---|---|
   | `arrow-down` / `arrow-up` | `arrow-down` / `arrow-up` |
| `bell` | `bell` |
   | `check` | `check` |
   | `chevron-back` / `chevron-forward` | `chevron-left` / `chevron-right` |
   | `chevron-down` | `chevron-down` |
   | `close` | `x-mark` |
   | `external-link` | `arrow-top-right-on-square` |
   | `folder` | `folder` |
   | `info` | `information-circle` |
   | `minus` | `minus` |
   | `search` | `magnifying-glass` |
   | `sidebar` | no direct equivalent; keep the seed glyph or draw your own |
   | `sort` | `arrows-up-down` |
   | `upload` | `arrow-up-tray` |

Two family-specific gotchas when vendoring Heroicons:

- brickwork's wrapper is **stroke-based** (`fill="none" stroke="currentColor"`,
  width from `--bw-component-icon-stroke-width`, default 2). Vendor the
  **outline** (24x24 stroke) family; it drops in directly. The solid and mini
  families are fill-based and would render invisible under a `fill="none"`
  wrapper unless you add explicit `fill="currentColor"` attributes to their
  paths; prefer outline.
- Heroicons outline is drawn at stroke-width 1.5, Lucide at 2. Registered
  Heroicons therefore render slightly heavier than their native weight. If you
  do the whole-family swap and want the native Heroicons weight, override
  `--bw-component-icon-stroke-width: 1.5` in your brand stylesheet; if you mix
  families, leaving it at 2 keeps the page's line weight uniform.

Licences: the shipped seed is Lucide (`lucide-static`, ISC; the Feather-derived
subset is MIT; both notices are in `NOTICE` at the repo root). Heroicons is MIT;
glyphs you vendor through `register_icons` are your project's vendoring, so
carry the family's licence attribution in your own project. brickwork never
ships Heroicons and does not pick a family for you.

Every `{% bw_icon %}` call must pass exactly one of `decorative=True` (the glyph
is purely decorative, hidden from assistive tech) or `label="..."` (a
non-decorative glyph, given an accessible name). Omitting both, or passing both,
raises `TemplateSyntaxError` by design (WCAG enforcement). `bw_button` / `bw_nav`
handle this internally; you only supply it when reaching for `{% bw_icon %}`
directly in a page template.

An unknown icon name raises `IconNotFoundError` naming the icon, with a
did-you-mean hint for a near miss (brickwork#74). The exception subclasses
`BrickworkError` and `LookupError`, deliberately not `KeyError`, so Django's
template machinery (notably the `{% partialdef %}` mechanism's bare
`except KeyError`) can never swallow it and report a phantom missing partial.

## 8. The marketing header: auth-aware actions (brickwork#85)

A real marketing site's header changes with auth state: anonymous visitors
see "Sign in / Get started", logged-in users see "Dashboard / Log out". The
marketing shell (`brickwork_marketing/shell/marketing.html`, opt-in via the
`brickwork.marketing` sub-app) deliberately ships no logged-in default:
brickwork never reads auth state itself (state is host-injected, the same
responsibility model as the app nav's `visible_items` gating), so the
supported pattern is your page branching the `marketing_actions` block on
`request.user.is_authenticated`.

Prerequisite: `django.template.context_processors.request` in your
`TEMPLATES` options (a Django default; section 1 keeps it), so `request` is
in template context.

```django
{% extends "brickwork_marketing/shell/marketing.html" %}
{% load brickwork_components %}

{% block marketing_nav %}
  <a href="{% url 'features' %}">Features</a>
  <a href="{% url 'pricing' %}">Pricing</a>
  <a href="{% url 'about' %}">About</a>
{% endblock %}

{% block marketing_actions %}
  {% if request.user.is_authenticated %}
    <a href="{% url 'dashboard' %}">Dashboard</a>
    <form method="post" action="{% url 'logout' %}">
      {% csrf_token %}
      {% bw_button "Log out" type="submit" variant="secondary" %}
    </form>
  {% else %}
    <a href="{% url 'login' %}">Sign in</a>
    {% bw_button "Get started" variant="primary" href="/signup/" %}
  {% endif %}
{% endblock %}
```

Notes on the shape:

- **Log out is a POST form**, not a link: Django's `LogoutView` rejects GET
  (since Django 5.0), so the authed branch carries a one-button form with
  `{% csrf_token %}`, styled through `{% bw_button type="submit" %}`.
- **A bare `<a>` in either slot is styled for you** (label voice, muted ink
  with a hover transition, never UA default blue), so plain links clear the
  marketing kit's contrast gate in both themes; reach for `{% bw_button %}`
  only where you want CTA weight.
- **Put this branch in your own base marketing template**, the one your
  landing, pricing and about pages all extend from
  `brickwork_marketing/shell/marketing.html`, so the header is auth-aware
  everywhere without repeating the block. If you started from the shipped
  `marketing/landing.html` example (copied, not extended: see the README's
  [Example pages](../README.md#example-pages) section), this is that file's
  own `{% extends %}` target.
- brickwork's *app* nav has a richer mechanism for the same need
  (`NavItem` with `required_permissions` / `visibility_policy`, filtered by
  `visible_items`); the marketing header is a small fixed set of links, so
  the plain template branch above is the supported marketing-shell shape.

## 9. Extending a component: a block name your pin does not define renders nothing (brickwork#193)

`_modal.html`, `_slide_over.html`, `_tooltip.html`, `_card.html`, `_alert.html`
and `_empty_state.html` are consumed by `{% extends %}`, not `{% include %}`:
your own partial extends the shipped template and fills its named blocks
(BR-BW-TPL-001, semver-public). Each of those templates' own `{% comment %}`
header names every block it defines and the version that introduced it; read
that header, not this guide or a newer checkout's source, before writing an
override.

The reason the header is the source of truth: Django silently discards a
`{% block %}` override that names a block the parent template does not
define. Not an error, not a warning, not caught by `DEBUG=True`, and
`get_template()` only checks parse-time syntax. So extending an OLDER pin
with a block name you copied from a NEWER checkout (or from these docs)
produces a structurally valid, entirely empty region, and a test that merely
loads or renders the page still passes; the gap only shows up by rendering
with real content and inspecting the output.

3.4.0 is the version boundary to know: it added concise block names
(`title`, `body`, `footer`, `header`, `actions`, `heading`, `action`,
`trigger`, and `_empty_state`'s new `icon`) alongside the older prefixed
names each one replaces (`modal_title`, `card_body`, `alert_body`,
`tooltip_trigger`, and so on). Upgrading is safe: every deprecated name is
still shipped alongside its concise successor, and both render if you
somehow fill both. The direction that is not safe is reading a concise name
from `main` or the current docs while pinned below 3.4.0. If you are not
certain which names your pin ships, check that version's own template file,
not this one.

## 10. Adding a shell: the six-point contract, and migrating docs pages off the marketing shell (ADR-091, icvoss/django-brickwork#439)

The four shells this package ships (`app.html`, `auth.html`, `centred.html`,
`brickwork_marketing/shell/marketing.html`) and the docs shell
(`brickwork/shell/docs.html`) all carry the same tacit contract. It was never
written down until ADR-091, since building the fifth shell was the point at
which the gap became a real cost rather than a convention every prior shell
happened to follow by imitation. If you are composing a page against any
shipped shell, or building your own site-level shell that extends `base.html`
directly, this is the whole of it:

1. **Extend `brickwork/shell/base.html`.** It owns the document skeleton: the
   `{% static %}` CSS link, the theme/density/dir attributes on `<html>`, the
   skip link, the no-JS floor, and the toast/modal/slide-over roots. A shell
   never rebuilds these.
2. **Override `{% block shell_variant %}` with your family name.** It renders
   into `<body class="bw-body bw-shell--{{ shell_variant }}">`, so pick a
   short, stable slug (`app`, `auth`, `centred`, `marketing`, `docs`) rather
   than anything you expect to rename.
3. **Override `{% block shell %}` with your layout.** This is the whole of
   what a concrete shell adds: the chrome, the named blocks, and the
   `*_region` wrapper seams your family needs (see the marketing shell's own
   header comment and `docs.html`'s for the worked idiom).
4. **Render `<main id="bw-main" tabindex="-1">` exactly once.** This is
   **load-bearing, not stylistic**: `base.html`'s skip link
   (`<a class="bw-skip-link" href="#bw-main">`, `base.html:66`) hard-codes
   that `href`, so a shell with no `#bw-main`, or with it duplicated, breaks
   the skip link silently: not a template error, just a link that jumps
   nowhere (or to the first of two matching IDs, which is almost never the
   one you meant). Nothing checks this for you at render time.
5. **Provide `content`** (or, for the docs shell, `content` inside the
   article region): the one block every concrete shell reserves for the page
   body it does not itself supply.
6. **Write the structured docstring.** A `States` / `Accessibility` /
   `Responsive` header comment, matching the four shipped shells and the docs
   shell. The Accessibility section names every landmark your shell renders
   and, if any `*_region` block can remove one, says so in **both** the
   region-block documentation and the Accessibility section: stating
   landmarks unconditionally when a region can remove them is the
   icvoss/django-brickwork#433 defect, and writing a new shell against this
   contract from the start is how it avoids repeating it.

### Migrating a docs page off the marketing shell

Before this shell existed, a docs surface's only option was the marketing
shell with a site-composed two-column layout bolted on (`{% block content %}`
holding a `.bw-docs-layout` grid, plus a site-owned rail partial). If that is
your current shape, moving to `brickwork/shell/docs.html` is a small,
mechanical migration:

1. **Switch `{% extends %}`** from `brickwork_marketing/shell/marketing.html`
   to `brickwork/shell/docs.html`.
2. **Delete your own `.bw-docs-layout` CSS and grid markup.** The shell now
   owns the two-column split, the mobile `<details>` disclosure, and the
   `--bw-breakpoint-lg` scale-up; your site-level copy of that layout (and its
   own `order: -1` comment) is redundant once the shell ships it.
3. **Move your rail markup into `docs_nav_region`** (or just fill the inner
   `docs_nav` block if you were not overriding the wrapper element itself).
   Your `{% bw_nav items=... active=... labels="wrap" %}` composition over your own nav
   items is unchanged apart from preferring `labels="wrap"` for document titles
   (icvoss/django-brickwork#671; the app sidebar keeps the truncate default); only the surrounding `<details>`/`<nav>` markup moves
   from your own partial into the shell.
4. **Move any page header markup into `docs_header`** (or `docs_header_region`
   if you need to replace its wrapper `<div>`), and any footer/feedback
   markup into `docs_footer` / `docs_footer_region`.
5. **Drop your marketing header/footer block overrides** for docs pages only
   if your docs surface never needed the marketing chrome; keep them if your
   docs pages still want the site's marketing header/footer around the new
   docs layout (the docs shell does not ship one of its own: see `docs.html`'s
   own header comment for what it does and does not carry).

What the docs shell deliberately does not give you: a table of contents / in-
page navigation region, a version-switcher region, or a feedback region.
None of these has a driving consumer yet (ADR-091 decision 2), so none ships
as an empty seam with nothing behind it. Build a table of contents, a version
switcher, or a feedback control into `docs_nav_region`, `docs_header_region`
or `docs_footer_region` respectively, as your own site-owned markup, exactly
as you already build `{% bw_nav labels="wrap" %}` composition into the nav rail today.

At the lg breakpoint the sticky rail scrolls inside the viewport
(`max-block-size: calc(100dvh - 2 * var(--bw-space-6))` with `overflow-y: auto`)
and its column width is `--bw-component-docs-nav-inline-size` (default `16rem`).
Override that token when titles need a wider rail; do not rewrite the grid.

### Related items / "see also" blocks (icvoss/django-brickwork#456)

There is no dedicated related-items component. Compose one from shipped
primitives on the docs shell (or any surface using family-neutral `.bw-card`):

1. Wrap the block in `.bw-band-grid.bw-band-grid--2` or `--3` for a responsive
   column layout (same grid vocabulary as feature bands and footer groups).
2. Render each item as `<a class="bw-card" href="...">` with a heading and
   short lede inside the card body. Whole-card links use the shipped
   `a.bw-card` treatment in `frontend/src/components.css`.
3. Keep copy in the view or template context; the partials take flat kwargs
   only, matching other marketing and docs bands.

See `examples/docs/home.html` for a three-card discovery grid using the same
card and grid vocabulary at docs scope.

### Site-wide chrome around the docs shell (icvoss/django-brickwork#448)

`docs_header_region` / `docs_footer_region` are **page-local**: scoped inside
`<article>`, meant for a version switcher or a feedback control that varies
per docs page (ADR-091 decision 2). Before this seam existed there was no way
to add your site's own header and footer, the same chrome every other page on
the site carries, so the only override point outside `<main>` was
`{% block shell %}` itself. That forced a consumer to reproduce the marketing
shell's own internal markup just to hang site chrome around a docs page:

```django
{# Do not do this any more: reproducing another shell's markup #}
{% block shell %}
<div class="bw-marketing">
  <header class="bw-site-header">
    <div class="bw-site-header__inner">
      {% include "_site_header.html" %}
    </div>
  </header>

  {{ block.super }}

  <footer class="bw-site-footer">
    <div class="bw-site-footer__inner">
      {% include "_site_footer.html" %}
    </div>
  </footer>
</div>
{% endblock %}
```

`docs_site_header_region` / `docs_site_footer_region` (and their inner
`docs_site_header` / `docs_site_footer` blocks) are the seam this was
missing: **site-wide** chrome, sited OUTSIDE `<main>` entirely, above and
below the two-column layout respectively. Overriding `{% block shell %}` for
this purpose is no longer necessary. Prefer the package shared site-chrome
includes (ADR-113 / BR-BW-TPL-008) rather than inventing a site `__inner`:

```django
{% extends "brickwork/shell/docs.html" %}

{# Replace the empty docs wrapper landmarks with the shared composition
   so you do not nest a second <header>/<footer>. #}
{% block docs_site_header_region %}
  {% include "brickwork/components/_site_header.html" %}
{% endblock %}

{% block docs_header %}
  <h1>{{ page_title }}</h1>
{% endblock %}

{% block content %}
  <div class="bw-prose">{{ body|safe }}</div>
{% endblock %}

{% block docs_nav %}
  {% bw_nav items=docs_nav_items active=docs_nav_active labels="wrap" %}
{% endblock %}

{% block docs_site_footer_region %}
  {% include "brickwork/components/_site_footer.html" %}
{% endblock %}
```

Fill brand, nav and actions by extending the includes, or by putting markup
inside a thin wrapper template that `{% extends %}`
`brickwork/components/_site_header.html` and overrides `brand_logo`,
`brand_wordmark`, `site_nav` and `site_actions`. Menu-driven horizontal nav
in the site header should use `{% bw_nav_header %}`. The marketing shell's
default chrome is the same shared includes with `.bw-site-*` only
(4.0.0 closed the dual-class marketing alias window); docs must wear
`.bw-site-*` only.

The older empty-region recipe (fill only `docs_site_header` /
`docs_site_footer` with ad-hoc markup) still works for thin chrome; when you
want marketing-grade band and measure, use the package includes via the
`*_region` overrides above.

`docs_site_header` and `docs_site_footer` render inside a `<div
class="bw-docs-shell">` flex column the shell now wraps everything in, which
supplies the sticky-footer layout (`min-block-size: 100vh`, the footer
region pinned to the viewport bottom with `margin-block-start: auto`) so a
short docs page never floats its site footer mid-viewport. Left unfilled,
both regions render empty and are CSS-hidden, so an existing 3.15.0
consumer's output is unaffected.

**Do not confuse the two pairs.** `docs_header` / `docs_footer` are
page-local and live inside `<main id="bw-main">`; `docs_site_header` /
`docs_site_footer` are site-wide and live outside it entirely. Filling
`docs_header` with your site's nav puts it inside the article, after the
skip-link target and ahead of the rail in the accessibility tree, which is
not where a repeating site landmark belongs. See `docs.html`'s own header
comment, "Site chrome vs page-local blocks", for the full contract.
## 11. Putting CMS-rendered content on the prose floor (icvoss/django-brickwork#448)

`.bw-prose` gives long-form content (blog posts, documentation, rich-text
fields) its typographic floor: heading scale, measure, and vertical rhythm.
The rhythm rule is a **child combinator**, and that has a consequence for
block-based CMS output specifically.

```css
.bw-prose > * + * { margin-block-start: var(--bw-space-5); }
```

This only spaces elements that are **direct children** of `.bw-prose`. A
block-based CMS (a page built from a sequence of typed blocks: text, quote,
tabs, and so on) wraps each block's own content in at least one element of
its own, so the actual paragraphs render two levels deeper than `.bw-prose`
itself, outside the reach of the child combinator. The symptom is easy to
spot once you know the cause: **the blocks are spaced correctly from each
other, but paragraphs inside a block sit flush against each other with no
gap**, as if the flow rhythm were simply missing.

> **Note (fixed in the release carrying icvoss/django-brickwork#461).** Before
> that fix, direct children of `.bw-prose` were flush too, so the "blocks are
> spaced correctly" half of the symptom above did not hold and the nesting
> explanation could not be distinguished from the package defect underneath it.
> Every per-element reset inside `.bw-prose` used the `margin` shorthand, which
> zeroed the flow rule's own `margin-block-start`. If you are on an earlier
> release and see flush paragraphs at **any** depth, including depth 1, that is
> the package defect and adding the wrapper rule below will not close it.
> Upgrade first, then apply this section if content genuinely nests.

Measured against icv-cms 1.0.0rc9, whose block markup nests two levels below
`.bw-prose`:

```
.bw-prose                     depth 0
  article.cms-block--text     depth 1   (the child combinator reaches this)
    div.cms-text__body        depth 2
      p                       depth 3   (unreachable: not a child of .bw-prose)
```

**This is not a `bw-prose` defect, and the fix is not to widen the rule.**
The child combinator is deliberate: `.bw-prose` spaces flow siblings rather
than putting a margin on each element, specifically so the first and last
child never introduce a stray outer margin that the surrounding section band
would then have to cancel out. Rewriting the rule as a descendant selector
would solve the CMS case but apply flow spacing inside every other nested
thing a consumer puts in prose too (a card, a callout, a nested component),
which is worse than the gap it would close. The rule stays as it is; the
consumer adds one small rule of their own.

**The fix, generalised to any block-based renderer**, is a single
descendant-scoped rhythm rule targeting each block's own inner wrapper:

```css
.bw-prose :where(.your-block__body, .your-other-block__content) > * + * {
  margin-block-start: var(--bw-space-5);
}
```

For icv-cms 1.0.0rc9 specifically, that is:

```css
.bw-prose :where(.cms-text__body, .cms-tab__content, .cms-quote__content) > * + * {
  margin-block-start: var(--bw-space-5);
}
```

This works with no `!important` because `.bw-prose` writes every one of its
descendant rules through `:where()`, which holds them at zero specificity
(`docs/DESIGN.md` section 3b and the block comment above `.bw-prose` in
`frontend/src/components.css` both describe this). A zero-specificity rule
never wins a specificity fight, so an ordinary class selector on the
consumer's side (`.bw-prose :where(...) > * + *` above has a specificity of
one class, from the consumer's own wrapper name) overrides it outright. That
is what keeps `.bw-prose` a floor a consumer builds on rather than a style
they have to fight: reach for the pattern above, not `!important`, whenever
you need to extend prose rhythm into a wrapper `.bw-prose` cannot see.

## 12. Journey contracts (Beat Phase D, icvoss/django-brickwork#544)

Five copyable journeys ship under `src/brickwork/examples/`. Each is one file
(or one section include) a consumer can paste without inventing hx- attributes
or Alpine beyond the documented start in section 5. The examples README owns
the table; this section is the INTEGRATION index so the seam guide and the
copy-paste tree stay linked.

| Journey | Copy from | Contract |
|---|---|---|
| Form validate | `examples/app/form.html` | Shared `{% partialdef form_region inline %}` + the view branches in section 4; no-JS full page and HTMX 422; axe covers the invalid field state via `form-errors-*.html` |
| Modal | `examples/sections/modal/confirm.html` | Extends `_modal.html` into `#bw-modal-root`; open with `hx-get` / `hx-target="#bw-modal-root"` / `hx-swap="innerHTML"` on a real anchor; close with `HX-Trigger: {"bw:modal:close": {"id": "..."}}`; focus trap is bwModal's |
| Toast | `examples/app/toast.html` | `{% partialdef toast_oob %}` returns `hx-swap-oob="afterbegin:#bw-toast-region"`; plain POST uses `django.contrib.messages` + `{% bw_alert %}` |
| List + filter | `examples/app/list.html` | `_filter_bar` (with `clear_href`) + `_data_table` (`responsive="stack"`, empty clear action) |
| Marketing CTA | `examples/sections/cta/centred-band.html` | Dual CTA band; recolour via brand-pack tokens only ([brand-pack examples](examples/brand-pack/README.md)) |

## 13. Marketing section shell and inner rail (ADR-057 Phase A, icvoss/django-brickwork#667)

A marketing band needs two layout facts: the **shell** can run edge to edge
(tint, inverse, atmosphere), and the **inner** content sits on the marketing
measure with the page gutter. Do not invent a site `bwui-*-inner` (or fight
`.bw-marketing__content > *` with per-page overrides) to get that.

**Class contract** (primary API):

```html
<section class="bw-section">
  <div class="bw-section__inner">
    {# your band content #}
  </div>
</section>

<section class="bw-section bw-section--bleed bw-section--tint">
  <div class="bw-section__inner">
    {# full-bleed atmosphere; content still on the marketing rail #}
  </div>
</section>
```

| Class | Role |
|---|---|
| `.bw-section` | Outer band; full-bleed capable. As a direct child of `.bw-marketing__content`, opts out of the legacy per-child measure/gutter. |
| `.bw-section__inner` | Shared rail: `--bw-component-content-max-width-marketing` + `--bw-density-page-gutter-inline`. |
| `.bw-section--bleed` | ADR-057 §1a `width=bleed` (same escape as `.bw-cta--bleed` / `.bw-cta-bleed`). |
| `.bw-section--tint` | ADR-057 §1a `band=tint` (background only). |
| `.bw-section__intro` | Optional wrapper for the shared intro stack (#695). |
| `.bw-section__overline` | Optional eyebrow; overline type role (uppercase at the class). |
| `.bw-section__heading` | Section heading; `heading-section` type role. |
| `.bw-section__lede` | Optional short supporting line; `body-lg` type role. |

Or `{% extends "brickwork_marketing/components/_section.html" %}` and fill
`section_content` (optional context `width` / `band`). Django `{% include %}`
cannot wrap caller markup, so author the classes directly when composing
inline. For the intro stack alone, prefer the classes above or
`{% include "brickwork_marketing/components/_section_intro.html" %}`.

**Migration.** Existing marketing component roots that are not yet on
`.bw-section` keep the legacy rail from `.bw-marketing__content > *`
(byte-identical). When a root opts into `.bw-section`, put content in
`.bw-section__inner` and stop relying on the legacy child rule for that band.
Section rhythm (`.bw-marketing__content > * + *`) still applies to
`.bw-section` roots. Proving migrations in the package: `_feature_grid.html`
(contained), `_methods.html` (contained, #675), `_outcomes.html` (contained,
#696), and `_cta_bleed.html` (bleed).
Other roots can adopt the wrap when they next need atmosphere past the
legacy rail.

## 14. One site chrome for every public page: `site.html` and the layouts (ADR-130, icvoss/django-brickwork#810)

From 4.11.0 a project defines its public header and footer **once**, and every
public page inherits them. Three package templates make this work:

| Template | Role |
|---|---|
| `brickwork/shell/site.html` (core) | The chrome parent. Carries the shared header and footer (the same markup as `_site_header.html` and `_site_footer.html`), wrapped in `<div class="bw-site">`. Renders no `<main>`. |
| `brickwork/layout/docs.html` (core) | Docs page kind: `<main id="bw-main" class="bw-docs">`, article before rail (ADR-091), `docs_header*`, `docs_footer*`, `docs_nav*`, `content`. |
| `brickwork_marketing/layout/marketing.html` | Marketing page kind: `<main id="bw-main" class="bw-marketing__content">`, `content`, shell variant `marketing`, loads the overlay script. Needs `brickwork.marketing` installed. |

The existing shells are unchanged and supported. Keep using them for pages that
must not carry your site chrome (another brand, a specimen, a demo).

### The recipe

1. Pin `django-brickwork>=4.11` **in the same change** as step 2. A project file
   that extends `brickwork/shell/site.html` on an older pin raises
   `TemplateDoesNotExist`.
2. Add **one** file to your project, at exactly this path, in a `DIRS` entry
   (searched before app directories) or in an app listed before `brickwork`:

   ```django
   {# templates/brickwork/shell/site.html #}
   {% extends "brickwork/shell/site.html" %}
   {% load i18n static brickwork_components %}
   {% block brand_logo %}<img src="{% static 'img/mark.svg' %}" alt="" width="24" height="24">{% endblock %}
   {% block brand_wordmark %}<a href="/">Acme</a>{% endblock %}
   {% block site_nav %}
     <a href="/features/">{% translate "Features" %}</a>
     <a href="/pricing/">{% translate "Pricing" %}</a>
     <a href="/docs/">{% translate "Docs" %}</a>
   {% endblock %}
   {% block site_actions %}{% bw_button "Sign up" href="/signup/" variant="primary" size="sm" %}{% endblock %}
   {% block site_footer %}{% include "brickwork_marketing/components/_marketing_footer_groups.html" with groups=footer_groups %}{% endblock %}
   {% block footer_legal %}&copy; Acme Ltd{% endblock %}
   ```

   It extends the package file **of the same name**. Django documents this form:
   "By using the same template name as you are inheriting from, `{% extends %}`
   can be used to inherit a template at the same time as overriding it."
3. Point each public page at a layout, never at `site.html`:

   ```django
   {% extends "brickwork_marketing/layout/marketing.html" %}
   {% block page_title %}Pricing{% endblock %}
   {% block content %}...{% endblock %}
   ```

   A page that extends `site.html` directly renders no `<main>`, leaves the skip
   link pointing nowhere and reports shell variant `base`.
4. Before moving a docs-shell page onto `brickwork/layout/docs.html`, grep it for
   `docs_site_header`, `docs_site_header_region`, `docs_site_footer` and
   `docs_site_footer_region`. The layout does not render them, so a moved page
   that still defines them loses that content without an error. Move it into
   your `site.html`.

### Blocks

`site.html` defines `brand_logo`, `brand_wordmark`, `site_nav_region`,
`site_nav`, `site_actions_region`, `site_actions`, `site_header_modifiers`,
`site_header_attrs`, `site_footer_region`, `site_footer`, `footer_legal` and
`layout`. `site_header_modifiers` and `site_header_attrs` default to the
context variables of the same name, so `{{ block.super }}` and the variable both
work. Override `site_nav_region` or `site_footer_region` empty to drop the nav
or the footer landmark. No mobile nav toggle ships on `site.html`: include
`brickwork_marketing/components/_mobile_nav_toggle.html` in your
`site_nav_region` if you want one.

A marketing page opts into the overlay header by filling
`site_header_modifiers` with `bw-site-header--overlay`. Overlay is
marketing-only by convention; the docs layout has no clearance for it.

### Reserved names

Block names are one namespace across the whole chain, and the more-derived
template wins silently. In your `site.html`:

- **Never define `shell` or `bw_js_registration_check`.** `brickwork.E002`
  (an Error) reports it.
- **Do not define `content` or any `docs_*` block.** Nothing checks this: an
  override that nests `content` in its footer renders the page body twice.
- `layout` is harmless there (the layouts define it lower in the chain and
  win), and the L0 blocks (`page_title`, `head_extra`, `head_js`, `body_js`)
  must call `{{ block.super }}` if they add to them.

`brickwork.W002` (a Warning) reports a `site.html` override that the loaders
find **after** the package's own copy, which renders the package's empty
chrome instead of yours. Fix the order (`DIRS`, or your app before
`brickwork`) rather than silencing it.

### Consumer test

The package cannot see your override, so add a test of your own:

```python
import re
from django.template import engines
from django.template.loader import get_template
from django.template.loader_tags import BlockNode
from django.conf import settings

ALLOWED = {
    "brand_logo", "brand_wordmark", "site_nav_region", "site_nav",
    "site_actions_region", "site_actions", "site_header_modifiers",
    "site_header_attrs", "site_footer_region", "site_footer", "footer_legal",
    "page_title", "head_extra", "head_js", "body_js",
}

def test_site_override_is_ours_and_defines_only_chrome_blocks():
    template = get_template("brickwork/shell/site.html")
    assert str(settings.BASE_DIR) in str(template.origin.name)
    names = {n.name for n in template.template.nodelist.get_nodes_by_type(BlockNode)}
    assert names <= ALLOWED, names - ALLOWED

def test_no_page_extends_site_html_directly():
    for path in (settings.BASE_DIR / "templates").rglob("*.html"):
        if path.match("brickwork/shell/site.html"):
            continue
        assert '{% extends "brickwork/shell/site.html" %}' not in path.read_text()

def test_each_layout_page_renders_one_of_each_landmark(client):
    for url in ["/", "/docs/"]:
        html = client.get(url).content.decode()
        assert len(re.findall(r"<main\b", html)) == 1
        assert html.count('<header class="bw-site-header') == 1
        assert html.count('<footer class="bw-site-footer"') == 1
```

## Contribute back

If a seam here was thin for your integration, or you hit a paper-cut this guide
did not cover, that is a docs issue worth filing on `icvoss/django-brickwork`.
The pilots that produced this guide filed exactly those findings, which is why
the walkthrough exists.

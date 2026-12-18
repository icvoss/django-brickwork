# Changelog

All notable changes to brickwork are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
semantic versioning. Template block names, HTMX target IDs, Alpine component
names, event names and token names are treated as public API (see the spec's
versioning contract).

## Unreleased

## [4.16.0] - 2026-12-18

### Added

`_pricing_tier.html` takes `heading_level` ("2", "3" default, "4"); `_preview_frame.html` takes an optional `label`.

### Fixed

Accessibility sweep (WCAG 2.2 AA plus axe best practice) across the shipped templates and examples, synced from icvoss/brickwork:

- `_pricing_tier.html` takes `heading_level` ("2", "3" default, "4"), registered in `appearance.COMPONENT_OPTIONS`; `_pricing_table.html` picks the level so tier names never skip one (brickworkui.com live audit #24). `examples/marketing/pricing.html` passes "2" under its hero.
- `_preview_frame.html` takes an optional `label`; a caption or label names the viewport region, and `_proof_collage.html` names each tile's frame, so frames are distinct landmarks.
- `{% bw_chart_data_table %}` in `hidden` mode renders no `role="region"`, name or tab stop on its wrapper.
- An empty `_data_table.html` with no empty-state copy shows default copy instead of an empty `<h2>`.
- Examples: `app/confirm.html` and `app/error-maintenance.html` have an `<h1>`; the comparison table's button row has a row header; the compact listing table's scroll region has its own name.
- The axe gate (`a11y/axe.spec.mjs`, `a11y/archetypes.spec.mjs`) now runs axe's `best-practice` rules on every whole page as well as WCAG 2.2 AA.
- @bwui 0.12.0: the site header marks the current page again (underline and full ink, in the phone menu too), and a button inside `.bw-prose` keeps its own label colour.

## [4.15.1] - 2026-12-16

### Fixed

Footer groups on phones from @bwui 0.11.1: link groups fit as many ~5.75rem columns as the phone allows, so three groups sit on one row from about 360px. No API changes.

## [4.15.0] - 2026-12-16

### Added

Marketing footer from @bwui 0.11.0: a new `brickwork_marketing/components/_marketing_footer.html` include sets an optional brand column (`brand_template`, `tagline`) beside the footer link groups. Footer groups sit two to a row on a phone and keep a column width from `md`, and an opt-in legal row (`bw-site-footer__legal-row`) is available.

## [4.14.1] - 2026-12-15

Navigation fixes from @bwui 0.10.1. No API changes.

### Fixed

- **Navigation fixes synced from icvoss/brickwork#392, and `@bwui/tokens`
  and `@bwui/css` pinned to 0.10.1:** below `lg` the open mobile header menu
  stacks the `{% bw_nav_header %}` links as full-width rows and an open header
  taller than the viewport scrolls; opening a page layout drawer focuses its
  close button; the app shell drawer has a scrim, and tapping it closes the
  drawer (#839); the labelled `{% bw_nav_rail %}` sizes its regions track and
  its list carries `bw-nav-rail__list--labelled` (#838).

## [4.14.0] - 2026-12-13

Page layout width and navigation. The new options are additive; phone
sidebars change shape (see Changed).

### Added

- **New page layout options:** `bw_page_option` accepts `page_width`
  (`full`, the default, or `contained`) and `start_sidebar_role` /
  `end_sidebar_role` (`complementary`, the default, or `navigation`) for
  `brickwork/layout/page.html` (icvoss/brickwork#389). Contained centres the
  sidebars and main within the content width; a navigation sidebar is a nav
  landmark and a popover drawer on phones.

### Changed

- **Page layout synced from icvoss/brickwork#389, and `@bwui/tokens` and
  `@bwui/css` pinned to 0.10.0:** the vendored `brickwork.css` carries the
  contained page frame and the navigation drawer. Visible on upgrade: below
  `lg` the page layout's sidebars are no longer `<details>` disclosures. Each
  sidebar is a `div` with an explicit landmark role; a `navigation` sidebar
  opens as a native popover drawer from a menu button at the top of main,
  and a `complementary` sidebar stacks after main.

## [4.13.0] - 2026-12-12

The configurable page layout. Additive: existing layouts, shells and classes
render as before.

### Added

- **Page layout (`brickwork/layout/page.html`):** synced from
  icvoss/brickwork#386. One configurable page base on the site shell:
  header, main, start sidebar, end sidebar and footer are blocks, and a
  sidebar left empty is not shown and gives its track back to main. Below
  `lg` the sidebars are native `<details>` disclosures after main.
- **`centred` preset (`brickwork/layout/centred.html`):** no header, footer
  or sidebars, main centred. For sign-in and similar pages.
- **`bw_page_option` filter:** the page layout sets each option from a block
  a child template overrides, wrapped in
  `{% filter bw_page_option:'<option>' %}`. The filter raises
  `TemplateSyntaxError` for a value outside the closed set
  (`start_sidebar_style` and `end_sidebar_style`: `inset` or `full`;
  `sticky_sidebars`: `on` or `off`; `main_width`: `page` or `centred`).
- **`site_header_region` block on `brickwork/shell/site.html`:** wraps the
  whole header so a layout can remove it, matching `site_footer_region`.
  Renders identically when not overridden.

### Changed

- **`@bwui/tokens` and `@bwui/css` pinned to 0.9.0:** the vendored
  `brickwork.css` now carries the page layout grid. No existing class
  changes.

## [4.12.0] - 2026-12-09

Lockstep with `@bwui` 0.8.1. A minor release that adds the motion and visual layers and the `sliding` argument on `{% bw_tabs %}`. No class, token, template, block or tag argument is renamed or removed.

### Visible on upgrade from 4.11.0

- **Modals, dropdowns and toasts animate when the reader allows motion.** Entrance and exit motion now sit behind `prefers-reduced-motion: no-preference` and scale by `--bw-motion-scale`. A reader who asks for reduced motion sees no change.
- **`brickwork.css` grows** by the motion and visual layers. A page that uses none of their classes renders the same.

### Added

- `{% bw_tabs %}` takes `sliding` (bool, default `False`). It adds
  `bw-tabs--sliding`, so one indicator glides to the selected tab once
  `bwTabs` runs; the no-JS floor and reduced motion keep the tabs' own
  markers (icvoss/django-brickwork#841).
- The motion and visual layers from `@bwui` 0.8.0 and 0.8.1 (parallax and scroll
  zoom follow the page scroll; layer parallax inside the new `.bw-parallax-frame`): the wheel's
  `brickwork.css` now carries `motion.css` and `visual.css`, and
  `brickwork.js` registers the Alpine motion components (`bwCarousel`,
  `bwMarquee`, `bwSplitText`, `bwPointer`, `bwCountUp`, `bwScramble`,
  `bwTypewriter`, `bwDraw`, `bwSlidingTabs`, `bwOdometer`, `bwScrubVideo`,
  `bwSwipeDismiss`, `bwCursor`). The opt-in `view-transitions.css` is
  mirrored into the frontend source.

## [4.11.0] - 2026-12-06

Lockstep with `@bwui` 0.7.0 (through 0.6.0). This is a minor release: it adds the ADR-130 site-chrome parent and its two layouts, two system checks and the CSS for twenty-six new components. No class, token, template, block or tag argument is renamed or removed.

### Visible on upgrade from 4.10.0

- **Page titles use the sans family.** `--bw-text-heading-xl-family` now resolves to `--bw-font-family-sans`. A brand that wants its display face on page H1s sets `--bw-text-heading-xl-family: var(--bw-font-family-display)`.
- **Three closed options now raise instead of falling back.** `_feature_grid.html` `columns` outside 2, 3 and 4, `_filter_bar.html` `submit_variant` outside primary, secondary, ghost and danger, and `_token_specimen.html` `heading_level` outside sm, md and lg raise `TemplateSyntaxError` on an include. A template that passed an unlisted value used to render the default silently.
- **The notification count is recoloured** to the solid danger pair, and dark danger buttons, disabled controls and the switch off-state change colour (0.6.0 fixes).
- **A project with its own `templates/brickwork/shell/site.html`** is now checked: `brickwork.E002` if it defines `shell` or `bw_js_registration_check`, `brickwork.W002` if the loaders find the package copy first.

### Added

- **One site chrome for every public page (ADR-130).** New `brickwork/shell/site.html` is a chrome parent carrying the shared site header and footer, and two layouts extend it: `brickwork/layout/docs.html` (the docs page kind, article before rail) and `brickwork_marketing/layout/marketing.html` (the marketing page kind, with the overlay opt-in). A project adds one file, its own `templates/brickwork/shell/site.html` that extends the package file of the same name and fills the brand, nav, actions and footer blocks once; its public pages extend a layout. New semver-public block names: `layout`, `site_header_modifiers`, `site_header_attrs` and `site_footer_region`. The existing shells are unchanged. See INTEGRATION.md section 14.
- **System checks `brickwork.E002` and `brickwork.W002`.** E002 (an Error) reports a project `site.html` override that defines the reserved `shell` or `bw_js_registration_check` block. W002 (a Warning) reports a project override that the template loaders find after the package's own copy, so the project's chrome is silently ignored.

### Changed

- **`_feature_grid.html` `columns` now raises on a value outside 2, 3 and 4** (icvoss/brickwork#344), like every other documented closed option. It used to render three columns for any other value. An int or a digit string is accepted. Likewise `_filter_bar.html` `submit_variant` (one of primary, secondary, ghost, danger) and `_token_specimen.html` `heading_level` (sm, md, lg) now raise on an include as well as through their tags (icvoss/brickwork#296).

- **Vendored `@bwui/tokens` and `@bwui/css` lockstep to 0.6.0** (icvoss/brickwork tag v0.6.0, icvoss/brickwork#369). It adds CSS for twenty-six new components and patterns: a split row and responsive grids, a settings row, a fieldset, input extras, an inline calendar and range, a notification item, toast and dialog description slots, progress tones, delta badges, an announcement pill, a split button, a toolbar, a chart tooltip, bar and area charts, a meter, social proof, a stretched-link card, a device frame, a tree view, a syntax highlight theme, a rating, a variant picker, a cart line, an order summary and a listing toolbar. It also fixes dark danger buttons (new `--bw-color-danger-solid` and `--bw-color-danger-solid-fg` tokens), dark disabled controls, the dark switch off-state, the photo-behind hero in dark, inline SVG icon sizing, the neutral badge on sunken surfaces and theme-region radius. Sparkline direction is now neutral, and `--good` and `--bad` add judgement colour. No template tag gains an argument in this release.
- **`{% bw_chart_data_table %}`'s scroll region is keyboard scrollable and named.** In visible and toggle mode the wrapper is `role="region"` with `tabindex="0"`, named by the caption as plain text (icvoss/brickwork#370). A safe-marked caption is stripped of tags and decoded first, so it can neither break out of the attribute nor be escaped twice. Hidden mode adds no tab stop.

- **Vendored `@bwui/tokens` and `@bwui/css` lockstep to 0.7.0** (icvoss/brickwork tag v0.7.0). It adds the `.bw-site` column and re-keys the overlay header clearance to `:is(.bw-site, .bw-marketing)` for the ADR-130 layouts. Page titles (`--bw-text-heading-xl-family`) now use the sans family, so a product that sets only `--bw-font-family-sans` gets its own face on page H1s; the docs table-of-contents title, rail summary and phone jump link read the label role instead of the display face (icvoss/brickwork#310). A brand that set a display face for page titles sets `--bw-text-heading-xl-family` to `var(--bw-font-family-display)` to keep it. The notification count uses the solid danger pair, so its ink is contrast-paired with its fill (icvoss/brickwork#291).
- **The nav flyout no longer swallows Tab pressed in the same tick as Enter** (icvoss/brickwork#304). When the panel is not displayed yet, focus moves to its first link once it renders, or on to the next tabbable element.
- **Template headers no longer tell a pip install to register option vocabularies** (icvoss/brickwork#343): the package registers them for every template it ships.

## [4.10.0] - 2026-12-06

Lockstep with `@bwui` 0.5.0 (through 0.1.19, 0.2.1, 0.2.2, 0.3.0 and 0.4.0). This is a minor release: it adds the commerce tags, the media picker and three new component templates, and it changes how every screen looks. No class, token, template, block or tag argument is renamed or removed, but read the upgrade list before bumping, because the default density is smaller.

### Visible on upgrade from 4.9.0

- **The default density is smaller (foundation v2).** Body text is 14px and md controls are 36px; the previous 16px/40px geometry is now `spacious`. Set `data-density="spacious"` to keep the old sizes.
- **Navigation is restyled.** Sidebar, nav and menu rows are 32px with 16px muted icons, and the active row is a neutral fill with no inline-start marker. `--bw-color-nav-item-active-bg` and `--bw-color-nav-item-active-text` change value; a project that overrides them keeps its own values.
- **Colour, radius and elevation retune.** The light accent and danger colours change, cards and alerts take `--bw-radius-xl` and a single `--bw-elevation-1`, badges take `--bw-radius-md`, tone badges lose their border and checkboxes and radios draw a 16px box in a 24px target.
- **A page header inside `.bw-page-header-region` takes the free track**, so its actions sit at the content edge.
- **Overrides go stale.** Re-copy any project override of a shipped shell template at the same path and re-diff any copied sidebar markup.

Details for each item follow.

### Added

- **Commerce components** (icvoss/brickwork `docs/components/commerce.md`), free:
  - `{% bw_price %}`: a pre-formatted price with an optional was-price and
    note. A sale is announced with visually hidden "Sale price" and
    "Original price" text, not only drawn struck through. A bare number
    (`24`, `Decimal("24.00")`) is a render error: format currency in the view.
  - `{% bw_product_card %}`: image, badge, title link stretched over the card,
    description, price and an optional add-to-cart POST form
    (`cart_action=`, `cart_fields=`, the page's CSRF token forwarded).
    `layout="featured"` sets media beside the body from md up;
    `unavailable=True` disables the button and labels it "Sold out".
  - `{% bw_product_grid %}`: a `<ul>` of product cards with an optional
    heading (cards take the next heading level), `columns=` `auto`, 2, 3 or 4,
    and an empty message. Unknown product keys raise.
  - `{% bw_cart_summary %}`: a read-only mini cart with lines, a `<dl>` of
    subtotal, adjustments and total, and checkout and view-cart links.
  - Checkout progress is the existing Stepper (`_stepper.html`,
    `mode="progress"`), not a new unit.
- **Media picker** (icvoss/brickwork `docs/components/media-picker.md`), free:
  - `{% bw_media_picker %}`: a `<fieldset>` of visually hidden native radios
    (or checkboxes with `multiple=True`) styled as asset cards, with
    `selected=`, `form_id=`, disabled assets and a `no_data`/`no_results`
    empty state. Search, upload, pagination and the library stay host-owned.
  - `{% bw_media_field %}`: the read-back half placed beside a field's hidden
    input: label, preview, choose/change and clear links (optionally
    htmx-enhanced with `hx_target=`) and the field error list.
- Templates and CSS are mirrored from icvoss/brickwork, and the CSS ships in
  the wheel through the `@bwui/css` pin (first in 0.1.19).
- **Three new component templates** mirrored from icvoss/brickwork#359, consumed by `{% include %}`: `_product_gallery.html` (a product's images with thumbnails, no carousel; `aspect` and `fit`), `_choice_cards.html` (radio or checkbox cards for delivery options, plans and extras; `columns`) and `_compare.html` (a before/after frame), plus the `bwCompare` Alpine component. Their option vocabularies are registered in `appearance.COMPONENT_OPTIONS`. Their CSS ships through the `@bwui/css` 0.2.1 pin and later.

### Changed

- **Example brand packs are renamed after their colours.** Renamed the example brand packs under `docs/examples/brand-pack/` after their colours, with each slug, directory, `data-bw-brand` value and visual-bar npm script renamed to match: `northline` is now `teal`, `northline-material` is now `teal-rounded`, `northline-dense` is now `teal-compact`, `harbour` is now `amber` and `folio` is now `green`. The old names collided with sample company names used in the gallery pages. A project that copied a pack keeps its own slug, so nothing changes for it. Dated audits keep the names they were written with.

- **Vendored `@bwui/tokens` and `@bwui/css` lockstep to 0.1.19** (icvoss/brickwork 1731b28, tag v0.1.19). The only change from 0.1.18 is the added commerce and media picker styles (`.bw-price`, `.bw-product-card`, `.bw-product-grid`, `.bw-cart-summary`, `.bw-media-picker`, `.bw-media-field`). Nothing existing changes on upgrade. Tokens are byte-identical to 0.1.18 apart from the version.

- **Vendored `@bwui/tokens` and `@bwui/css` lockstep to 0.2.1** (icvoss/brickwork 9155d20, tag v0.2.1; 0.2.0 plus the CTA bleed link tap-target fix). Breaking visually: foundation v2 (icvoss/brickwork#360) makes the default comfortable density 14px body text with 36px md controls; the previous 16px/40px geometry is now `spacious`. Controls share `--bw-control-radius`, the type scale moves to sevenths and the display face is the sans stack. The pin also styles the product gallery, choice cards and compare templates (icvoss/brickwork#359), so they leave the pending-pin list. No settings change is needed; set `data-density="spacious"` to keep the old sizes.

- **Vendored `@bwui/tokens` and `@bwui/css` lockstep to 0.2.2** (icvoss/brickwork tag v0.2.2; the navigation raise from icvoss/brickwork#363). Sidebar, nav and menu rows are 32px with 16px muted icons; the active nav row is a neutral fill with fg text and no inline-start marker (`--bw-color-nav-item-active-bg` and `--bw-color-nav-item-active-text` change). Tabs and pagination use control height with a 44px coarse-pointer tier, and the menubar, context menu, command palette, breadcrumbs, drawer and footer nav are restyled. No settings or template change is needed. The a11y list fixture with the account menu open now leaves out the page action, which the shorter open panel partly covers.

- **Vendored `@bwui/tokens` and `@bwui/css` lockstep to 0.3.0** (icvoss/brickwork tag v0.3.0). Checkboxes and radios draw a 16px box inside a 24px target that meets WCAG 2.5.8, with the edge as an inset shadow and the radio dot as a disc (icvoss/brickwork#365). The light accent is `oklch(0.55 0.19 264)` and danger `oklch(0.555 0.205 27)`; cards and alerts use `--bw-radius-xl`, cards drop the ambient shadow for a single `--bw-elevation-1`, badges use `--bw-radius-md`, tone badges lose their border and data table headers sit on the surface colour (icvoss/brickwork#366). No settings or template change is needed.

- **Vendored `@bwui/tokens` and `@bwui/css` lockstep to 0.4.0** (icvoss/brickwork tag v0.4.0, icvoss/brickwork#367). Tags take the control radius with hover, invalid and disabled states and 24px chip remove targets; one-time code digits gain hover, focus, invalid and disabled states; `.bw-kbd` has a keycap edge; the window control pre-lights on hover and rings the chip on keyboard focus; form error links keep body ink with a danger underline; file tree rows lose the link underline; and a page header inside `.bw-page-header-region` takes the free track, so its actions sit at the content edge. No settings or template change is needed.

- **Vendored `@bwui/tokens` and `@bwui/css` lockstep to 0.5.0** (icvoss/brickwork tag v0.5.0, icvoss/brickwork#368), a full component quality pass. Heroes get fluid, balanced padding, a centred `media-beside` layout, full-bleed `media-behind` media and an accent-tint product rear sheet. Pressed secondary and ghost buttons hold a pushed-in state; alerts, banners, callouts and toasts read as one tone family; the date picker no longer clips Sunday and marks today; data tables gain actions columns, an empty row and a sticky footer; avatars take a presence dot; chart cards gain legend items, swatches and an axis; and choice cards pair up on phones. Additive: no class, token or template is renamed or removed.
- **`{% bw_sparkline %}` draws its highlight marker as a zero-length round-capped `<path>`** instead of a `<circle>`, so the dot stays round when the svg stretches. Synced from icvoss/brickwork.

### Fixed

- **Example brand packs meet 3:1 in light mode.** Example brand packs now meet WCAG 1.4.11 (3:1) against their own surface in light mode. Amber's accent moves from `oklch(0.68 0.14 70)` to `oklch(0.62 0.14 70)` (2.70:1 to 3.43:1; dark text on it stays above 4.5:1 at 4.65:1), and the light warning colour drops in lightness in Teal, Teal rounded and Teal compact (`0.70` to `0.64`, 2.61:1 to 3.30:1), Amber (`0.72` to `0.62`, 2.29:1 to 3.37:1) and Green (`0.68` to `0.62`, 2.74:1 to 3.47:1). Dark-mode values are unchanged. Measured in the Brickwork component gallery's contrast matrix.

- **Example brand packs keep the brand in nested theme regions.** A `[data-theme="dark"]` section inside a branded light page, or a `[data-theme="light"]` section inside a dark one, now takes the pack's own values for that theme instead of falling back to the kit defaults. The light block also matches `[data-theme="light"]` and `[data-bw-brand="…"] [data-theme="light"]`, and the dark block matches `[data-bw-brand="…"] [data-theme="dark"]`. See `docs/brand-pack.md`.

## [4.9.0] - 2026-12-02

Lockstep with `@bwui` 0.1.18. This is a minor release, as 4.8.0 was, but read the upgrade list before bumping: invalid closed options now raise at render time on `{% include %}` and `{% extends %}`, and component roots no longer add outer margin.

### Visible on upgrade from 4.8.0

- **An invalid closed option raises `TemplateSyntaxError`** on `{% include %}` and `{% extends %}` as well as on tags. A value that used to render the default or a dead class is now a server error. That includes a page context variable that shares an option's name (for example `layout`, `density`, `variant`, `size`, `mode`, `width`, `align`, `placement` or `tone`) and holds an out-of-set value. The `{% bw_nav %}` `orientation` and `{% bw_button %}` `type` tag arguments raise too. Shipped templates need no registration in your project. Three documented closed options are not validated yet and still render as before: `_feature_grid.html` `columns` (icvoss/brickwork#344), `_filter_bar.html` `submit_variant`, and `_token_specimen.html` `heading_level` on an `{% include %}` (the `{% bw_token_specimen %}` tag validates it); the last two are mirror-only features tracked by icvoss/brickwork#296.
- **Component roots lose their outer margin.** A `bw-field` or `bw-alert` in plain block flow now sits flush against its next sibling. Put units in `bw-stack`, `bw-section-stack` or a layout gap.
- **Structural changes** you may target in CSS:
  - The `{% bw_form %}` `bw-stack` wrapper.
  - The docs shell's `.bw-docs-layout__body`.
  - The page header region and footer are capped to the content width.
- **Overrides go stale.** Re-copy any project override of a shipped template at the same path, because it misses those structural changes.
- **Dark treatments and focus rings are token-driven.** A subtree that overrides only `--bw-color-accent` must also set `--bw-color-focus-ring` and `--bw-color-accent-wash`. A brand pack that sets an ambient elevation token to `none` must use `0 0 0 0 transparent`.
- **`.bw-demo-barchart` no longer ships.**

Details for each item follow.

### Changed

- **`{% bw_nav %}` raises on an unknown `orientation`, and `{% bw_button %}`
  raises on an unknown `type`** (icvoss/django-brickwork#800). Behaviour change
  on upgrade: `{% bw_nav items=items orientation="diagonal" %}` (or a typo such
  as `"horizontl"`, or `"Horizontal"`) used to render a vertical nav silently;
  it now raises `TemplateSyntaxError` naming the allowed set
  (`horizontal`, `vertical`). `{% bw_button "Save" type="bogus" %}` used to emit
  `type="bogus"`; it now raises, and only `button`, `submit` and `reset` are
  accepted. An empty or unset `orientation` still means the default (vertical), as
  for every other option. Any template passing another value must be corrected; `orientation`
  and `type` left at their defaults are unaffected.

- **Every closed option the Brickwork templates validate is now registered, so
  the vendored templates do not break renders**
  (icvoss/django-brickwork#800, icvoss/brickwork#320). The templates now check
  their own documented options through `{% bw_options %}`. `appearance.COMPONENT_OPTIONS`
  carries the closed set for each of those template and option pairs (banner,
  chart card, chart data table, combobox, disclosure, dropdown, gauge, popover,
  preview frame, skeleton, sparkline, stat, stat comparison, stepper, tabs,
  theme switch, toast region, tooltip, trend indicator, version switch, form,
  nav, nav rail, app shell, and the marketing hero, section, call to action,
  feature grid, portrait, product shot, proof collage and stat band), plus the
  extra options on the button group, divider, empty state, data table and slide
  over. Without these, an `{% include %}` of a vendored template would raise
  "unknown appearance axis". Sets that a tag also checks (form `layout`, dropdown
  `trigger_mode`, tabs `variant`, combobox `filter_mode`, skeleton `variant`,
  gauge `threshold_token`, chart data table `mode`, sparkline `tone`, nav
  `labels`, nav rail `variant`, theme switch `layout`) are now read by the tag
  from that same table, with the same error messages. Behaviour change on
  upgrade: none for a valid call. An invalid value passed to one of these
  templates through a plain `{% include %}` now raises `TemplateSyntaxError`
  naming the allowed set instead of rendering a class with no CSS.

- **Vendored `@bwui/tokens` and `@bwui/css` lockstep to 0.1.18** (source mirror synced from icvoss/brickwork 71f497d, tag v0.1.18). Pip consumers get these through `{% static %}`, with no npm step of their own. The `bw_command`, filter bar `submit_variant` and token specimen `heading_level` / `show_heading` mirror-only edits are kept. Visible on upgrade:
  - **Invalid closed options now raise on `{% include %}` and `{% extends %}`.** The component and shell templates validate their own closed options through `{% bw_options %}`, so an out-of-set value raises `TemplateSyntaxError` naming the option and the allowed set. In 4.8.0 many of these silently fell back to the default rendering (for example `{% include "brickwork_marketing/components/_hero.html" with width="full" %}` rendered a contained hero), others rendered a class with no CSS, and `_alert.html` dropped the class. All now raise, so a typo that used to degrade quietly is now a server error. Affected families include marketing hero, section, CTA and stat band options and feature grid `variant`; stat `chrome` and `trend`; stat comparison `size`; chart card `legend_position`; disclosure and empty state `variant`; alert `variant`; account menu `placement`. Not validated yet: `_feature_grid.html` `columns` still falls back to 3 for a value outside 2, 3 and 4 (icvoss/brickwork#344), and `_filter_bar.html` `submit_variant` and `_token_specimen.html` `heading_level` (on an include) are interpolated unchecked (icvoss/brickwork#296). Valid and omitted values render as before. The vocabularies for the templates this package ships are registered by the package, keyed by the shipped template path, so rendering them, overriding one at the same path, or copying one and keeping its `component=` literal needs no registration. Your own template calling `{% bw_options %}` with its own component is validated against the shared axes only; a per-component axis such as `variant` or `size` raises as unknown, as before. The vendored template headers say a consumer that renders them registers the vocabularies when it vendors the release; for a pip install this package has done that, and the headers' wording is tracked upstream (icvoss/brickwork#343).
  - **Some values are now accepted that were rejected.** Loosening: non-string and falsy option values on templates that already validated are now accepted or treated as omitted. For example `_card.html` with `elevation=2` as an int raised on 4.8.0 and now renders, and `_chip.html` with `variant=False` likewise.
  - **Re-copy stale template overrides.** A project that overrides a vendored template at the same path keeps its older copy, so it misses the structural changes that replace the removed margins. An old `forms/_form.html` lacks the `bw-stack` wrapper, so the error summary and fields sit flush; an old `shell/docs.html` lacks `.bw-docs-layout__body`, so the TOC loses its spacing. Re-copy overrides from this release and reapply your edits.
  - **Check context variables named like an option.** `{% include %}` and `{% extends %}` pass the whole template context, so a page variable that shares an option's name (commonly `layout`, `density`, `variant` or `size`; any option a template validates counts) and holds a value outside the option's set now raises. Rename the variable, or on an `{% include %}` pass the option explicitly (`with layout=""` counts as omitted). `{% extends %}` cannot take `with`, so for `shell/app.html` `layout` rename the variable.
  - **Components no longer add margin around themselves.** `bw-field`, `bw-alert`, `bw-form-errors`, `bw-filter-bar`, `bw-bulk-actions-bar`, `bw-pagination`, the token specimen, the marketing portrait, bio and proof collage, the stat summary and others lost their outer margin, and `.bw-callout + .bw-callout` is gone. A hand-written field or alert in plain block flow now sits flush against its next sibling: put units in a stack (`bw-stack`, `bw-section-stack`, a layout `gap`). A form built on `bw-stack bw-stack--gap-xl` is one gap tighter between fields. Skeleton loading rows and titles are tighter. `.bw-page-header-region` and `.bw-footer` lost their own margins; the gap between page header region, content and footer now comes from `.bw-workspace`, so a header region or footer outside the workspace, or beside a custom content wrapper, loses its spacing.
  - **`{% bw_form %}` output has a new wrapper.** The error summary and fields are inside a `<div class="bw-stack">`, so a direct-child selector on your own form wrapper (`.my-form > .bw-form-fields`, `.my-form > .bw-form-errors`) stops matching. Spacing is unchanged.
  - **Page header region and footer are capped and centred to the content width**, as `.bw-content` already was. Where the cap binds, header actions and the footer move inward. Because the cap uses auto inline margins, a `.bw-page-header-region` or `.bw-footer` placed as a flex or grid item shrinks to its content. The stock workspace shell is block flow and is unaffected.
  - **Docs layout selectors change.** `shell/docs.html` now wraps the `content` block in `.bw-docs-layout__body`, so `.bw-docs-layout__main > h2` stops matching (use `.bw-docs-layout__body > h2`). A `bw-docs-toc` in your own wrapper or in `docs_header` loses its 24px and needs spacing from its parent.
  - **Dark treatments are token-driven.** Light renders as before. Under `[data-theme="dark"]`, `.bw-product-shot` gains its elevation, `.bw-product-chrome` takes elevation-2, `.bw-stat` and `.bw-stat-comparison` lose the at-rest shadow, and `.bw-empty-state--surface-plain` is flat. Under a `.dark` class, components that rendered no shadow in 0.1.17 (card, filter bar, bulk actions bar, empty state, dropdown and version-switch panels, topbar, site header and the marketing panels) now gain their elevation, because the dark ambient tokens are `0 0 0 0 transparent` instead of `none`. If you override dark shadows on these components, set the tokens instead. A brand pack that sets an ambient token to `none` now renders no shadow for the whole list: use `0 0 0 0 transparent`. Under `.dark`, the tooltip moves from elevation-2 to elevation-3 and the highlighted comparison column wash goes from 8% to 14%; a subtree overriding only `--bw-elevation-2` no longer moves the tooltip shadow (set `--bw-elevation-floating`). A subtree that overrides only `--bw-color-accent` must also override `--bw-color-accent-wash`.
  - **Focus rings read the focus tokens everywhere.** Rings that were raw accent (mobile nav toggle, site header nav links, docs nav jump and summary, docs TOC links, preview frame) and the focus border and halo on inputs, textareas, selects, the multi combobox field, the dropzone and the number stepper are now the `--bw-color-focus-ring` colour, slightly darker in light and more so in dark. `--bw-color-focus-ring` is set on the theme blocks, so a subtree such as `[data-bw-brand=...]` that overrides only `--bw-color-accent` no longer recolours focus: it must also set `--bw-color-focus-ring`. Focus offsets on the preview frame, notification trigger, nav items and calendar day now use the 2px focus offset token.
  - **`.bw-demo-barchart` no longer ships.** Markup that uses it is unstyled; build the chart with your own class or a chart component.
  - **New theme tokens** for the light-only treatments: `--bw-elevation-control-bevel`, `--bw-elevation-control-pressed`, `--bw-elevation-control-inset`, `--bw-elevation-panel-highlight`, `--bw-elevation-floating`, `--bw-color-edge-shade` and `--bw-color-accent-wash`, in `tokens.css`, `tokens.js`, `tailwind-theme.css` and `token-manifest.json`.
  - **Token source JSON** under `src/brickwork/tokens/source/` adds the seven new tokens, and the dark ambient elevation values change from `none` to `0 0 0 0 transparent`.
  - **Not reaching a Django consumer:** the React Combobox `change` fix and the `tokens.dtcg.json` baseline changes are in `@bwui` packages this wheel does not ship.

- **`_chip.html` accepts `size="xs"`, `"lg"` and `"xl"`** beside `sm` and `md`. The template and `@bwui/css` 0.1.18 already render all five steps (`bw-chip--size-xs` to `bw-chip--size-xl`); the closed set registered in `appearance.COMPONENT_OPTIONS` was the only thing that rejected them. A chip with `size="lg"` used to raise `TemplateSyntaxError`; it now renders. `size="xxl"` and other values still raise.

### Fixed

- **Closed options on the button, badge, alert and toast render targets are
  registered, and the tags validate from the same table**
  (icvoss/django-brickwork#800, icvoss/brickwork#320). `appearance.COMPONENT_OPTIONS`
  now carries the closed sets for `brickwork/components/_alert.html` (`variant`),
  `_button.html` (`variant`, `size`, `fit`, `type`), `_badge.html` (`variant`,
  `size`) and `_toast.html` (`variant`, `duration`). `{% bw_button %}`,
  `{% bw_badge %}`, `{% bw_alert %}` and `{% bw_toast %}` read their sets from
  that table instead of private copies, so a tag and an `{% include %}` of the
  same template accept the same values for every option the template validates.
  `_button.html` does not validate `type` on an include; only `{% bw_button %}`
  checks it. `{% bw_options %}` calls on
  these templates, added by the @bwui 0.1.18 sync, accept every valid
  value. The placement set (`start`, `end`) is one shared `PLACEMENTS` for
  `{% bw_dropdown %}`, `{% bw_version_switch %}` and `{% bw_theme_switch %}`.
  Valid calls render byte-identical.

## [4.8.0] - 2026-12-01

Lockstep with `@bwui` 0.1.17. This is a minor release, not a patch, because the nav flyout drops its ARIA menu roles, which is visible to consumers. It also carries two changes that merged ahead of the pin: the `bw_badge` outline variant (#780) and four new icons (#786).

### Visible on upgrade from 4.7.4

- **The nav flyout is a disclosure, not a menu.** `role="menu"`, `role="menuitem"` and `aria-haspopup="menu"` are gone. Panels are `<nav id="bw-flyout-<key>">` landmarks of plain links, and `{% bw_nav_rail %}` menu triggers carry `aria-controls` and `aria-expanded`. CSS selectors or tests that target the removed attributes must be updated.
- **`{% bw_flyout %}` panel keys are validated.** A key that is empty or contains whitespace now raises `TemplateSyntaxError`, because the key becomes a DOM id and an `aria-controls` target. Keys such as `"12"`, `"sales.orders"` and `"app:orders"` are accepted.
- **`.bw-btn--danger` reads `--bw-color-danger-on-fg`.** It is a new load-bearing token, contrast-paired with `--bw-color-danger`. Default values are unchanged. A brand that overrode `--bw-color-fg-on-accent` to recolour danger button labels must override `--bw-color-danger-on-fg` instead.
- **The neutral sparkline follows `--bw-color-chart-1`** (`--bw-color-sparkline-stroke: var(--bw-color-chart-1)`), so a brand retint of chart-1 now recolours it.
- **Rail and layout CSS changes from `@bwui` 0.1.17:** the icon rail expands as an overlay instead of reflowing the page, grouped form fields wrap below `sm`, and the page header description keeps its own line.

### Added

- `{% bw_button %}` accepts `form="<form-id>"`, rendered as the HTML `form` attribute on the `<button>`, so a primary submit can live in a layout slot such as `page_actions` outside its `<form>`. The value is stripped, a blank value emits nothing, and `form=` combined with `href=` raises `TemplateSyntaxError` (a link cannot submit a form). Backed by `@bwui` 0.1.17 (icvoss/django-brickwork#777).

- `{% bw_alert %}` accepts `action_label=` and `action_href=`, rendering one follow-up link (for example "Upgrade") inside the alert's body column under the message. The two are a pair: supplying one without the other raises `TemplateSyntaxError`, values are stripped, and with neither the output is unchanged. Backed by `@bwui` 0.1.17 (icvoss/django-brickwork#778).

- Icon registry gains `refresh-cw`, `clock`, `undo` and `circle-check`. `circle-check` aliases the artwork already used by `success`; the other three are vendored from `lucide-static` v1.28.0, the version the rest of the set is pinned to. `undo` flips under RTL (icvoss/django-brickwork#786).

### Changed

- Consumer-visible: the nav flyout no longer uses menu semantics. `role="menu"`, `role="menuitem"` and `aria-haspopup="menu"` are gone; it is now a disclosure (icvoss/brickwork#289, icvoss/django-brickwork#791), so CSS or tests that target those must update.
- `{% bw_flyout %}` panels are labelled `<nav id="bw-flyout-<key>">` landmarks of plain links, and `{% bw_nav_rail %}` menu-trigger buttons carry `aria-controls` and `aria-expanded`. The landmark is named by the trigger's `NavItem.label` (`items=` form) or by a `label` in a `{key: {"label": ..., "links": [...]}}` panel mapping (`panels=` form); a plain `{key: [links]}` mapping still works and falls back to the key.
- A `bw_flyout` panel key is now validated because it becomes a DOM id: an empty or whitespace-bearing key raises `TemplateSyntaxError`. Keys such as `"12"`, `"sales.orders"` and `"app:orders"` are accepted.
- `bwNavFlyout` gains the Tab bridge between trigger and panel, Escape focus return and a `focusout` close, covered by a new Playwright keyboard spec.

- **Vendored `@bwui/tokens` and `@bwui/css` lockstep to 0.1.17** (source mirror synced from icvoss/brickwork 43ec59f). Pip consumers get these through `{% static %}`, with no npm step of their own. Visible on upgrade:
  - **New load-bearing token `--bw-color-danger-on-fg`.** `.bw-btn--danger` now reads it, it is contrast-paired (4.5:1) with `--bw-color-danger`, and the brand gate checks it. Default values are unchanged. A brand that overrode `--bw-color-fg-on-accent` to recolour danger button labels must now override `--bw-color-danger-on-fg` instead. The manifest records 11 load-bearing names, 9 of them unconditional.
  - **New template options, byte-identical output when unset:** `_account_menu.html` `trigger_icon="none"` drops the leading icon; `_data_table.html` `caption_hidden` hides the caption visually; `_stat.html` `chrome="bordered"`; `_empty_state.html` `secondary_action_href` + `secondary_action_label` (rendered only with the primary pair).
  - **New optional hook `--bw-component-table-stripe-bg`** for the data table zebra fill. It is not declared by default; the rule falls back to `--bw-color-surface-sunken`.
  - **CSS fixes from icvoss/brickwork#290:** the rail icon no longer paints the raised tile, the icon rail expands as an overlay instead of reflowing the page, grouped form fields wrap below `sm`, the page header description keeps its own line, `[x-cloak]` ships, and the neutral sparkline follows `--bw-color-chart-1`.
  - **Not carried by this sync:** `{% bw_command %}`, filter bar `submit_variant` and token specimen `heading_level` / `show_heading` have no upstream source yet and stay as local mirror edits.
  - **Token source baselines:** semantic token source `$value` baselines regenerated from their `color-mix` derivations (icvoss/brickwork#303, #307). Rendered CSS is unchanged; tools reading `src/brickwork/tokens/source/*.tokens.json` see the corrected values, and some stale `{primitive.*}` aliases there are now literals.

### Fixed

- `{% bw_badge %}` now accepts `variant="outline"`. The template and the shipped `.bw-badge--outline` rule already documented it, but the closed variant set rejected it with a `TemplateSyntaxError` (icvoss/django-brickwork#780).

- A brand retint of `--bw-color-chart-1` now recolours neutral sparklines: `@bwui` 0.1.17 emits `--bw-color-sparkline-stroke: var(--bw-color-chart-1)` in every theme block (icvoss/brickwork#262). This repo adds a test that guards the shipped `tokens.css` for it (icvoss/django-brickwork#781, item 3).

- `{% bw_token_specimen %}` panes now carry `data-bw-brand`, so a brand pack scoped on `[data-bw-brand]` resolves inside each pane and the specimen shows the active brand's tokens rather than the package defaults. The brand is read from the `bw_brand` context variable the shell already uses, and an explicit `brand="<slug>"` overrides it (`brand=""` suppresses it); an explicit value must be an attribute-safe slug. With no brand the output is unchanged. Backed by `@bwui` 0.1.17 (icvoss/django-brickwork#787).

## [4.7.4] - 2026-11-28

Lockstep with `@bwui` 0.1.16. Pip consumers get forge chrome flyout/notifications
styles and opt-in nav section-fold CSS through `{% static %}`, with no npm step
of their own. The `#773` tag landed on `main` ahead of this pin; this cut puts
the matching stylesheet in the wheel.

Visible on upgrade from 4.7.3:

- **Vendored stylesheet pins `@bwui/css` and `@bwui/tokens` at 0.1.16.**
  `.bw-flyout*` / `.bw-notifications*` (django-brickwork#758) and
  `.bw-nav__section-fold` (#773) are styled in the shipped `brickwork.css`.
- **`{% bw_nav collapsible_sections=True %}`** folds vertical section headers
  as native `<details>` (already on `main` from #774; CSS arrives with this pin).

### Added

- **`{% bw_nav collapsible_sections=True %}` folds vertical section headers** (icvoss/django-brickwork#773). Section headers with children render as native `<details class="bw-nav__section-fold">` with a styled summary; the default remains the historical span markup. Sections open when they contain the active route, or when no section is an active ancestor so top-level routes keep the sidebar discoverable. Horizontal orientation and menu triggers are unchanged.

### Changed

- **Vendored `@bwui/tokens` and `@bwui/css` 0.1.16**: forge chrome (`.bw-flyout*`, `.bw-notifications*`) and opt-in nav section-fold styles for #773 / #758.

## [4.7.3] - 2026-11-26

### Added

- **`brickwork.E001` logging-handler boot check** (ADR-101 decision 3,
  `docs/STANDARDS.md` section 15, umbrella icvoss/icv-oss-umbrella#678).
  `manage.py check`, `check --deploy`, `runserver` and `migrate` fail with an
  Error when no logging handler is reachable from the `brickwork` logger (a handler on the
  logger itself, or on an ancestor while `propagate` stays true;
  `logging.lastResort` does not count). Without one, the failures this
  package logs (navigation warnings from `brickwork.navigation`) are invisible. It is an Error, not a Warning, as
  ADR-101 and STANDARDS require. Projects emitted by
  `python -m brickwork startsite` now include a root `LOGGING` handler in
  their `settings.py`, and the Path B quickstart settings block adds one, so
  both pass `manage.py check` out of the box.

### On upgrade

- **Behaviour change: `manage.py check` and `check --deploy` now error.** A
  project whose `LOGGING` configures no handler for `brickwork` or the root logger
  will see `brickwork.E001`, and the commands that run system checks
  (`check`, `runserver`, `migrate`, `makemigrations`) stop until it is fixed.
  Add a handler for `brickwork` (or the root logger) in `LOGGING`, e.g.
  `LOGGING["loggers"]["brickwork"] = {"handlers": [...], "level": "WARNING",
  "propagate": True}`, or list `brickwork.E001` in `SILENCED_SYSTEM_CHECKS`.

## [4.7.2] - 2026-11-23

Lockstep with `@bwui` 0.1.15, plus the forge chrome and command palette
surfaces that landed on `main` after 4.7.1. Pip consumers get the display
icon ramp and wave-b density geometry through `{% static %}`, with no npm
step of their own.

Visible on upgrade from 4.7.1:

- **Display icons scale from one base.** Vendored tokens carry OQ-SZ-3
  `--bw-icon-scale-*` and derived `--bw-component-icon-size-md` to `-2xl`.
- **Wave-b control geometry follows density tokens.** Vendored CSS reads
  `--bw-space-*` / `--bw-control-height` for kbd, tags, OTP digit and password
  controls instead of hard-coded rem.

### Added

- **`{% bw_command %}` command palette (cmdk), progressive enhancement over
  `{% bw_search %}`** (icvoss/django-brickwork#156; forge chrome seam under
  icvoss/django-brickwork#758). Renders kit `.bw-cmdk*` chrome. Without
  JavaScript the overlay stays closed, so a sibling search GET form remains
  the floor. With Alpine (`bwCommand`), Cmd/Ctrl+K opens it, Escape and
  scrim click close it, focus is trapped in the panel, and typing filters
  consumer-supplied items. Optional `action` / `name` mirror `bw_search` so
  a query can navigate to the same GET surface. Items contract and wiring:
  `docs/INTEGRATION.md` (Command palette over search). Craft CSS/JS needed
  no pin bump for cmdk: `.bw-cmdk*` is already in the vendored stylesheet;
  django PE is Alpine, parallel to craft's `initCmdk`.

- **`{% bw_flyout %}` rail flyout companion** (icvoss/django-brickwork#758).
  Kit CSS classes `.bw-flyout*` (craft Unreleased after `@bwui` 0.1.15;
  pending a later `@bwui/css` pin), `nav/_flyout.html`, and `bwNavFlyout`
  Alpine PE that wires `data-bw-nav-menu-trigger` to panel visibility and
  `aria-expanded`. Pass `panels=` (key to link dicts) or `items=` (derive
  from `menu_trigger` children). No-JS floor remains `{% bw_nav %}` in the
  mobile drawer.

- **`{% bw_notifications %}` topbar shell** (icvoss/django-brickwork#758).
  Native `<details>` bell trigger, count badge, and empty panel body for
  `{% block topbar_notifications %}`. Extend `_notifications.html` and fill
  `{% block body %}` for a custom list; rich feed models stay host-owned.

- **Forge chrome package-versus-host docs** in INTEGRATION.md and
  INTERFACE-SYSTEM.md for the three seams (cmdk stays on #156).

### Changed

- **Shipped stylesheet pins `@bwui/css` and `@bwui/tokens` at 0.1.15**.

## [4.7.1] - 2026-11-22

Lockstep with `@bwui` 0.1.14. The disclosure exit animation that 4.7.0
shipped in behaviour, but held behind the CSS pin, is now in the vendored
stylesheet.

### Changed

- **Shipped stylesheet pins `@bwui/css` and `@bwui/tokens` at 0.1.14**.
  `brickwork.css` includes the disclosure exit motion
  (`.bw-disclosure-closing` and related keyframes). Outside click, Escape,
  and group exclusivity from 4.7.0 now play that exit before `open` is
  removed, unless `prefers-reduced-motion: reduce` is set.

## [4.7.0] - 2026-11-20

Theme preference can follow the operating system, and header disclosures can
close from outside while a named group stays exclusive with JavaScript off.
The `@bwui` pin stays at 0.1.13: craft `v0.1.14` is tagged but not on npm yet
(GitHub hosted minutes), so the disclosure exit animation waits for the next
CSS pin. Outside click, Escape, and the `group` name work without that pin.
These change behaviour for existing pages, so the release is 4.7.0.

### Added

- **Theme switch can follow the operating system** (icvoss/django-brickwork#761).
  The theme axis accepts `system` as well as light and dark. The stored
  preference is the word `system`. `<html data-theme>` is always the resolved
  light or dark, and it updates when the operating system scheme changes
  while that preference remains selected. `layout="cycle"` is one button
  that steps light, then dark, then system. It does not replace inline or
  compact, and `placement=` stays compact-only.

- **Header disclosures dismiss outside and stay exclusive in a group**
  (icvoss/django-brickwork#762). The account menu takes an optional `group`,
  written as the native details `name`, so exclusive open works with
  JavaScript off. `bwDisclosure` closes that menu on a pointer outside or
  Escape. When the stylesheet provides the exit motion, the panel plays it
  before `open` is removed; with the shipped `@bwui` 0.1.13 pin the close is
  immediate. `prefers-reduced-motion: reduce` always closes immediately. A
  content disclosure does not dismiss from outside.

## [4.6.0] - 2026-11-19

Lockstep with `@bwui` 0.1.13. Pip consumers get the elevation ambient tokens, the single Card and Button CSS source, and the stronger light control borders through `{% static %}`, with no npm step of their own.

`{% bw_filter_bar %}` gains `submit_variant` (default `primary`). Page-header actions stack below the `sm` breakpoint. A definition table can take `width="full"`. These change behaviour for existing pages, so the release is 4.6.0.

### Added

- **`{% bw_filter_bar %}` accepts `submit_variant`** (icvoss/django-brickwork#735).
  The submit control defaults to `primary` and may be `secondary`, `ghost`, or
  `danger`, so a page that already has a primary action is not forced into two.

- **Definition `{% bw_data_table %}` accepts `width`** (icvoss/django-brickwork#738).
  `width="prose"` (default) keeps the prose measure; `width="full"` lets a
  definition table sit full-bleed beside sibling tables.

### Changed

- **Shipped stylesheet uses `--bw-elevation-ambient-*`** (icvoss/django-brickwork#734).
  The wheel's `brickwork.css` and `tokens.css` come from `@bwui` 0.1.13, so light
  cards carry the tokenised ambient halo beside `--bw-elevation-1`. Dark themes
  set those ambient tokens to `none`.

- **`{% bw_token_specimen %}` heading is controllable** (icvoss/django-brickwork#736).
  The specimen title defaults to heading-md, accepts `heading_level` (`sm` /
  `md` / `lg`), and can be omitted with `show_heading=False` when the page
  header already names the surface.

### Fixed

- **Filter and bulk-action bars no longer double-gap inside section stacks**
  (icvoss/django-brickwork#737). When a bar is a direct child of
  `.bw-section-stack`, its trailing stack-gap margin yields to the stack's
  own gap.

- **Page-header actions stack and icon-collapse below the `sm` breakpoint**
  (icvoss/django-brickwork#739). Icon-led action labels stay in the DOM for
  assistive tech while the narrow layout stops squeezing the description.

## [4.5.0] - 2026-11-17

Lockstep with `@bwui` 0.1.12 (the post-0.1.9 batch from icvoss/brickwork, plus the 0.1.12 a11y patch;
`v0.1.10` was tagged but never reached npm). Pip consumers get the new CSS and
tokens via `{% static %}` with no npm step of their own.

### Added

- **`{% bw_button %}` takes all five size steps and a `fit` option
  (icvoss/django-brickwork#748, ADR-125, ADR-126 section 3).** `size` accepts
  `xs`, `sm`, `md`, `lg` and `xl` (it was `sm`, `md` and `lg`); each step emits
  `bw-btn--size-<step>` and changes the control's height, padding, icon, gap
  and label size, with a 1.5 rem floor so `xs` still clears the WCAG 2.5.8
  target minimum. `fit="auto"` (default) or `fit="fill"` emits
  `bw-btn--fit-fill`; an unknown `fit` raises, and `fit="fill"` with
  `icon_only=True` raises, because a square control has no width to fill (no
  silent no-op, ADR-060). A `size` outside the five steps (`xxs`, `2xl`) still
  raises. The bare spelling stays deprecated for the steps it already covered.

- **Combobox: the whole craft contract** (owner ruling 2026-11-16, nothing
  deferred; closes `icvoss/django-brickwork#742`). `{% bw_combobox %}` gains
  `size` (`xs`, `sm`, `md`, `lg`, `xl`; default `md`), `disabled`, `readonly`
  (shown and submitted, not editable: a disabled floor plus hidden inputs),
  `disabled_options` (values; an options mapping may also carry
  `"disabled": True` and `"group": "Label"`), `aria_label` and
  `error_message`. A bound field's optgroup choices render as listbox groups
  (a heading and a `role="group"` list) and floor `<optgroup>`s instead of
  being flattened. Every combobox carries a clear control (hidden until a
  value or query, a Tab stop after the input) and a chevron, a multiple-mode
  chosen row shows a check, and multiple mode announces "added", "removed"
  and "cleared" through the status region. A bound field with no label and no
  `aria_label` raises. The text, frame, chips, rows and icons follow the size
  step through the control role variables, so text scales with the size.

- **Combobox status, busy and failure handling** (CMB-019, CMB-052). A visually
  hidden polite `role="status"` region announces the result count, "No matches",
  loading and failure. In server-filter mode the listbox carries `aria-busy`
  while a request is in flight, and a failed request (a non-2xx response or a
  network error) shows a translated error row beside the previous options and
  announces it instead of failing silently; the next query clears it. A
  disabled option (`aria-disabled="true"`, for example from a consumer's
  server-filter partial) is skipped by the arrow keys and cannot be chosen.
  The new `bw-combobox__error`, `bw-combobox__status` and `bw-combobox--multiple`
  hooks are listed in the craft contract; the tag arguments for groups, clear,
  disabled, readonly, `aria_label` and `error_message` remain with
  `icvoss/django-brickwork#742`.

### Changed

- **`{% bw_nav_rail %}` takes `variant`, not `density`** (ADR-125, owner
  ratified, icvoss/django-brickwork#745). The rail's labelled-or-icons choice
  is `variant="labelled"` (default) or `variant="icons"`; `density` now names
  only the global comfortable, compact and spacious axis. `density="labelled"`
  and `density="icons"` keep working for the deprecation window, emit a
  `DeprecationWarning`, and are removed in the next major. Passing `variant`
  and a different `density` together raises. Change
  `{% bw_nav_rail items=... density="icons" %}` to `variant="icons"`. The
  `--bw-density-rail-width` tokens keep their names (they track the real
  density axis).

- **Control size is now a density base times a named step; `@bwui/tokens` and
  `@bwui/css` pins move to 0.1.4** (ADR-125, icvoss/brickwork#31).
  `--bw-size-control-height-<step>` is computed from the density base and a
  kit-wide step ratio, so a density scoped to a subtree re-resolves the whole
  scale. Upgrade, in your terms: at comfortable density `bw-btn--size-sm`
  goes from 2rem to 2.1875rem and `lg` from 3rem to 2.8125rem; at compact `sm`
  goes from 2rem to 1.75rem and `lg` from 3rem to 2.25rem; at spacious `sm`
  goes from 2rem to 2.625rem and `lg` from 3rem to 3.375rem. `md` does not
  move. Small and large button padding follows the same ratio, and anything
  sized from `--bw-size-control-height-sm` or `-lg` (avatar, stepper marker,
  toggle track offset) moves with it. A brand that overrode
  `--bw-size-control-height-*` directly should override the density base
  (`--bw-density-control-height`) or `--bw-size-step-*` instead. The token
  manifest now lists 325 overridable names (was 313): the `xs` and `xl` height
  and padding tokens and the five `--bw-size-step-*` ratios.
- **One size class grammar, `bw-<component>--size-<step>`** (ADR-125 section 6,
  icvoss/django-brickwork#744). Templates and tags now emit
  `bw-btn--size-sm`, `bw-gauge--size-md`, `bw-modal--size-full`,
  `bw-slide-over--size-lg`, `bw-stat--size-sm` and
  `bw-stat-comparison--size-lg` (avatar, button group, card, chip and empty
  state already did). The bare spelling (`bw-btn--sm`) is **deprecated**:
  the vendored stylesheet keeps both selectors in one grouped rule for the
  deprecation window, so your own CSS or raw HTML written against the bare
  classes keeps working. The bare selectors are removed in the next major of
  django-brickwork. Selectors in your tests or brand CSS that target the emitted
  bare class names need to move to `--size-<step>`.
- **One shared size grammar and one shared density axis**
  (icvoss/django-brickwork#744). `brickwork.appearance.SIZE_STEPS` is the
  closed five-step set `xs`, `sm`, `md`, `lg`, `xl`. It is a ceiling, not a
  default: every component declares the subset it renders
  (`COMPONENT_OPTIONS`, `BUTTON_SIZES`, `GAUGE_SIZES`, `AVATAR_SIZES`, built
  with `size_subset()`), and `{% bw_options size= %}` on a component that
  declares none now raises instead of inheriting `sm`, `md`, `lg`. `xs` and
  `xl` are not accepted on any component yet, because none ships them.
  `brickwork.appearance.SIZES` is removed (it was `sm`, `md`, `lg`); import
  `SIZE_STEPS` or the component's own subset. `DENSITIES` is now the three-value
  `comfortable`, `compact`, `spacious` axis shared by `{% bw_options %}` and
  `{% bw_form density= %}`; the data table and list item declare
  `comfortable` and `compact` only (their stylesheet renders nothing for
  `spacious`) and reject `spacious` rather than ignore it.

- **Button raise, mirrored from `icvoss/brickwork` (`docs/components/button.md`).**
  The vendored `components.css` source mirror carries the raised Button; the
  shipped `brickwork.css` carries it once the `@bwui/css` pin moves to the
  release that includes it (a later pin bump, not this change). Behaviour that
  changes for an existing consumer when it does: a disabled or loading button
  no longer reacts to hover or press (a disabled ghost used to regain full ink,
  a loading primary painted disabled ink on the hover fill); a link button no
  longer underlines on hover; the leading icon is a plain glyph in the button's
  ink (it picked up the `bw-icon` raised box and a muted ink); a label stays on
  one line; a loading button keeps its variant colours instead of turning
  grey; a host with only `aria-disabled="true"` takes the flat disabled look;
  and `bw-btn--solid` (deprecated, never emitted by a template) is an alias of
  primary. Button geometry reads `--bw-size-control-*-md` (identical values).
  `tests/test_button.py` pins the state markup and the mirror.

- **Button `fit` and spinner sizing on the template mirror, from
  `icvoss/brickwork` (ADR-126 sections 3 and 4, `docs/components/button.md`
  section 13.4).** `_button.html` emits `bw-btn--fit-fill` when `fit="fill"` is
  in its context, after the icon-only class, and `_spinner.html` no longer
  writes an inline `--bw-icon-size`, so the spinner can follow the button's
  size step. The matching CSS and tokens (the four `--bw-control-*` role
  variables, the `--bw-size-control-icon-<step>` and
  `--bw-size-control-gap-<step>` tokens, `bw-btn--fit-fill`) are held back from
  the vendored source mirrors until the `@bwui/tokens` and `@bwui/css` pins move
  past 0.1.4, because the token-derivation test rightly refuses CSS that names
  a token the shipped `tokens.css` does not emit. Until then the shipped
  spinner keeps its 1 rem default, `fit="fill"` through a direct include has no
  effect, and the `bw_button` tag does not take `fit` (django-brickwork#748
  ships it with the pin bump, so the option is never a silent no-op). Behaviour
  that changes for an existing consumer after the pin moves: an `sm` button's
  icon and spinner are 14 px (was 16 px), and an `lg` button's are 18 px with a
  12 px icon-to-label gap (was 16 px and 8 px). `md` is unchanged.

- **Vendored substrate moves to `@bwui/tokens` and `@bwui/css` 0.1.12.**
  Lockstep with the post-0.1.9 `@bwui` batch plus the 0.1.12 a11y patch (icvoss/brickwork `v0.1.12`;
  `v0.1.10` was tagged but never reached npm). Consumer-visible substrate
  includes Channels kit primitives (`bw-progress__elapsed`, `bw-stat-summary`,
  chart-card head/total, `bw-window-control`, `bw-insight`, glyph entity marks,
  chart-mount height), the raised control and marketing surface since 0.1.9,
  ADR-128 palette source, and Combobox signed-off. Source mirrors (tokens DTCG,
  CSS layers, Django templates, frontend JS) move with it via
  `npm run sync:monorepo`. Pip consumers do not run npm; the CSS arrives with
  the wheel.

- **Vendored substrate moves to `@bwui/tokens` and `@bwui/css` 0.1.6.** The
  wheel's `tokens.css`, `token-manifest.json` and `brickwork.css` now carry the
  Button raise, the control role variables (`--bw-control-height`,
  `--bw-control-padding-inline`, `--bw-control-icon-size`, `--bw-control-gap`)
  and `bw-btn--fit-fill` (0.1.5), plus the 0.1.6 fix: buttons are `nowrap`, so
  the button-holding rows `.bw-form__actions`, `.bw-filter-bar__actions`,
  `.bw-modal__footer` and `.bw-slide-over__footer` now wrap onto a further line
  when they do not fit instead of widening the page (three buttons overflowed
  at 375 px on 0.1.5; icvoss/brickwork#52). Visible on upgrade: an `sm`
  button's icon and spinner are 14 px (was 16 px), and an `lg` button's are
  18 px with a 12 px icon-to-label gap (was 16 px and 8 px); `md` is unchanged.
  Pip consumers do not run npm; the CSS arrives with the wheel.

- **Vendored substrate moves to `@bwui/tokens` and `@bwui/css` 0.1.9, the
  ADR-127 computed type scale.** The type scale is now a type base times a
  multiplier (`--bw-font-size-base`, `--bw-font-scale-<step>`), the
  `bw-text-xs` to `bw-text-xl` size utilities ship, and the control font size
  (`--bw-control-font-size`) resolves onto the same ladder for Button and
  Combobox. Visible on upgrade, in consumer terms: density now scales type
  slightly (body text is 15 px at compact, 16 px at comfortable, 17 px at
  spacious; comfortable roles are unchanged); the raw `--bw-font-size-xl` to
  `-5xl` names moved up one step (`xl` 1.25rem, `2xl` 1.5rem, `3xl` 2rem, `4xl`
  2.5rem, `5xl` 3rem, and `6xl` is new at 3.75rem), so a brand that reads or
  overrides those raw names directly should re-pick them; a Button or Combobox
  `md` label is 16 px (was 14 px) with `xs` 12, `sm` 14, `lg` 18 and `xl` 20 px
  at comfortable; the legacy `bw-text-display-md`, `bw-text-title-*`,
  `bw-text-body-*` and `bw-text-label-md` aliases are deprecated and removed in
  the next major release (no django-brickwork template emits them). The source
  mirrors (tokens, CSS layers) move with it. Pip consumers do not run npm; the
  CSS arrives with the wheel (icvoss/django-brickwork#752).

- **Combobox markup and styling change on upgrade** (in consumer terms). The
  root now always carries a size class (`bw-combobox--size-md` by default), so a
  stylesheet that matched the bare class list is unaffected but one that matched
  the exact `class` string is not. The input and the option rows take the
  control font size (`--bw-control-font-size`), so a brand that overrode
  `--bw-text-label-size` moves them in proportion; at `md` the text is 14 px as
  before. A chevron and, while there is a value or a query, a clear control now
  sit at the inline end of the field; the clear control is a Tab stop after the
  input. A bound field with optgroup choices now renders groups (it was
  flattened). Needs the `@bwui/css` 0.1.7 pin carried by this release; the
  markup keeps its previous appearance on an older stylesheet.

- **Multiple-mode combobox: one frame for chips and input** (CMB-031,
  deliberate break). `{% bw_combobox multiple=True %}` now renders
  `bw-combobox--multiple` on the root. Once the vendored `@bwui/css` carries
  the matching rules (the next pin bump; this release's CSS is unchanged), the
  frame moves from the input to the field wrapper, the input becomes
  borderless, the frame grows with wrapped chips, and chips shrink to fit the
  control height (the remove control is 1.5rem, no longer 2.75rem). A consumer
  that styles the multiple-mode chip row or the input border will see a layout
  change. Single mode is unaffected. Until the pin is bumped the markup keeps
  its previous appearance.

### Fixed

- **Brand token validation accepts the shipped computed control-size tokens.**
  `render_brand_css` rejected `calc(var(--bw-density-control-height) *
  var(--bw-size-step-md))` (a product, which the generic value fallback did not
  allow), the same class of defect as icvoss/django-brickwork#473: the package
  rejecting its own defaults. `*` is now permitted in the fallback; the
  injection guard (no braces, semicolons, remote `url(`) is unchanged.

- **`{% bw_button href=... loading=True %}` is no longer a navigable link.** A
  link button that is loading now renders the same non-navigable
  `<span aria-disabled="true" aria-busy="true">` a disabled link button
  renders, because a busy control must not be operable and an anchor stays
  focusable and navigable whatever `aria-disabled` says. Before this it stayed
  a live `<a href>` with a spinner and no `aria-busy`. A link button with
  both `disabled=True` and `loading=True` is busy, not flat. A plain `<button>`
  with `loading=True` is unchanged (`aria-busy` plus `disabled`).
  Mirrored from icvoss/brickwork (Button raise, `docs/components/button.md`,
  `GAP-BTN-5`).

- **The vendored substrate no longer carries the parallel control text tables.**
  `@bwui/tokens` and `@bwui/css` 0.1.7 and 0.1.8 published
  `--bw-size-text-step-<step>` and `--bw-size-control-font-size-<step>`, which
  ADR-127 forbids; 0.1.9 removes them and points the control font size at
  `--bw-font-size-<step>`. Nothing in django-brickwork read the removed names.
  Closes icvoss/django-brickwork#752.

- **`{% bw_combobox %}` behaves like a native select where it did not**
  (craft contract `docs/components/combobox.md` in `icvoss/brickwork`, CMB-012,
  013, 022, 023, 050). A click or tap on the input now opens the list
  (keyboard focus alone still does not). Choosing, removing a chip, Backspace
  removal and `clear()` now fire a bubbling native `change` event on the floor
  `<select>`, only when the selection actually changed, so dependent fields and
  `hx-trigger="change"` wiring work. In single mode the input text always
  returns to the committed label when focus leaves without a choice (blur, Tab,
  outside press, Escape on a closed list); previously emptying the box or
  pressing Escape left it blank over a retained value that the form still
  submitted. Choosing the blank option now empties the input and is treated as
  no selection, as rehydration already did. Moving the pointer over an option
  makes it the single active row. The enhanced input is named from the floor's
  `<label>` (or `aria-label`) at init when the template supplied no
  `aria-labelledby`, which names the explicit `name=`/`options=` trio path
  when the consumer wrote a plain `<label for>`.

- **Combobox and `bw-input` visual repairs, mirrored from `icvoss/brickwork` (c7b19b6)
  (combobox sign-off, wave 1).** The vendored `components.css` source mirror
  now carries the repairs; the shipped `brickwork.css` carries them once the
  `@bwui/css` pin moves to the release that includes them (a later pin bump,
  not this change). In the combobox: the placeholder uses `--bw-color-fg-muted`
  (it measured 2.62:1 light and 3.84:1 dark as `fg-subtle`, under the 4.5:1
  text floor), the chip remove control uses `--bw-color-fg-muted` (it measured
  2.39:1 light as `icon-muted`, under the 3:1 non-text floor), a disabled
  combobox input prompts in the disabled ink, and the multiple-mode typing run
  basis grows from 4rem to 6rem so a short placeholder wraps to its own line
  instead of being clipped. Every `bw-input` state rule for `[readonly]` and
  `:disabled` now sets `background-color` rather than the `background`
  shorthand, so a disabled `select.bw-input` keeps its chevron. In the
  upstream `@bwui/css` the document-level input fallback is now zero
  specificity, so disabled and read-only text inputs paint their own fill and
  ink, and the page ground uses the defined surface token (icvoss/brickwork#25,
  #26).
- **`{% bw_combobox %}` empty and failure rows are `aria-disabled` options.**
  Both rows were `role="presentation"`, so when no option matched (or an
  options request failed) the visible listbox owned no option and axe reported
  `aria-required-children`. They are now `role="option" aria-disabled="true"`:
  announced as unavailable, never chosen, never reached by the arrow keys (the
  script still selects options by class). A consumer that counted
  `[role="option"]` rows to count choices should count `.bw-combobox__option`
  instead.

## [4.4.0] - 2026-11-14

First-run and lockstep release: clean-directory `startsite`, selectable
starters, and a single `@bwui` 0.1.3 substrate with no Django-only CSS
overlays. Pip consumers still `{% static %}` the same filenames.

### Added

- **Monorepo lockstep for tokens and CSS layers** (icvoss/django-brickwork#718,
  ADR-119 Wave D). DTCG tokens and `shell`/`nav`/`components`/`marketing` CSS
  are mirrors of `icvoss/brickwork`; see `LOCKSTEP.md`, `lockstep-manifest.json`,
  and `npm run sync:monorepo`. CI asserts mirror hashes.
- **`python -m brickwork startsite DIRECTORY` runs with no Django project.**
  `manage.py startsite` needed a project to run in, so a consumer starting from
  an empty directory had to build one by hand before they could run the command
  that builds one. The new module entry point configures just enough Django to
  run `startsite` and nothing else, so `pip install django-brickwork` followed by
  `python -m brickwork startsite .` is the whole clean-directory path. It never
  reads the caller's settings. `manage.py startsite` is unchanged and still works
  inside a project.
- **`startsite --starter` selects one of two starters.** `public-site` is the
  existing landing page and docs home with no database. `data-app` is new: an
  `invoices` app with a model, a migration and a `seed_demo` command, a dashboard
  whose figures are aggregates over the rows, and a filterable, sortable,
  paginated list, both pages copied from the shipped `app/dashboard.html` and
  `app/list.html` examples. Both starters pass the same WCAG 2.2 AA gate the
  package does, with `data-app` scanned populated.
- **Emitted projects carry a `requirements.txt`** pinning the django-brickwork
  that wrote them, and a `.gitignore`.
- **QUICKSTART documents the existing-project path as one complete page.** Path B
  shows the settings lines, URL, view, context, template and static brand
  stylesheet in one place, and `tests/test_quickstart_docs.py` writes those
  blocks into a fresh `startproject` project to prove they work as written.

### Changed

- **Frontend build vendors `@bwui/tokens` and `@bwui/css` by name.**
  `npm run build` copies `@bwui/tokens` dist (including the Django-shaped
  `token-manifest.json`) and minifies `@bwui/css` into `static/brickwork/dist`
  instead of compiling DTCG and CSS layers a second time in this repo.
  From `@bwui` 0.1.3 the published CSS already includes index extras and
  document a11y ([icvoss/brickwork#11](https://github.com/icvoss/brickwork/issues/11));
  local `vendor-overlays.css` is removed. Alpine registration JS is still a
  Vite compile here.
- **Bump `@bwui/tokens` and `@bwui/css` pins to 0.1.3.**
- **`startsite` emits the `public-site` starter by default, which is two pages,
  not three.** The previous default project carried a landing page, an app
  dashboard and a docs home. The dashboard moved into the new `data-app`
  starter, where it reads a database; the default now emits the landing page and
  docs home only. Run `startsite --starter data-app` for the dashboard. Emitted
  output carries no semver guarantee (ADR-095), but a consumer who scripts
  `startsite` and expects `/app/` will find it gone.
- **The emitted brand stylesheet moved from `static/pages/brand.css` to
  `static/brand.css`**, linked as `{% static 'brand.css' %}`, because the two
  starters no longer share an app directory to nest it in. Only projects emitted
  after this release are affected; existing ones are untouched.
- **`startsite` accepts a directory that holds only a `.git`, `.venv` or `venv`
  entry.** It used to refuse any non-empty directory, so the natural first step
  of creating a virtual environment in a fresh project directory made the
  command refuse. Any other entry still refuses before a file is written.
- **`startsite` no longer runs Django's system checks on its own invocation.**
  It writes files and reads no models or URLs, and the clean-directory path has
  no settings module to check. The emitted project's own `manage.py check` is
  unchanged.
- **The `docs/QUICKSTART.md` install path no longer runs `django-admin
  startproject mysite .` before `startsite myproject`.** That sequence made two
  projects, the second nested inside the first.

## [4.3.1] - 2026-09-24

Patch for 4.3.0's `width="bleed"` hero: on viewports wider than the
marketing measure its content sat one page gutter outside every other
band. No change for a consumer that does not use `width="bleed"`.

### Fixed

- **Hero `width="bleed"` keeps the page gutter** (follow-up to
  icvoss/django-brickwork#710). In 4.3.0 the bleed hero's inline padding was
  `max(gutter, cap)`, so on viewports wider than the marketing measure the
  copy and media sat one page gutter outside every other band's content
  edge. It is now cap plus gutter, matching the rail rule and
  `.bw-section__inner`. No change on viewports narrower than the measure.

## [4.3.0] - 2026-09-24

One axis, prompted by the first consumer of 4.2.0's soft-stage: the hero
gains `width="bleed"` so a first band can run edge to edge on desktop
widths instead of clipping to the content rail. No behaviour change for an
existing consumer on upgrade: omitting the option, or passing
`width="contained"`, is byte-identical to 4.2.0.

### Added

- **Hero `width` axis: bleed** (icvoss/django-brickwork#710). `_hero.html`
  accepts `width="contained"` (default, byte-identical) or `width="bleed"`
  (`bw-hero--bleed`), spelled exactly as `_section.html`'s own `width` axis
  (ADR-057 section 1a). `"bleed"` reuses the section shell's fluid viewport
  escape so the hero box, and therefore a `atmosphere="soft-stage"` wash-and-
  grid layer or a `media_placement="behind"` inverse panel, runs edge to edge
  on desktop widths instead of clipping to the marketing content rail, while
  `.bw-hero__copy` and `.bw-hero__media` stay on the marketing measure and
  gutter. CSS-only axis: no markup changes, so it composes with every other
  hero option and with the overlay header's own first-child clearance
  (BR-BW-MKT-006). No behaviour change for an existing consumer: omitting the
  option, or passing `width="contained"` explicitly, renders byte-identically
  to before this option existed. Example: `examples/sections/hero/bleed-soft-stage.html`.

## [4.2.0] - 2026-09-23

Marketing sustainment: the three package-owned gaps that still forced
site CSS on a real landing page close here (soft-stage atmosphere,
product-shot chrome, section enter motion). No behaviour changes for an
existing consumer on upgrade: every new option defaults to the previous
output, and omitting it is byte-identical (golden-string tests on the hero
and section skeletons). Two new tokens, `--bw-color-stage-wash` and
`--bw-color-stage-grid`, join the overridable set; nothing existing moves.
With this release the marketing kit is in sustainment: the required
archetype matrix was already 7/7, and remaining work is demand-gated
(umbrella `docs/plans/brickwork-marketing-sustainment.md`).

### Added

- **Hero and section `atmosphere` axis: soft-stage** (icvoss/django-brickwork#570).
  `_hero.html` and `_section.html` accept `atmosphere="none"` (default,
  byte-identical) or `atmosphere="soft-stage"` (`bw-hero--atmosphere-soft-stage`
  / `bw-section--atmosphere-soft-stage`) for a decorative, `aria-hidden`
  wash-and-grid layer behind the band's copy, painted from `--bw-color-stage-wash`
  and `--bw-color-stage-grid` (derived from the accent/border pair, dark values
  authored). Composes with `media_placement` (not a synonym for `"behind"`) and
  with the overlay header (BR-BW-MKT-006): soft-stage is the first-band
  atmosphere under an overlay, never a second shell. Example:
  `examples/sections/hero/soft-stage.html`.

- **Product-shot include for hero and feature media slots** (icvoss/django-brickwork#571).
  New `{% include "brickwork_marketing/components/_product_shot.html" %}`:
  elevation and optional `window="none"` (default) or `window="light"`
  (decorative, `aria-hidden` traffic-light dots) chrome around consumer-owned
  media. Content-only: no named block, no caption, no scroll-inspection
  region, distinct from `_preview_frame.html`'s live-specimen contract and
  never emitting `.bw-preview-frame` or `.bw-gallery-preview-frame`. Composes
  in `_hero.html`'s `media` block under every `media_placement`. Example:
  `examples/sections/hero/product-shot.html`.

- **Section `reveal` axis: CSS-only enter motion** (BR-BW-MKT-009).
  `_hero.html` and `_section.html` accept `reveal="none"` (default,
  byte-identical) or `reveal="enter"` (`bw-hero--reveal-enter` /
  `bw-section--reveal-enter`) for a one-shot enter timed from
  `--bw-duration-slow` / `--bw-ease-out`, gated to
  `prefers-reduced-motion: no-preference`. The no-JS render is the final
  resting state; under `prefers-reduced-motion: reduce` the animation and
  transform are forced off (`!important`, MOT-003). Decorative only, never
  the sole means of revealing content. Example:
  `examples/sections/section/reveal.html`.

## [4.1.0] - 2026-09-23

Marketing pages gain quieter proof shapes (plain stat chrome, start-aligned
CTA, a shared section intro and an outcomes band), and the app shell gains a
three-region layout with an icon-only capability rail and menu triggers. No
behaviour changes: every new option defaults to the previous output.

### Added

- **Stat tile `chrome` axis** (icvoss/django-brickwork#694). `_stat.html`
  accepts `chrome="card"` (default KPI chrome, byte-identical) or
  `chrome="plain"` (`bw-stat--chrome-plain`) for proof figures without
  border, elevation or card padding. `_stat_band.html` forwards `chrome`
  explicitly; pair `align="start"` with `chrome="plain"` for an airy proof
  band. Example: `examples/sections/stats/plain-start.html`.

- **Section shell shared intro** (icvoss/django-brickwork#695). Documented
  class contract inside `.bw-section__inner`: `.bw-section__overline`,
  `.bw-section__heading`, `.bw-section__lede` (optional `.bw-section__intro`
  wrapper), using package type roles. Helper include
  `_section_intro.html`. Example: `examples/sections/section/intro.html`.

- **Quiet outcomes / columns band** (icvoss/django-brickwork#696). New
  `{% include "brickwork_marketing/components/_outcomes.html" %}` for equal
  columns of `{heading, body}` with an optional section foot text link
  (`url` + `link_label`). No cards, no stages, no per-column CTA. Sibling
  of `_methods.html`, not a variant. Example:
  `examples/sections/outcomes/quiet-columns.html`.

- **CTA band `align` axis** (icvoss/django-brickwork#697). `_cta.html` accepts
  `align="center"` (default, byte-identical) or `align="start"`
  (`bw-cta--align-start`) for quiet contact-foot stacks. Pair with
  `band="plain"` for a soft left close. Example:
  `examples/sections/cta/start-aligned.html`.

- Density tokens `--bw-density-rail-width` and
  `--bw-density-rail-width-expanded` (all three density axes), for the
  icon-only rail resting and expanded widths
  (icvoss/django-brickwork#701).

- **App shell `layout="regions"`** (icvoss/django-brickwork#700 / #703):
  full-width topbar above sibling capability rail, contextual sidebar, and
  workspace. New blocks: `rail_region` / `rail`, `sidebar_region` (wraps the
  existing sidebar aside). Empty `{% block rail %}` or `{% block sidebar %}`
  collapses that column (`--bw-shell-*-track` to 0) and reclaims width;
  omitting a `*_region` wrapper does the same. Icon-density rails expand their
  grid column on hover and keyboard focus, keeping revealed labels visible.
  Default `layout="sidebar"` and `layout="topbar"` stay supported; nested
  `.bw-nav-two-tier` inside `{% block sidebar %}` is unchanged. Mobile keeps
  one drawer tree for both columns.

- **`{% bw_nav_rail density="icons" %}`** (icvoss/django-brickwork#701):
  icon-only resting rail at `--bw-density-rail-width`, labels on
  hover/focus-within expand to `--bw-density-rail-width-expanded`. Default
  `density="labelled"` keeps caption labels visible.

- **`NavItem.menu_trigger`** (icvoss/django-brickwork#702): rail entries that
  open a menu render as `<button aria-haspopup="menu" aria-expanded="false">`.
  The flyout panel is not shipped (consumer-owned seam). Validation rejects
  trigger + URL or trigger + `section_header`. In `{% bw_nav %}` a trigger
  renders like a section header so children stay reachable on the no-JS /
  mobile floor. Link rail entries stay real anchors by default.

## [4.0.0] - 2026-09-19

Major: **clean-break removal** of already-deprecated template block names,
`--bw-font-size-3xs`, and the marketing dual-class chrome window. No new
features. Owned consumers must rename in the same upgrade wave; a helper
codemod ships as `scripts/codemod_4_0_blocks.py` (dry-run by default).

### Removed

- **Deprecated template blocks** (ADR-077 SS4 / CHANGELOG 3.4.0,
  `removedAt: 4.0.0`). Old fills are silently discarded by Django. Upgrade:

  | Old | New |
  |---|---|
  | `card_header` / `card_title` / `card_actions` / `card_body` / `card_footer` | `header` / `title` / `actions` / `body` / `footer` |
  | `modal_title` / `modal_body` / `modal_footer` | `title` / `body` / `footer` |
  | `slide_over_title` / `slide_over_body` / `slide_over_footer` | `title` / `body` / `footer` |
  | `alert_body` | `body` |
  | `tooltip_trigger` | `trigger` |
  | `empty_state_action` | `action` |
  | `_empty_state` `title` / `description` | `heading` / `body` |

  Trap: on `_empty_state.html`, `title` was the deprecated predecessor of
  `heading`. On `_modal.html`, `_slide_over.html` and `_card.html`, `title`
  is the current name. Check the file you extend.

- **`--bw-font-size-3xs`** (TYP-022 / icvoss/django-brickwork#281). Floor
  remains `2xs` (chrome) / `xs` (content). Override or delete any consumer
  rule that referenced the removed custom property.

- **Marketing dual-class chrome aliases** (ADR-113 one-minor window closed).
  Shared marketing/site chrome emits `.bw-site-*` only. Selectors and
  hand-rolled markup that keyed off `.bw-marketing-header*` /
  `.bw-marketing-footer` (landmark / BEM chrome, not composition classes
  such as `bw-marketing-footer__groups`) must move to `.bw-site-*`. Overlay
  opt-in is `bw-site-header--overlay` (was `bw-marketing-header--overlay`).

### Changed

- Template contract baseline and `template-manifest.json` no longer list the
  removed block names or a non-empty `deprecated` array for this lot.
- Preferred migration helper: `python scripts/codemod_4_0_blocks.py <path>`
  (add `--write` to apply).

### Fixed

- **Marketing CSS build truncate** during the dual-class rename: a broken
  `:where(img, svg)` selector on `.bw-site-header__brand-wordmark` made
  Lightning CSS stop mid-file, so the shipped `brickwork.css` dropped
  marketing component rules (hero, section shell, testimonials, and the
  rest). Restored the closed `:where` and rebuilt the asset.
- **Marketing archetype examples** still emitted `.bw-marketing-header__nav`
  after the dual-class window closed, so dark-theme nav links fell back to
  the UA blue and failed axe contrast. Renamed to `.bw-site-header__nav`.
- **Docs shell dual-class assertion** incorrectly required
  `.bw-site-header` to be both present and absent after a mechanical rename;
  restored the negative check against the removed marketing alias names.

## [3.38.0] - 2026-09-18

Minor: **CHT-006 chart adapter** with tooltip series swatch suppression
(#301). Ships a tested `chart-theme.js` module; no charting engine is
bundled. No breaking change intended for existing consumers (additive
static artefact and docs). Consumer action after upgrade: import
`{% static 'brickwork/js/chart-theme.js' %}` when mounting Chart.js or
ApexCharts so tooltip swatches stay suppressed.

### Added

- **Chart adapter recipe with tooltip-swatch suppression**
  (icvoss/django-brickwork#301, CHT-006). Ships
  `static/brickwork/js/chart-theme.js`: `brickworkChartTokens(el)` reads the
  ADR-082 chart vocabulary via `getComputedStyle`; `brickworkChartTheme(
  "chartjs"|"apexcharts", …)` returns an engine-shaped options fragment with
  the tooltip series swatch suppressed (`displayColors: false` /
  `tooltip.marker.show: false`). No charting engine is bundled or named as a
  Python extra (ADR-082 Decision 9). Consumer recipe in `docs/INTEGRATION.md`
  section 5a; regression in `tests/test_chart_theme_adapter.py`.

## [3.37.0] - 2026-09-18

Minor: **shared site chrome** (ADR-113) plus the public lead **"Beautiful by
default"**. Family-neutral `_site_header` / `_site_footer` land for docs and
any Prefer≥4 site that wants one chrome vocabulary; marketing dual-classes
for one minor so existing selectors keep working. No breaking change intended
for existing consumers on omitted seams. Consumer action after upgrade:
Prefer≥4 sites inventing `bwui-*-inner` docs chrome bridges can delete them
and include the package templates (brickworkui.com#244).

### Added

- **Shared site chrome** (ADR-113 / BR-BW-TPL-008). New family-neutral
  includes `brickwork/components/_site_header.html` and `_site_footer.html`
  with canonical `.bw-site-*` classes. Styles live in `frontend/src/shell.css`.
  Docs `docs_site_*` seams consume these includes. App, auth and centred do
  not gain this chrome by default. Overlay stays marketing-shell-only.

### Changed

- **Public lead is "Beautiful by default"** (owner direction 2026-09-18).
  Customer outcome: frontend your Django site fast, confident it delivers an
  excellent experience across devices. G1 ("One interface system for the
  Django surfaces you ship") moves to support. `docs/POSITIONING.md`,
  README, QUICKSTART and the PyPI description updated in the same pass.
  Honesty clause kept: the lead is the package-default promise, evidenced by
  VISUAL-BAR and cited audits, not a warranty on every consumer page.

- **Marketing shell dual-class window** (ADR-113). Default marketing header
  and footer landmarks emit both `.bw-site-*` and `.bw-marketing-*` for one
  minor so Prefer≥4 sites selecting on marketing names keep working while
  docs adopts `.bw-site-*` only. Existing block seams are unchanged.
  Consumer note: Prefer≥4 sites inventing `bwui-*-inner` for docs chrome can
  delete those bridges after upgrading and including the package templates.
## [3.36.0] - 2026-09-18

Minor: **Wave F personal-presence marketing** plus the ADR-097 whole-value
`aria-label` migration slice. Additive marketing sections and hero presence
options for personal/portfolio-shaped pages; nineteen include-only and
tag-backed labels now emit through `{% bw_attr %}`. No breaking change
intended for existing consumers (omitted new options stay byte-identical).
Explicitly deferred: chart adapter with tooltip-swatch suppression (#301),
ADR-097 extends-group / URL-scheme residue after this `aria-label` slice,
and demand-gated `#156` command palette.

### Added

- **Hero presence slots** (icvoss/django-brickwork#672). `_hero.html`
  gains an optional `subheading` string/block (between heading and lede,
  stronger than the lede), an optional `meta` safe-HTML/string or
  `meta_items` list under the actions row, `eyebrow_tone`
  (`accent` default | `sentence`), and `media_shape`
  (`default` | `circle`). `align="start"` / `"end"` now left- / right-align
  `.bw-hero__actions`. Circle media is sized by
  `--bw-component-hero-media-circle-size` (14rem). Omitted defaults stay
  byte-identical. Composes with `media_placement`, decoration (#645), and
  `eyebrow_marker` (#659).

- **Stat band start alignment** (icvoss/django-brickwork#673).
  `_stat_band.html` gains `align` (`center` default | `start`). `start`
  emits `bw-stat-band-section--align-start` for an airy left-aligned proof
  band (heading and tiles pin to the inline start). Omitted / `center`
  stays byte-identical to the centred KPI layout. Exercised by
  `examples/sections/stats/start-aligned.html`.

- **Marketing case / result list section** (icvoss/django-brickwork#674). New
  `_case_list.html` structural include: ruled rows of `{result, heading, body,
  url?}` (figure | name + note), not feature cards. Optional section heading;
  empty items render the heading alone, or nothing when that too is empty.
  Whole-row link when `url` is present. Copy-paste example:
  `examples/sections/case-list/ruled.html`.

- **Quiet methods / columns band** (icvoss/django-brickwork#675). New
  `{% include "brickwork_marketing/components/_methods.html" %}` for light
  two-column reading layouts (name, optional stages line, short body,
  underline text link). Default chrome is not a card: no raised surface and
  no whole-column hit target. Optional section `heading`; empty-graceful.
  Does not replace `_feature_grid.html` for product landings. Example:
  `examples/sections/methods/quiet-columns.html`.

### Changed

- **Whole-value `aria-label` sites route through `{% bw_attr %}`**
  (icvoss/django-brickwork#390, ADR-097). Nineteen include-only / tag-backed
  `aria-label="{{ … }}"` interpolations across account menu, alert, avatar
  group, badge, button, chip, code, dropdown, gauge, ranked list, search,
  theme switch, toast, version switch, and the app shell sidebar toggle now
  emit via the seam. Tag-path `escape_attribute_value` for those labels
  folds into strip-then-`bw_attr` so entities escape once. The derived
  classifier inventory shrinks by the same nineteen `known_exempt` hits.
  Extends-group templates and URL-scheme validation are unchanged.

## [3.35.0] - 2026-09-18

Minor: **Wave B marketing pack, Wave C hygiene, Wave D seam/classifier work, and Wave E consumer docs/layout** land together. Additive and gate-hardening: new marketing options and tokens, docs-shell fixes, the interaction contract manifest, and ADR-057 Phase A section shell. No breaking change intended for existing consumers. Explicitly deferred: chart adapter with tooltip-swatch suppression (#301), ADR-097 flatatt / `{% extends %}` residue (#390), umbrella wall amendments for CHT-014/CHT-017 (icvoss/icv-oss-umbrella#838), and demand-gated `#156` command palette.

### Added

- **Interaction contract manifest** (icvoss/django-brickwork#229). Third
  generated sibling beside `token-manifest.json` and
  `template-manifest.json`: `interaction-manifest.json` declares Alpine.data
  component names, dispatched `bw:` event names, and package-owned HTMX
  target IDs (`bw-modal-root`, `bw-slide-over-root`, `bw-toast-region`),
  extracted from source and CI drift-gated. Closes the BR-BW-VER-001 gap
  that left three of five versioned surfaces undeclarable (including
  `bwThemeSwitch` / `bw:theme-switch:change` from #228).

- **Derived attribute-position classifier gate** (icvoss/django-brickwork#390,
  ADR-097). A test-time scan re-derives every `attr="{{ ... }}"` under
  `src/brickwork/templates/brickwork/`, classifies each hit as composed,
  extends-unreachable, or known-exempt, and pins the residue to a checked-in
  inventory that cannot grow or shrink silently. Seam-covered `bw_attr` /
  `bw_data_attrs` sites and author-literal if/elif class modifiers are
  validated by absence. Does not migrate residual sites; #390 stays open.

- **Hero measure tokens for heading vs lede**
  (icvoss/django-brickwork#640). `.bw-hero__copy` reads
  `--bw-component-hero-copy-max-width` (default the prose measure).
  `.bw-hero__heading` and `.bw-hero__lede` read
  `--bw-component-hero-heading-max-width` and
  `--bw-component-hero-lede-max-width` (both default `100%`), so a brand can
  widen the display heading without also widening the lede, without scoping
  a rule to `.bw-hero__*`. Package-default layout stays byte-identical.

- **Feature grid item slots** (icvoss/django-brickwork#641). Each
  `_feature_grid.html` item may now carry optional `eyebrow`, `meta`,
  `badge`, `cta_label` and `pending` keys (absent means omitted). With
  `url` and `cta_label` together the card keeps its whole-card link and
  shows visible footer CTA text; `pending` applies reduced emphasis via
  `--bw-opacity-muted` and stays non-interactive without a `url`.
  Omitting the new keys leaves existing cards byte-identical.

- **Label role exposes family and tracking** (icvoss/django-brickwork#642).
  `--bw-text-label-family` (default the sans family) and
  `--bw-text-label-tracking` (default `0em` via `--bw-font-tracking-normal`)
  ship on the type ladder, and `.bw-btn` reads both, so a brand can set button
  type once without scoping to a variant class. Package defaults stay
  byte-identical.

- **`heading-section` type role for marketing section intros**
  (icvoss/django-brickwork#643). Marketing section intro headings
  (feature-grid, pricing table, CTA, FAQ, feature list/rows, single-plan,
  FAQ columns, testimonial grid, stat band/cards, listing, and comparison
  table) now read `--bw-text-heading-section-*`. The page-header title stays
  on `heading-xl`. Defaults duplicate `heading-xl`'s scale references, so
  package-default renders stay visually identical while a brand can size
  section intros and page titles independently.

- **Hero decoration slot** (icvoss/django-brickwork#645). `_hero.html`
  gains a semver-public `decoration` named block and optional safe-HTML
  `decoration` context for a watermark or stamp behind the copy on the
  ordinary surface (`aria-hidden`, pointer-events none). Absent content
  stays byte-identical. Tunable via `--bw-component-hero-decoration-opacity`
  (default 0.16), `--bw-component-hero-decoration-inset`, and
  `--bw-component-hero-decoration-size`. Composes with every
  `media_placement`; does not require media-behind and is not product-shot
  chrome (#571).

- **Feature grid bordered variant** (icvoss/django-brickwork#646).
  `_feature_grid.html` accepts `variant="bordered"` for the shared-rule
  marketing grid: 1px gap over the border colour, a strong outer border,
  cells on surface with no per-card radius or shadow. The default
  (omitted, or the honestly-named `cards`) stays the gapped raised cards
  and is byte-identical to before this option existed.

- **Marketing directory section** (icvoss/django-brickwork#647). New
  `_directory.html` structural include: an ordered index of entries with an
  optional numeral, icon or logo, linked title, description, and meta column
  (version, status, install command). Empty items render the intro alone, or
  nothing when that too is empty. Copy-paste example:
  `examples/sections/directory/numbered.html`.

- **Button elevation and hover-lift seams** (icvoss/django-brickwork#649).
  `--bw-component-button-elevation` (default `var(--bw-elevation-1)`),
  `--bw-component-button-elevation-hover` (default the resting button
  elevation), and `--bw-component-button-hover-translate` (default `0`) let
  a brand set button shadow and optional hover lift once on the ladder
  without moving card or panel elevation. Primary, secondary, and danger
  non-disabled states read the tokens; package defaults stay
  byte-identical. Hover translate is suppressed under
  `prefers-reduced-motion: reduce`.

- **Hero eyebrow marker** (icvoss/django-brickwork#659). `_hero.html`
  gains `eyebrow_marker` (`none` default | `rule`). `rule` emits
  `bw-hero__eyebrow--rule` and draws a leading accent dash via `::before`,
  tuned by `--bw-component-hero-eyebrow-marker-inline-size` (2.4rem),
  `--bw-component-hero-eyebrow-marker-block-size` (2px), and
  `--bw-component-hero-eyebrow-marker-color` (own token, default accent,
  not `currentColor`). Omitted/`none` stays byte-identical. Composes with
  `media_placement` and the decoration slot (#645).

- **Marketing section shell / inner rail**
  (icvoss/django-brickwork#667, ADR-057 Phase A). Package default for a
  marketing band: `.bw-section` (full-bleed capable outer) and
  `.bw-section__inner` (marketing measure + page gutter), with
  `.bw-section--bleed` / `.bw-section--tint` for ADR-057 §1a `width` /
  `band`. Bleed escape is shared with `.bw-cta--bleed` and `.bw-cta-bleed`
  so the axis is not CTA-only. Legacy `.bw-marketing__content > *` rail
  remains for unmigrated roots; section rhythm is unchanged. Proving
  migrations: `_feature_grid.html`, `_cta_bleed.html`. See
  `brickwork_marketing/components/_section.html` and INTEGRATION §13.

### Changed

- **Teeth-checking must cover matched-the-wrong-thing, not only matched-nothing**
  (icvoss/django-brickwork#286). `CONTRIBUTING.md` records the rule: a guard
  must assert it matched the element whose property is asserted, and a
  teeth-check must keep the locator matching while violating the property.
  `tests/_encoding_contract.py` is the worked example; do not reimplement it.

- **Chart tooltip swatch suppression documented** (icvoss/django-brickwork#301).
  A conforming chart adapter suppresses the engine tooltip series swatch
  (`displayColors: false` / `tooltip.marker.show: false` / custom formatter
  omitting the marker); series-against-tooltip-bg is resolved by that
  suppression per umbrella ADR-082, not by re-solving the palette. Stated in
  `docs/DESIGN.md`. No adapter module ships in this change.

- **Icon registry trust boundary documented** (icvoss/django-brickwork#350).
  `register_icons` stores artwork verbatim and callers own what they register
  (same shape as `mark_safe`); the package does not validate SVG. Stated in
  the `register_icons` docstring, `docs/INTEGRATION.md`, and the icon module
  surface so the boundary is a ruling rather than an undocumented comment.

- **Constrain-pattern sites fold into `{% bw_attr ... allow= %}`**
  (icvoss/django-brickwork#390, ADR-097). `_empty_state` emits `data-variant`
  through the seam (the ADR's own example); `_disclosure` and include-path
  `_alert` emit their closed-vocab class modifiers via `allow=` with an
  author-literal `prefix=`. Unrecognised values omit the attribute rather
  than falling back to a guessed default. Partial-value class modifiers that
  share one `class` attribute with other axes (`_stat`/`_stat_comparison`
  size, `_scorecard` span, `_chart_card` legend_position, `_empty_state`
  size/surface, and similar) stay on the shipped author-literal if/elif
  class-composition pattern. #390 stays open for the derived classifier gate,
  flatatt, style-context, and the `{% extends %}` group.

### Fixed

- **POSITIONING.md overridable-token prose is gated with the Tokens table**
  (icvoss/django-brickwork#295). The Brickwork Theme sentence and the section 6
  Tokens note both assert the same count from `token-manifest.json`, so the
  two statements can no longer disagree unnoticed.

- **Seam grammar gate is AST-based, and `bw_data_attrs` value escaping is
  pinned** (icvoss/django-brickwork#310). The single-definition check walks
  package Python for `re.compile` / `re.match` / `re.fullmatch` / `re.search`
  whose pattern literal carries the `data-[a-z]` seam grammar, so a rename,
  parenthesised compile, inline match, or copy outside templatetags fails the
  suite, while the same text in a comment does not. `bw_data_attrs` now has
  the same value-channel escape coverage as `_rendered_attrs` (quote-close
  SafeString, `__html__` breakout, non-string and lazy translation).

- **Playwright fails immediately when this worktree has no `node_modules`**
  (icvoss/django-brickwork#336). Config asserts `node_modules/alpinejs` exists
  and tells you to run `npm ci` here, instead of 100+ uniform 30s Alpine
  timeouts after `npx` resolved a parent checkout's runner. `CONTRIBUTING.md`
  documents `npm ci` beside the Python editable install for worktree setup.

- **Colour-encoded redeeming labels are gated under a real CSS cascade**
  (icvoss/django-brickwork#342). Playwright now asserts gauge, ranked-list,
  sparkline and progress (`show_value`) labels are displayed and visible in
  the shipped a11y fixtures, closing the stylesheet `display:none` blind
  spot the Python encoding-contract helpers cannot see.

- **Document per-worktree virtualenvs and confirm `brickwork.__file__`**
  (icvoss/django-brickwork#354). A shared primary-checkout `.venv` can point an
  editable install at another worktree, so local probes silently test the wrong
  branch. `CONTRIBUTING.md` records the convention and the import-path check;
  a suite guard fails when an editable import resolves outside this tree and
  skips for installed-wheel (publish-gate) runs.

- **Vertical `bw_nav` labels ellipsis again** (icvoss/django-brickwork#623).
  `.bw-nav__link` now sets `inline-size: 100%` and `min-inline-size: 0` so
  `.bw-nav__label`'s existing `text-overflow: ellipsis` can engage in a narrow
  rail (docs shell long titles). Horizontal topbar and
  `orientation="horizontal"` bands reset to content-sized `inline-size: auto`.

- **Docs shell page width no longer jumps between pages**
  (icvoss/django-brickwork#668). `.bw-docs` now sets `inline-size: 100%`
  beside its existing measure and `margin-inline: auto` rules, so under the
  column flex parent it stretches to the content measure instead of sizing
  fit-content from the longest line. Navigating between a short package page
  and a long docs article keeps the rail and article at the same offset.

- **Docs shell rail scrolls, is token-width, and can wrap labels**
  (icvoss/django-brickwork#671). At the lg breakpoint the sticky
  `.bw-docs-layout__nav` caps at `calc(100dvh - 2 * var(--bw-space-6))` with
  `overflow-y: auto` and `scrollbar-gutter: stable`, so a long rail stays
  reachable while stuck. The rail column reads
  `--bw-component-docs-nav-inline-size` (default `16rem`) instead of a
  literal. `{% bw_nav %}` gains a closed `labels` option (`truncate` default,
  `wrap` for multi-line titles); docs examples and fixtures use `wrap`, the
  app sidebar stays truncated by default.

## [3.34.0] - 2026-09-17

Minor: **viable primitives and cheap options** land on a complete required
INTERFACE-SYSTEM archetype matrix. Additive only: new components and options,
plus the archetype-burn examples that completed Docs/Editorial/Data-heavy/
Marketing/Transactional 7/7 and Product 15. No breaking change intended for
existing consumers. Explicitly deferred: `timeline` / `saved_views` (ADR-092),
Wave 5 command surfaces (`command_palette`, `notification_list`, `popover`,
`newsletter_band`), and the date picker *engine* (BR-BW-INPUT-004; chrome
ships).

### Added

- **Hero `media_placement="above"`** (icvoss/django-brickwork#201). Completes
  the ADR-057 §1a closed set (`beside` | `behind` | `above` | `below`). Emits
  `bw-hero--media-above` and stacks media visually above the copy; document
  and tab order stay copy-then-media (CSS-only). Default remains `below`, so
  existing callers are byte-identical.
- **`{% bw_theme_switch %}` consumer `data=` passthrough**
  (icvoss/django-brickwork#253). The tag accepts an optional `data=` mapping
  of consumer-owned `data-*` attributes and emits them on the control root
  via the same `bw_data_attrs` seam `bw_ranked_list` / `bw_stat` / `bw_gauge`
  already use (ADR-083). Package `data-bw-*` names stay reserved and raise.
  An optional stable `id=` (id-safe token, letter-led) replaces the
  uuid-derived instance id when supplied, so consumer tests and composition
  CSS can address a specific instance without depending on package-internal
  classes alone. Open `class=` passthrough remains undecided package-wide
  (#280) and is deliberately not offered here. Compact drawer composition
  (sibling-not-descendant fieldsets so options can be shown directly inside
  an already-open container) is deferred; the compact layout still nests
  options inside `<details>`.
- **Marketing campaign archetype** (icvoss/django-brickwork#400).
  `examples/marketing/campaign.html` is a time-bound offer landing on the
  marketing shell: deadline eyebrow, inclusion checklist, urgency stats, FAQ
  and closing bleed CTA. Distinct from the evergreen `marketing/landing.html`
  stack (no logo cloud, no alternating feature rows).
- **Marketing contact archetype** (icvoss/django-brickwork#402).
  `examples/marketing/contact.html` is a public enquiry page with
  `{% bw_form %}` and explicit `contact_state` branches: ready (empty form),
  invalid, loading, error, success and temporarily closed empty.
- **Marketing conversion-flow archetype** (icvoss/django-brickwork#403).
  `examples/marketing/conversion.html` is a public multi-step lead-capture
  journey (demo request) on the marketing shell: stepper, step form via
  `{% bw_form %}`, and confirmation status. Completes Marketing and public
  web at 7 of 7 required INTERFACE-SYSTEM archetypes alongside campaign and
  contact.
- Product search archetype (`examples/app/search.html`, closes #404): app-shell
  search page with topbar `{% bw_search %}`, family-neutral result cards, and
  ready / empty_query / empty_results / error / loading `results_state`
  branches. Distinct from `docs/search-results.html`.
- Product activity archetype (`examples/app/activity.html`, closes #405): feed
  of product events composed from `{% bw_badge %}`, `_list_item.html`,
  `_empty_state.html` and `{% bw_alert %}`, with ready / empty / error /
  loading `activity_state` branches. Distinct from `ops/audit-trail.html` and
  from the dashboard's recent-activity band.
- **Data-heavy operations data-empty/error archetype**
  (`examples/ops/data-empty-error.html`, icvoss/django-brickwork#407). Completes
  the family at 7 of 7: ready, empty, error and loading branches for an export
  jobs ledger on the app shell, composing `_empty_state.html`, `bw_alert` and
  the data-table loading skeleton without inventing markup.
- Transactional enrolment archetype (`examples/auth/enrolment.html`, closes
  #422): multi-step guided signup with stepper, form, and ready / empty /
  error `enrolment_state` branches. Distinct from `signup.html`. Uses the
  centred shell; family stays `auth/`.
- Transactional checkout archetype (`examples/auth/checkout.html`, closes
  #423): basket / delivery / pay stepper, order-summary definition table,
  delivery form, and ready / empty / error `checkout_state` branches. Uses
  the centred shell; family stays `auth/`.
- Transactional review archetype (`examples/auth/review.html`, closes #424):
  review-before-submit with definition-table facts, submit POST, and ready /
  empty / error `review_state` branches. Distinct from `app/confirm.html`.
  Uses the centred shell; family stays `auth/`.
- Transactional confirmation archetype (`examples/auth/confirmation.html`,
  closes #425): post-submit success with reference facts and ready / empty /
  error `confirmation_state` branches. Distinct from `app/confirm.html`
  (destructive pre-action) and from `auth/receipt.html`. Uses the centred
  shell; family stays `auth/`.
- Transactional receipt archetype (`examples/auth/receipt.html`, closes
  #426): durable payment and line-item definition table with ready / empty /
  error `receipt_state` branches. Uses the centred shell; family stays
  `auth/`.
- Transactional status-tracking archetype
  (`examples/auth/status-tracking.html`, closes #427): order/request status
  with stepper, current-step facts, timeline, and ready / empty / error
  `tracking_state` branches. Distinct from `app/status-tracker.html` (visit
  flow). Uses the centred shell; family stays `auth/`.
- **`bw_ranked_list` optional truncation caption** (icvoss/django-brickwork#604).
  Pass `caption=` for a top-N / truncation note below the list (for example
  "Showing the top 10"). Empty or omitted renders nothing.
- **`bw_ranked_list` optional secondary numeric column** (icvoss/django-brickwork#605).
  Each row may supply `secondary` (or alias `secondary_value`), an
  already-formatted figure independent of bar `amount` geometry. When any
  row supplies it, `secondary_caption=` is required: an unlabelled secondary
  figure is a render-time `TemplateSyntaxError`.
- **`bw_ranked_list` optional secondary text under the label**
  (icvoss/django-brickwork#606). Each row may supply `secondary_text` (or
  alias `description`), plain already-formatted text rendered under the row
  label. Omitted keeps the single-line label.
- `input_group` (`components/_input_group.html`, closes #624): prefix and/or
  suffix addons (text or registry icon) around a form-field control slot.
  Include with a pre-rendered `field` SafeString, or extend and fill
  `{% block field %}`. No closed appearance axes; addons are content.
  Wired into `examples/app/form.html` on the amount field (£ prefix).
- `article_meta` editorial byline / meta row
  (`brickwork/components/_article_meta.html`, closes #625): author name with
  optional profile link, optional avatar (initials or image), publication
  `<time>` plus reading time, and optional topic tags. Lean include with no
  shared appearance axis; avatar is fixed at `size="sm"` for byline scale.
  The editorial article archetype now composes it.
- First-class `comparison_table` component
  (`brickwork/components/_comparison_table.html`, closes #626): plan-by-
  capability matrix promoted from the marketing pricing comparison, with an
  optional `highlighted` column (0-based index or plan name) that emits
  `.bw-comparison-table__col--highlighted` plus visually-hidden label text.
  Marketing `_pricing_comparison.html` remains a thin compat wrapper; CSS
  moves to `.bw-comparison-table*` with `.bw-pricing-comparison*` aliases.
- Docs on-this-page table of contents
  (`{% bw_toc %}` / `_toc.html`, closes #627): labelled `.bw-docs-toc`
  landmark over a consumer-authored `items` list (optional one-level
  `children` as `__sub` entries), optional `active` href or id with
  `aria-current="location"`, optional `heading` / `heading_id`. Prefer the
  tag for validation; the template also accepts a bare include. ADR-091's
  declined TOC *region* still stands (the package does not generate heading
  trees). Nested prose lists remain the section-contents archetype's body
  outline; articles and editorial pages adopt the component.
- Date picker chrome (`_date_picker_chrome.html`, closes #628): labelled
  field shell, optional range pair layout, trigger button chrome, and a
  popover panel shell with named `fields` / `panel` blocks for consumer
  engine content. No calendar engine and no `bw_date_picker` Alpine
  behaviour (BR-BW-INPUT-004 still holds for the engine). POSITIONING now
  distinguishes the declined engine from the shipped substrate chrome.

### Changed

- **Beautiful-defaults Phase 5 / beat E long-tail closed.** `docs/APPEARANCE.md`
  now lists every catalogue component and shell with an Adopted or explicit
  N/A disposition (defaults authored, keep lean, compose, local, or deferred
  P1/P2). Beat programme closed (icvoss/django-brickwork#540). Phase 4 P1
  leftovers other than ADR-092-scoped `timeline` / `saved_views` shipped in
  this minor under the 2026-09-17 demand ruling. Phase 6 P2 command surfaces
  stay deferred. Regression: `tests/test_appearance_phase5.py`.
- **INTERFACE-SYSTEM current state.** Required archetype matrix complete
  (Docs/Editorial/Data-heavy/Marketing/Transactional 7/7; Product 15). This
  minor lands the viable primitives pack on that foundation.
- Public lead claim is now **One interface system for the Django surfaces you
  ship.** (greenfield review, #614). Prior leads "Beautiful interfaces for
  anything" and "Building blocks for beautiful apps and websites" are retired
  as public H1s. POSITIONING, README and QUICKSTART updated; INTERFACE-SYSTEM
  current-state shipping matrix corrected for Documentation and Editorial 7/7.

## [3.33.0] - 2026-09-15

Minor: **Brickwork Theme** product surface (L1 to L4) lands for consumers:
PROFILE ladder, level checker, L3/L4 specimen, Vite/Tailwind projection recipe,
kit token-compliance gate, and honest public L3/L4 claims. Also ships marketing
portrait/bio bands and slide-over region recipes. No breaking change for
existing consumers; beauty of kit defaults remains VISUAL-BAR / beat F.2.

### Added

- Brand-pack Phase B skeletons for Brickwork Theme levels: northline, harbour,
  and folio each declare **L2** in `PROFILE.md`; fictional
  `northline-material` (**L3**) and `northline-dense` (**L4**) torture packs
  demonstrate material and rhythm axes. Agent briefs point at `docs/THEME.md`.
- Brickwork Theme Phase C helpers (`brickwork.services.theme_profile`,
  re-exported from `brickwork.services.tokens`): `infer_theme_level`,
  `check_theme_level`, `recommended_tokens_for_level`, and kit-owned reporting.
  A colours-only map claiming L3 fails the checker. `render_brand_css` already
  accepts L2 to L4 overridable values; unknown names still raise
  `BrandValidationError` (icvoss/django-brickwork#598).
- `{% bw_token_specimen level="L3" %}` / `L4` renders recommended theme tokens
  with live radius, elevation, type, and spacing samples; THEME.md documents
  required shell/card/form/marketing preview surfaces
  (`docs/examples/theming/`) (icvoss/django-brickwork#599).
- `manage.py sync_brickwork_projection` and INTEGRATION.md §1.3 Vite/Tailwind
  recipe vendor `tailwind-theme.css` without site-packages hand copies
  (`docs/examples/vite-tailwind/`) (icvoss/django-brickwork#601).
- **`_portrait.html` and `_bio.html`** (icvoss/django-brickwork#116). Marketing-kit
  person presentation: a constrained 3:4 portrait band with name, role, body,
  optional CTAs and `align="start"|"end"`, plus a compact article-foot bio strip
  with an optional profile link. Distinct from `_testimonial.html` and from the
  Editorial author archetype.
- Slide-over gains the same closed `header_recipe` / `footer_recipe` options as
  modal (`plain`, `muted`, `bordered` / `plain`, `muted`, `actions`), closing the
  Beat Phase E overlay-grammar gap on icvoss/django-brickwork#540.

### Changed

- Kit token-compliance for Brickwork Theme L3: audit of high-traffic chrome,
  northline-material overlay radius/elevation steps, and a measured-style gate
  that card/modal/button follow the L3 torture pack on a white canvas
  (`docs/audits/2026-09-15-theme-phase-e-token-compliance.md`)
  (icvoss/django-brickwork#600).
- Public L3/L4 Brickwork Theme claims are allowed after Phase E
  token-compliance: POSITIONING and README cite THEME.md levels and state that
  authored axes move kit chrome without claiming beauty (beat F.2 remains
  separate).

## [3.32.0] - 2026-09-15

Minor: Documentation family completes at 7 of 7, Editorial and publishing
completes at 7 of 7, and the TYP-022 chrome-floor gate lands. No breaking
change for existing consumers; new example pages and one new gate only.

### Added

- Documentation API reference archetype (`examples/docs/api-reference.html`,
  closes #410): one HTTP operation composed on the docs shell with method
  badge + path signature, parameter and status tables, copyable request and
  response code panels, editorial callouts, and deliberate `reference_state`
  branches for ready / empty / error. Pure composition; no bespoke CSS or
  new endpoint component.
- Documentation search-results archetype (`examples/docs/search-results.html`,
  closes #411): the surface downstream of `{% bw_search %}`, with query echo,
  family-neutral result cards, and distinct empty_query / empty_results /
  error / ready `results_state` branches (#261 asks 1 and 3).
- Documentation navigation archetype (`examples/docs/navigation.html`,
  closes #412): proves the two docs nav seams together, a horizontal section
  switcher (`{% bw_nav orientation="horizontal" %}`, #430) in the site header
  and a hierarchical vertical rail, with ready / empty / error
  `navigation_state` branches.
- Documentation table of contents archetype (`examples/docs/toc.html`,
  closes #413): a section outline page on the docs shell with hierarchical
  prose lists, ready / empty / error `toc_state` branches, and an explicit
  primitive decision that no new TOC component is required (nested lists and
  the existing `.bw-docs-toc` on-this-page treatment already cover the jobs).
- Documentation versioned-content archetype (`examples/docs/versioned-content.html`,
  closes #414): version switcher in `docs_header`, out-of-date `bw_alert` banner,
  since/deprecated `bw_badge` annotations, and ready / outdated / empty / error
  `version_state` branches. Completes the Documentation family (7 of 7).
- `{% bw_version_switch %}`: docs chrome control with current-version trigger,
  `aria-current` on the viewed release, and optional latest/deprecated status
  text (not a dressed-up dropdown; ADR-091 still declines a package-owned
  version region).
- Editorial article archetype (`examples/editorial/article.html`, closes #415):
  first page in the Editorial and publishing family. Byline (avatar + author +
  date + reading time), category badge, captioned figure, on-this-page TOC,
  sibling rail, pager, and ready / empty / error `article_state` branches.
  Extends the docs shell honestly (same article-then-rail seams); family comes
  from the `editorial/` examples directory, not a parallel shell.
- Catalogue family mapping for `editorial/` to "Editorial and publishing".
- Editorial author archetype (`examples/editorial/author.html`, closes #416):
  profile with large avatar, role, bio, published-piece cards, category rail,
  and ready / empty / error `author_state` branches. Empty keeps the profile
  and swaps the list for `_empty_state.html`; error drops the invented profile
  for a danger alert. Reuses the docs shell; family stays `editorial/`.
- Editorial category archetype (`examples/editorial/category.html`, closes
  #417): one-category listing with badge, description, published-piece cards,
  sibling-category rail, and ready / empty / error `category_state` branches.
  Empty keeps the category header and swaps the list for `_empty_state.html`.
  Reuses the docs shell; family stays `editorial/`.
- Editorial archive archetype (`examples/editorial/archive.html`, closes
  #418): chronological month bands with dated article cards, year jump rail,
  and ready / empty / error `archive_state` branches. Reuses the docs shell;
  family stays `editorial/`.
- Editorial series archetype (`examples/editorial/series.html`, closes #419):
  ordered part cards with ready/upcoming status, in-series rail, and ready /
  empty / error `series_state` branches. Distinct from category (topic) and
  archive (chronology). Reuses the docs shell; family stays `editorial/`.
- Editorial related-content archetype (`examples/editorial/related.html`,
  closes #420): full continue-reading page with grouped cards (same
  category, same author, further reading), group jump rail, and ready /
  empty / error `related_state` branches. Distinct from the article sibling
  rail preview. Reuses the docs shell; family stays `editorial/`.
- Editorial reading-progress archetype (`examples/editorial/reading-progress.html`,
  closes #421): proves scroll glue over `_progress.html` (decorative
  `aria-hidden` bar, consumer script writing `--bw-progress-value`), with
  ready / empty / error `progress_state` branches. Not a new component
  (ruling from #260). Reuses the docs shell; family stays `editorial/`.
  Completes the Editorial and publishing family (7 of 7).
- TYP-022 chrome-floor gate (`tests/test_typ022_chrome_floor.py`, closes #581):
  every shipped `2xs` / overline-size `font-size` site must sit on the chrome
  allowlist; content type-role tokens and button / field help / field error /
  data-table cell / prose body declarations must not resolve there.

### Fixed

- Docs shell phone jump link now uses `docs_nav_label` (same string as the rail
  summary and landmark) instead of a hardcoded "Documentation menu", so a
  renamed rail stays honest below the layout breakpoint.
- Docs shell themed bare-link ink now covers `docs_header` and the docs rail as
  well as `docs_footer`, so a byline author link outside `.bw-prose` does not
  fall back to UA blue on dark (2.12:1 axe failure found by #415).

## [3.31.0] - 2026-09-15

Minor: `bw_nav` orientation, flat disabled colour tokens, and honesty for the
typography floor and chart retint guarantee. Disabled controls change
visually on upgrade (muted flat chip instead of a 50 percent fade).

### Added

- **`{% bw_nav orientation= %}`** (icvoss/django-brickwork#430, NAV-024).
  App-shell `bw_nav` accepts `orientation="vertical"` (default) or
  `"horizontal"`. Horizontal marks the root list with
  `bw-nav__list--horizontal` and shares the topbar shell's wrapping-row /
  block-end active-marker chrome, so a consumer no longer styles
  package-private nav BEM for a horizontal band. Marketing header rows stay
  on `{% bw_nav_header %}`. Invalid values fall back to vertical.

### Changed

- **Typography floor is two-tier** (icvoss/django-brickwork#281, TYP-022).
  Content and legibility floor stays `--bw-font-size-xs` (~12px). Chrome
  text may use `--bw-font-size-2xs` (~11px) for overlines and micro-labels
  only (never body, interactive labels, form help/error, or table cells).
  `--bw-font-size-3xs` is deprecated with no package consumer; removal at
  the next major. Documented in `docs/DESIGN.md` and the wall.

- **Disabled controls use flat colour tokens, not opacity**
  (icvoss/django-brickwork#282, COL-018). Buttons, inputs, checkboxes,
  radios, toggles and pagination disabled states paint
  `--bw-color-action-disabled-{bg,text,border}` instead of
  `opacity: var(--bw-component-disabled-opacity)`. Opacity dimming failed
  contrast on most surfaces and could not be gated under brand overrides.
  `render_brand_css` now validates the disabled text/fill pair at 4.5:1.
  **Visual change on upgrade:** disabled controls no longer look like a
  50 percent fade of the enabled colours; they use the muted flat chip.
  `--bw-component-disabled-opacity` remains for non-colour dimming only.

- **Chart series retint guarantee is uniform chroma scaling only**
  (icvoss/django-brickwork#302). `docs/BRANDING.md` and the chart series
  contract tests now state that the ADR-082 envelope covers multiplying
  every series' chroma by the same factor (down to x0.7), not free
  per-token overrides of `--bw-color-chart-1` through `-chart-8`. Free
  overrides remain possible and remain outside the guarantee; an optional
  envelope warning stays deferred as #291.

## [3.30.0] - 2026-09-15

Minor: marketing proof stack for the flagship kit. New catalogue presentation
for brand tokens, a surface-guarded live-render frame, and a reusable proof
collage / page-as-proof section (ADR-108: finished homepage folds stay on the
consumer). No default chrome change for existing call sites.

### Added

- **`{% bw_token_specimen %}`** (icvoss/django-brickwork#268, THM-016). A
  catalogue-listed presentation of brand token values as a live specimen:
  token name, cascade swatch, light and dark panes side by side, and
  contrast-pair chips for load-bearing pairs that declare a floor. Defaults
  to the token-manifest load-bearing set; optional `tokens=` accepts a
  sequence of overridable `--bw-*` names. Resolved computed values and
  measured contrast ratios are progressive enhancement
  (`brickwork/js/token-specimen.js`); the no-JS floor keeps names, swatches,
  panes and floor annotations.

- **`_preview_frame.html`** (icvoss/django-brickwork#269, ILL-026). A
  catalogue-listed, surface-guarded container for presenting live-rendered
  UI as a visual object. Viewport fill is always `--bw-color-surface` so the
  frame cannot invalidate verified contrast; optional `scale="card"` for
  index-card thumbnails and `scrollable` for tall specimens. Distinct from
  decorative `.bw-product-chrome` marketing media chrome.

- **`_proof_collage.html`** (icvoss/django-brickwork#572). A marketing-kit
  section for kit collage or page-as-proof layouts. Each tile wraps live
  markup in `_preview_frame.html` so the surface guard holds. Reusable
  primitive only (ADR-108): finished homepage folds stay on the consumer.

## [3.29.0] - 2026-09-14

Minor: Phase B hygiene and proof wave, plus Phase C composed-href sealing.
New public tag `bw_query_href` for ADR-097-complete query links; behaviour
fixes across brand CSS, search attributes, sparkline bounds, and catalogue
honesty. No default chrome change for existing call sites.

### Added

- **No-JS reveal trap for static pipelines** (icvoss/django-brickwork#243). `docs/BRANDING.md` documents that components using pre-init hiding stay hidden when fixture generators or prerenderers strip scripts.

- **Merge-base branch scope guidance** (icvoss/django-brickwork#324). `CONTRIBUTING.md` explains when to diff from `git merge-base` instead of `origin/main..branch`.

- **Related-items composition documented** (icvoss/django-brickwork#456). `docs/INTEGRATION.md` describes the shipped `.bw-band-grid` + `a.bw-card` pattern for docs "see also" blocks.

- **`token_manifest` failure modes documented** (icvoss/django-brickwork#490). The module docstring names `FileNotFoundError`, `JSONDecodeError`, and `KeyError` for a missing or malformed manifest.

- **Additional failure modes documented** (icvoss/django-brickwork#492). `bw_ranked_list`, `bw_sparkline`, and `startsite` docstrings now state the exception classes callers see for the traced conditions.

### Changed

- **Load-bearing token counting reconciled** (icvoss/django-brickwork#246). `docs/BRANDING.md` now explains how its seven-token headline relates to the manifest's 10 load-bearing / 8 unconditional figures cited in `docs/POSITIONING.md`.

- **Documentation URL points at brickworkui.com** (icvoss/django-brickwork#255). `pyproject.toml` `[project.urls] Documentation` now matches the ratified public docs site.

- **href trust boundary documented** (icvoss/django-brickwork#274). Key href-bearing components, `NavItem`, and `docs/INTEGRATION.md` now state that brickwork does not validate URL schemes and callers must validate user-supplied URLs before passing them.

- **Honest RELEASING smoke-test section** (icvoss/django-brickwork#278). Documents the mypy job and `tests/test_consumer_smoke.py` leg CI actually runs, rather than ADR-027's separate wheel-install job this repo does not have.

- **Reciprocal venv ignore comments** (icvoss/django-brickwork#346). `.gitignore` and `eslint.config.mjs` now cross-reference each other so the two lists stay visibly coupled.

### Fixed

- **`_feature_grid` columns closed set** (icvoss/django-brickwork#203). Only `2`, `3`, and `4` reach the modifier class; any other value falls back to `3`.

- **Empty marketing footer collapses** (icvoss/django-brickwork#267). When both `marketing_footer` and `footer_legal` are unfilled, the footer landmark is hidden with the same `:empty` / `:has()` treatment the header brand slots use.

- **Encoding-contract helper regex defects** (icvoss/django-brickwork#303). Ordered-list, progress-element and aria-value* checks now share the module's class and attribute-name machinery, closing false passes and false failures without waiting for the deferred parser rewrite.

- **`bw_sparkline` point cap** (icvoss/django-brickwork#333). The tag raises `TemplateSyntaxError` when more than 400 points are supplied, rather than rendering a six-figure path string.

- **Per-instance `var()` hook allowlist** (icvoss/django-brickwork#340). Frontend CSS token drift tests now exempt fallback references only when the name is on an explicit per-instance hook list, so a typo cannot hide behind a comma.

- **`package.json` fixture scripts call `python3`** (icvoss/django-brickwork#345). npm runs scripts through `sh`, which does not see a `python` shell alias.

- **`{% bw_search %}` attribute escaping** (icvoss/django-brickwork#358). Scope and input values now render through `{% bw_attr %}`, so a consumer-supplied `SafeString` cannot break out of attribute position.

- **`_data_table.html` scroll focus** (icvoss/django-brickwork#368). The table wrapper now carries `tabindex="0"` to match the documented keyboard contract, and the prose CSS comment no longer claims a contract the component lacked.

- **Removed false `force_escape` claims** (icvoss/django-brickwork#379). `_stat_comparison.html` now documents the closed-vocabulary `size` seam accurately; no template in the package uses `|force_escape`.

- **Sparkline catalogue `consumption`** (icvoss/django-brickwork#381). The catalogue manifest generator now treats `@register.simple_tag` renderers that call `render_to_string()` as tag-consumed, so `_sparkline.html` records `consumption: "tag"`.

- **`.bw-prose blockquote cite` styling** (icvoss/django-brickwork#455). Quotations with a `<cite>` source now render the attribution in caption voice beneath the quote.

- **`render_brand_css` accepts non-colour overridable tokens** (icvoss/django-brickwork#473). Value validation now routes `--bw-color-*` through the colour allowlist and every other overridable name through a general CSS value check (dimensions, font stacks, transitions, data URLs, and so on). Hostile injection characters are still rejected on every path.

- **Sort and pagination hrefs go through `bw_query_href` then `bw_attr`**
  (icvoss/django-brickwork#481). Composed `?sort=` / `?page=` links are built
  as one value in Python and emitted as a complete attribute, matching
  ADR-097. Composed row ids were already sealed in 3.28.0; partial-value class
  modifiers remain closed `if`/`elif` vocabularies rather than raw
  interpolations.

## [3.28.0] - 2026-09-14

Minor: LTS-candidate hardening. Closes the accepted single-phase backlog,
documents the htmx 422 responseHandling opt-in, and seals data-table
composed id/for breakouts. Default sticky chrome and existing call sites
are unchanged unless they relied on unconstrained class interpolation.
Composed sort/pagination hrefs remain on #481.

### Added

- **Docs shell rail label is consumer-nameable** (icvoss/django-brickwork#485).
  Pass context `docs_nav_label` to rename the summary and the nav
  `aria-label` together; default remains "Documentation".

### Changed

- **INTEGRATION.md documents the htmx 2 `responseHandling` opt-in for 422**
  (icvoss/django-brickwork#567). Section 4 carries the boot snippet; section 6
  no longer implies htmx 2 alone swaps 422 bodies.

### Fixed

- **Data-table composed `id`/`for` attributes go through `bw_attr`**
  (icvoss/django-brickwork#363, #481). `row.id` and `table_id` can no longer
  break out of the select-all or per-row checkbox identity attributes.
  Closed-vocabulary class modifiers on card, stat, chart-card, stepper and
  alert/disclosure also use literal constrain. Composed sort/pagination
  hrefs remain tracked on #481.

- **Alert and disclosure `variant` no longer interpolate into the class
  attribute** (icvoss/django-brickwork#476). Include-path renders now match
  author-written literals the same way `_empty_state` does after #391; the
  `bw_alert` tag raise stays for authoring feedback.

- **Compact `bw_theme_switch` panel scrolls on short viewports**
  (icvoss/django-brickwork#484). `.bw-theme-switch__panel` now caps
  `max-block-size` to the dynamic viewport and uses `overflow-y: auto`, so
  options under a sticky host stay reachable.

## [3.27.0] - 2026-09-14

Minor: opt-in marketing header overlay mode for full-bleed heroes (ADR-105).
Default sticky solid header is unchanged; consumers must opt in.

### Added

- **Marketing header overlay mode** (icvoss/django-brickwork#565, ADR-105).
  Opt in with `{% block marketing_header_modifiers %}bw-marketing-header--overlay{% endblock %}`.
  Package CSS fixes the header over the first content band and clears that
  child's top padding. Vanilla PE script (`brickwork/js/marketing-overlay.js`)
  sets `data-bw-overlay-ready`, `data-bw-scrolled`, and `data-bw-nav-context`
  (`light`|`dark`) from marked bands. No-JS floor stays opaque and readable.
  Default sticky solid header is unchanged. Spec: BR-BW-MKT-006.

## [3.26.1] - 2026-09-14

Patch: feature-row media containment for full-page specimens, plus the Beat F.4
claim-cite docs that landed after 3.26.0.

### Changed

- **Beat F.4 claim cite.** POSITIONING and README may now state prefer-where-
  evidenced beat language with a cite to
  `docs/audits/2026-09-14-beat-win-scorecard-s5s7.md` (6/8 lead or tie). Meet-
  bar PASS cite is retained. Honesty held: S5 remains Lose; S3 remains N/S;
  no soft-pass.

### Fixed

- **Feature-row media no longer expands the page** when a consumer embeds a
  wide full-page specimen. `.bw-feature-row` and its copy/media cells now set
  `min-inline-size: 0`, and media scrolls internally (`overflow: auto`), so
  mobile sideways-scroll gates stay honest (brickworkui.com sell-pass a11y).

## [3.26.0] - 2026-09-14

**Beat Phase F craft and win scorecard.** Brand-torture harness (F.1), S2/S4/S5/S7
fixture craft, and independent F.2 win scorecard **PASS** at 6/8 lead or tie vs
Tailwind Plus on package-default CSS
([audits/2026-09-14-beat-win-scorecard-s5s7.md](docs/audits/2026-09-14-beat-win-scorecard-s5s7.md)).
S5 remains Lose; S3 remains N/S. Proof-site (F.3) and claim cite (F.4) stay
separate steps.

### Added

- **Visual-bar brand torture harness (Beat F.1)**
  (icvoss/django-brickwork#545). Adds fictional `harbour` and `folio` brand-pack
  skeletons beside `northline`, and extends the visual-bar fixture generator and
  capture script for three packs, `VISUAL_BAR_DENSITY` (`comfortable` /
  `compact`), and optional `VISUAL_BAR_SURFACES` filtering. npm scripts cover
  harbour and folio fixtures and capture.

### Changed

- **Beat craft for Lose surfaces (S2/S4)** (icvoss/django-brickwork#558).
  `app/detail.html` fixture now uses invoice line items and richer facts, and
  `app/dashboard.html` adds a server-rendered trend chart card, ranked top
  accounts, and an activity table beside them. Package-default stills under
  `docs/audits/_stills/2026-09-14-beat-craft-lose/`.

- **Beat S5 marketing landing craft.** Package-default `marketing/landing.html`
  now leads with layered product chrome in the beside hero, adds feature rows
  with framed media, a mid-page CTA split, a three-quote grid, and an inverse
  CTA bleed. New `.bw-product-chrome` / `.bw-product-chrome-stack` tokens-only
  pattern for media depth. `startsite` landing context emits the section stack
  so copied templates render depth bands.

- **Beat S7 docs article craft.** `examples/docs/article.html` now puts
  `{% bw_search %}` in the docs site header, an authored "On this page" TOC
  (`.bw-docs-toc`), dual warning and info callouts, and copyable code panels
  with richer fixtures. Shell CSS adds header search flex and the TOC
  composition pattern; code panel headers gain a surface fill.

## [3.25.0] - 2026-09-13

**Journey contracts for beat Phase D.** Five copyable examples prove form
422, modal root, OOB toast, list + filter, and marketing CTA without inventing
hx-/Alpine beyond the documented Alpine start.

### Added

- **Beat Phase D journey contracts** (icvoss/django-brickwork#544). Five
  copyable journeys now ship under `src/brickwork/examples/` and are indexed
  from `docs/INTEGRATION.md` and the examples README: form validate
  (`app/form.html` shared `{% partialdef %}` + 422 path), modal
  (`sections/modal/confirm.html` for `#bw-modal-root`), toast (`app/toast.html`
  OOB into `#bw-toast-region`), list + filter (`app/list.html` clear path and
  phone stack), and marketing CTA (`sections/cta/centred-band.html` dual CTA
  with brand-token recolour). No new hx-/Alpine contracts beyond the
  documented Alpine start.

## [3.24.0] - 2026-09-13

**Variant depth for beat Phase C.** Marketing and app winner families each
expose at least three callable package compositions (closed options or
first-class includes), so finished layouts are not trapped in example files.

### Added

- **Beat Phase C variant depth** (icvoss/django-brickwork#543): each winner
  family ships at least three callable package compositions. Marketing gains
  first-class `_feature_rows`, `_feature_list`, `_cta_split`, `_cta_bleed`
  and `_pricing_comparison` includes (section examples now call them). App
  surfaces gain closed `surface` / `density` / modal `header_recipe` and
  `footer_recipe` options. Documented in `docs/APPEARANCE.md`.

## [3.23.0] - 2026-09-13

**P0 primitives for beat Phase B.** Divider, avatar (+ group), chip, button
group, callout, list item, and marketing footer groups ship as callable
includes with closed options, so lists, toolbars and footers stop needing
site-owned chrome.

### Added

- **Beat Phase B P0 primitives** (icvoss/django-brickwork#542): callable
  includes for `divider`, `avatar` (+ `bw_avatar_group`), `chip`,
  `button_group`, `callout`, `list_item`, and marketing
  `_marketing_footer_groups`. Closed options validate via `{% bw_options %}`
  (shared `tone` / `spacing` / `shape`, plus per-component `variant` sets).
  Callout stays editorial (no `role="alert"` / `aria-live`). Chip shares the
  badge intent tint grammar and does not change `_tag_input` chips. Landing,
  pricing, about and comparison examples compose the footer-groups include.

## [3.22.0] - 2026-09-13

**Raised package defaults on white canvas for beat Phase A.** Marketing
sections, app chrome and overlays pick up the same fg-mix edge and soft
ambient under elevation that cards gained in 3.21.0, so zero-kwargs stills
read finished without brand packs or site CSS.

**Behaviour changes for existing consumers.** Light-theme resting edges and
shadows are slightly stronger on the touched surfaces (feature cards,
testimonials, pricing tiers, tinted CTA and stat bands, filter bars, data
tables, empty states, stats, modal/slide-over/dropdown/toast panels, and
light shell chrome). Dark theme elevation is unchanged (plain ramp).

### Changed

- **App and overlay defaults read on a white canvas without kwargs**
  (icvoss/django-brickwork#541). Filter bar, bulk-actions bar, stat tiles,
  data-table wrap and the default empty state pick up the same fg-mix
  hairline and soft ambient under elevation that zero-kwargs cards use;
  empty-state `--size-sm` stays unframed for nested use. Page header gains
  flex layout craft for title and actions. Modal, slide-over, dropdown and
  toast panels take fg-mix edges; open overlays keep their elevation ladder
  with soft ambient instead of a white inset. Shell chrome (topbar,
  marketing header, auth/centred panels) gains light elevation ambient;
  sidebar edge mix is slightly stronger. Dark theme still uses the plain
  elevation ramp.

- **Marketing defaults read on a white canvas without kwargs**
  (icvoss/django-brickwork#541). Feature-grid cards, testimonials, pricing
  tiers, tinted CTA bands and the stat band keep their fills and pick up the
  same fg-mix hairline and soft ambient under elevation that zero-kwargs
  cards use; highlighted pricing keeps the accent border with elevation-3
  ambient. Hero headings balance, ledes wrap pretty, and hero media images
  gain a soft elevation frame. CTA and pricing-table section headings take
  the heading-xl family. Dark theme still uses the plain elevation ramp.

## [3.21.0] - 2026-09-13

**Default card craft and inverse-header action contrast.** Zero-kwargs cards
read on a white page without relying on the old light-theme paper sheen, and
include-path ghost actions on inverse headers keep WCAG AA.

**Behaviour changes for existing consumers.** The light-theme resting card
edge and shadow are slightly stronger (firmer border mix + soft ambient under
elevation-1). Dark theme elevation is unchanged. Inverse header / surface
ghost actions that previously used muted ink now use on-inverse ink.

### Changed

- **Default card reads on a white canvas without kwargs.** The zero-kwargs
  `.bw-card` keeps hairline, radius-lg and elevation-1, replaces the
  light-theme paper sheen (invisible on white fill) with a soft ambient under
  the elevation token, and slightly strengthens the edge so the card does not
  dissolve into a white page. Title type keeps heading-md with optional
  tracking and balanced wrap; body text uses `pretty` wrap. Dark theme still
  uses the plain elevation ramp.

### Fixed

- **Inverse header ghost actions meet WCAG AA** (brickworkui.com gallery
  regression). Include-path `action_label` on `header_recipe="inverse"` or
  `surface="inverse"` now paints the ghost button with
  `--bw-color-fg-on-inverse` instead of `fg-muted`, which failed contrast on
  the inverse fill (~3:1). Package a11y fixtures cover the pairing.

## [3.20.0] - 2026-09-12

**Finished card appearance contract and shared appearance grammar.** Cards
(and chart cards via the same root) take closed CSS axes and named recipes
on the include path, plus include-path copy and media kwargs. Unknown axis
or recipe values raise at render time.

**Behaviour changes for existing consumers.** An unknown `size=` on card
that previously emitted a dead modifier class now raises
`TemplateSyntaxError` via `{% bw_options %}`. New optional kwargs and
recipes are additive; the zero-kwargs card keeps hairline, radius-lg,
elevation-1 and the light-theme paper sheen.

### Added

- **Appearance grammar** (icvoss/django-brickwork#534): `docs/APPEARANCE.md`,
  `brickwork.appearance` closed vocabularies, and `{% bw_options %}` so
  include-consumed components raise `TemplateSyntaxError` on an unknown
  surface / elevation / size / radius / header_recipe / footer_recipe /
  media_recipe / band / width value.

- **Card appearance contract finished** (icvoss/django-brickwork#535):
  `_card.html` ships closed `surface`, `elevation`, `size`, `radius`,
  `header_recipe`, `footer_recipe`, and `media_recipe`; include-path
  `title` / `body` / `caption` / `action_label` / `action_href` /
  `media_src` / `media_alt` / `media_icon`; and `{% block media %}` for
  rich media. Bleed header / media recipes and `surface=inverse` drop the
  light-theme paper sheen so it does not stripe across dark fills.
  `.bw-card__body` now carries type and colour. Defaults keep hairline,
  radius-lg, elevation-1 and the light-theme sheen with no kwargs.
  `chart_card` inherits the same root modifiers via `_card.html`. No
  further card appearance axes are planned.

### Changed

- **Card `size=` is validated** through `{% bw_options %}`
  (icvoss/django-brickwork#535). An unknown size that previously emitted a
  dead modifier class now raises at render time.

## [3.19.1] - 2026-09-12

**Substrate-ready honesty and first listing specimens.** Public README Example
pages inventory matches the shipped tree (27 archetype pages + 28 sections +
`base.html`). Marketing archetypes share a footer link-group vocabulary
without elevated feature-card chrome (#500, #531). Package-owned demonstration
inputs land for the first component family (`listing`: data table, filter bar,
empty state) via `brickwork.specimens` (#497), installable from the wheel by
package name.

**Behaviour changes for existing consumers.** Marketing landing/pricing/about/
comparison examples change their authored footer markup class names; consumers
who copied those examples keep their own copies. Shipped CSS adds
`.bw-marketing-footer__groups` / `__group` / `__group-heading`. No change to
the empty `marketing_footer` shell slot contract.

### Added

- **`brickwork.specimens`** (icvoss/django-brickwork#497): first family
  `listing` with nine scenarios (`data_table.*`, `filter_bar.*`,
  `empty_state.*`), `list_families` / `list_scenarios` / `get_scenario` /
  `get_context`, and `SpecimenFilterForm`. Contexts are freshly built on each
  call.

### Fixed

- **README Example pages no longer claims a closed sixteen-page list**
  (#531); it matches the lead inventory and points at
  `src/brickwork/examples/README.md` for the catalogue.
- **Marketing footer grouping** (#500): shared
  `.bw-marketing-footer__*` vocabulary across landing, pricing, about and
  comparison; shell docs already described the empty consumer-owned slot.

### Changed

- **POSITIONING** notes that #500 is closed after the 3.19.0 visual-bar PASS
  tip; beauty claim wording remains the evidenced building-blocks lead citing
  `docs/audits/2026-09-12-visual-bar-signoff-pass.md` (#498).

## [3.19.0] - 2026-09-12

**This release ships the visual-compete wave through independent sign-off.**
Phases 3 to 5 raise package-default craft (marketing section cadence, display
serif pairing, weighted dashboard), Phase 2 makes theme and brand attribute
failures loud, Phase 4 adds the proof harness (including a northline brand
leg), and Phase 5 remediates the substrate misses that blocked the bar
(mobile chrome, textarea height, column align, docs jump link, fixtures, S8
dense-list). Independent re-sign is PASS against VISUAL-BAR section 6
(`docs/audits/2026-09-12-visual-bar-signoff-pass.md`); beauty claim language
is restored only as an evidenced aim citing that audit, with no house
aesthetic and no competitor names in public copy.

**Behaviour changes for existing consumers.** Marketing
`--bw-component-section-gap-marketing` moves from 4rem to 6rem. Package
`--bw-font-family-display` no longer aliases sans. Feature-grid cards gain
hairline, elevation and padding. The app shell's default mobile drawer
trigger paints a menu icon when the block is left empty. `textarea.bw-input`
uses auto block-size instead of a fixed single-line control height.
`_data_table` columns accept optional `align`. `resolve_theme_attributes`
raises `ImproperlyConfigured` on a non-str resolver value instead of
silently dropping the key. `render_brand_css` with `validate=True` already
raised on a non-oklch accent for focus-ring derivation; that path is now
named in regression coverage and the CHANGELOG.

### Added

- **Visual bar against leading Tailwind UI kits** (`docs/VISUAL-BAR.md`).
  Stamps an internal meet-or-beat panel (shadcn/ui, daisyUI, Flowbite,
  Preline UI, Tailgrids, Tailkit, Headless UI, Tailwind Plus), fixed
  surfaces, scorecard axes and done criteria. Look and idea only; clean-room
  on `--bw-*`; competitor names stay out of public marketing copy. Linked
  from POSITIONING.md and the README docs index.

- **Consumer brand-pack contract** (icvoss/django-brickwork#502).
  `docs/brand-pack.md` defines the portable per-brand unit: measured
  `DESIGN.md`, an override fragment loaded after package tokens, and a
  preview path. Every numeric claim must cite a `--bw-*` override or be
  marked deferred to base-theme; reviewers reject parallel spacing,
  elevation, or type scales. Ships a fictional northline skeleton under
  `docs/examples/brand-pack/northline/` (not kiln). Preferred live specimen:
  icvoss/django-brickwork#268. Cross-linked from BRANDING.md, DESIGN.md,
  QUICKSTART.md, and the README docs index.

- **Package-owned marketing mobile-nav toggle** (icvoss/django-brickwork#263).
  `_mobile_nav_toggle.html` plus marketing.css collapse rules: include the
  toggle as a sibling of the nav via `marketing_nav_region` (the seam that
  shipped earlier) to hide nav/actions below `--bw-breakpoint-lg` until
  opened, with no Alpine. Marketing a11y fixtures now compose the pattern;
  INTEGRATION.md documents it. Closes the behaviour half of #263 under Wave
  3 public-nav craft.

- **DEBUG required-context warnings for include-only components**
  (icvoss/django-brickwork#482). New `{% bw_require %}` tag: when `bw_debug`
  is on and a named value is missing or empty, emit a `console.warn` naming
  the template and keys. Never raises; production emits nothing. Wired into
  `_page_header.html` (`title`) and `_empty_state.html` (`body`, plus
  `heading` except at `size="sm"`). INTEGRATION.md documents the pattern.

- **DEBUG guard for a duplicated brickwork.css link** (icvoss/django-brickwork#271).
  A second stylesheet link after a brand override silently reverts every
  `--bw-*` token to package defaults. BRANDING.md now names the symptom,
  mechanism and one-line `document.styleSheets` check, and records the
  verdict: documentation plus a DEBUG-only console warning (no idempotent
  include tag). The shell's existing `bw_js_registration_check` block emits
  the warning beside the Alpine registration detector; production still
  ships no script. INTEGRATION.md and shell tests updated.

- **`_data_table` column alignment vocabulary** (icvoss/django-brickwork#522).
  Column dicts accept optional `align` of `start` (default), `center`, or
  `end`, emitting matching `--center` / `--end` modifiers on header and body
  cells. Invoice amount columns in the scorecard examples use `align: "end"`.

- **Visual-bar harness supports a northline brand-pack leg** (Phase 4).
  `VISUAL_BAR_BRAND=northline` (or `npm run visual-bar:fixtures:northline` /
  `visual-bar:capture:northline`) appends the fictional northline
  `tokens.css` after package CSS, sets `data-bw-brand`, and writes fixtures
  and stills under distinct paths. Package-only
  `visual-bar:fixtures` / `visual-bar:capture` remains the default proof
  gallery. Docs: VISUAL-BAR section 5, `docs/audits/_stills/README.md`.

### Changed

- **Beauty claim restored as an evidenced aim after independent PASS**
  (icvoss/django-brickwork#529). POSITIONING and README cite
  `docs/audits/2026-09-12-visual-bar-signoff-pass.md`; they do not claim a
  house aesthetic, name competitors as brickwork's identity, or treat
  examples alone as proof.

- **Scorecard examples are credible for VISUAL-BAR stills**
  (icvoss/django-brickwork#509). App/ops examples ship a populated nav tree;
  the invoice list filter bar has Search/Status fields; the invoice form uses
  account/amount/due date/memo; marketing landing and pricing include the
  package mobile-nav toggle; landing hero accepts beside media; the ops
  analysis dashboard defaults the chart card to its designed empty state
  instead of a blank mount.

- **Marketing section cadence and feature surfaces** (icvoss/django-brickwork#510).
  `--bw-component-section-gap-marketing` is 6rem (was 4rem); heroes gain more
  block air; feature-grid cards pick up hairline, elevation and padding;
  marketing stat bands use the marketing tint as a soft distinct act. Clean-room
  on `--bw-*` only.

- **Package-default display typography is a system serif pairing**
  (icvoss/django-brickwork#511). `--bw-font-family-display` no longer aliases
  sans; heading-display / heading-2xl / heading-xl read as a deliberate face
  out of the box. Brands still override the token. Documented in DESIGN.md.

- **App dashboard example uses a weighted scorecard** (icvoss/django-brickwork#512).
  Overview no longer equalises four KPI tiles: revenue is the headline span,
  supporting stats take one column, matching the ops analysis argument shape
  on a simpler surface. `manage.py startsite` emits the same weighted context.

- **Visual-bar S8 is the shipped dense list; scorecard tiles stack on phone**
  (icvoss/django-brickwork#525). `VISUAL-BAR.md` section 3 and the fixture
  harness now point S8 at `examples/ops/dense-list.html`. Below the app
  breakpoint, `_scorecard` forces a single column and collapses spans so a
  weighted tile cannot open an implicit second track.

### Fixed

- **`resolve_theme_attributes` raises on a non-str `theme_resolver` value**
  (icvoss/django-brickwork#488). A resolver key whose value is not a `str`
  (for example `{"theme": None}`) now raises `ImproperlyConfigured` naming
  the axis and the invalid value, instead of silently dropping the key from
  both the merge and `asserted_keys`. Omit the key to leave the default in
  place; missing and invalid remain distinguishable.

- **Non-oklch accent no longer silently skips focus-ring derivation**
  (icvoss/django-brickwork#489). With `validate=True` (the default),
  `render_brand_css` already raised `BrandValidationError` when
  `--bw-color-accent` (or a focus-relevant surface) was hex/rgb/hsl rather
  than concrete `oklch()`; regression coverage now names that path
  explicitly. `validate=False` still skips derivation by design.

- **Marketing mobile nav toggle shows only one icon per state**
  (icvoss/django-brickwork#519). Closed-state rules now use a compound
  `:not([open])` selector so `.bw-icon`'s later `display: inline-block` cannot
  restore the close glyph beside the menu icon.

- **App shell phone drawer trigger paints a menu icon by default**
  (icvoss/django-brickwork#520). `{% block mobile_nav_trigger %}` ships
  `{% bw_icon "menu" %}` so a consumer who leaves the block empty still gets a
  visible affordance, matching the marketing toggle's package-owned default.

- **Textareas with `.bw-input` honour `rows=` instead of a fixed control height**
  (icvoss/django-brickwork#521). `textarea.bw-input` uses `block-size: auto` and
  a multi-line `min-block-size`, so a memo field no longer renders as a
  single-line input. The scorecard form fixture also carries help text and a
  bound error so the Forms axis is exercised.

- **Docs shell section nav is reachable above the fold on phone**
  (icvoss/django-brickwork#523). A sticky "Documentation menu" jump link (shown
  below the layout breakpoint only) points at `#bw-docs-nav` without breaking
  ADR-091 article-then-rail source order. The docs article example also fills
  `docs_site_header` so the site chrome is no longer zero height.

- **Scorecard fixtures are credible for density and assets**
  (icvoss/django-brickwork#524). Logo cloud entries use inline SVG data URIs;
  the landing hero panel uses `--bw-color-surface-raised`; feature, stat, FAQ
  and table fixtures are populated to the shapes their components advertise.

- **Detail example danger zone is a compact card, not a full-width red bar**
  (icvoss/django-brickwork#526). The void action sits inside a bordered card
  with explanation and a non-stretched danger button, instead of stacking a
  warning alert and a grid-stretched button that repeated the same sentence.

## [3.18.0] - 2026-09-11

Existing filter-bar consumers receive the spacing correction when loading the
new package CSS. Ordinary fields outside filter bars keep their existing
spacing; help and error messages remain in the field flow. The new footer
composition is a copyable landing-example change: pages already copied into a
consumer project keep their own markup. No template arguments or slots change.
This release does not certify beautiful defaults.

### Changed

- **Positioning now describes building blocks for beautiful apps and websites.**
  README and adoption guidance distinguish composition and accessibility
  evidence from rendered visual acceptance; starter output remains a populated
  starting point owned by the consumer.

### Fixed

- **Plain labelled filter controls now align with their actions.** The
  filter bar aligns its submit and clear controls to the visible field-control
  edge while preserving its narrow wrapped layout and field error wiring.

- **The landing example now composes its footer as responsive, labelled link
  groups.** The marketing shell documentation now correctly describes the
  footer and fine-print blocks as empty consumer-owned slots.

## [3.17.0] - 2026-09-09

**This release makes the first-use path concrete and strengthens the package's
attribute boundary.** `manage.py startsite` now emits a small, designed project
that a Django team can own from its first edit. The new `{% bw_attr %}` seam
escapes whole attribute values in include-only templates, while the catalogue
and navigation corrections make the package's published metadata and active
state match its actual behaviour. Consumers that parse
`catalogue-manifest.json` directly should handle the new `skeleton` kind and
the separate `counts.skeletons` field.

### Added

- **`manage.py startsite` emits a minimal, running, designed brickwork
  project** (ADR-095, icvoss/django-brickwork#470). A new consumer following
  `docs/QUICKSTART.md` previously reached a structurally correct, visually
  empty page, then a 2,714-line documented route onward: the shells expose
  `{% block %}`s, not context variables, so a bare `{% extends %}` filling no
  blocks correctly renders nothing, and the shipped CSS hides every unfilled
  region deliberately. The new command emits settings wired for `brickwork`
  and `brickwork.marketing`, a brand token file carrying the seven
  load-bearing tokens plus a `--bw-color-fg-on-accent` value verified at
  4.5:1 in both themes, a nav config validated at import, and three real
  pages (a marketing landing page, an app dashboard, a docs home) each with
  the view that supplies its exact context, built from brickwork's own
  shipped `app/dashboard.html`, `docs/home.html` and `marketing/landing.html`
  examples. The emitted project is the consumer's outright from the moment
  it is written: there is no update command and no re-run-to-upgrade path
  (ADR-095 section 3, following ADR-056's existing example-ownership rule).
  The command itself is governed, versioned surface; its output carries no
  semver guarantee.

- **`{% bw_attr %}`, one shared attribute-rendering seam for the whole
  package** (ADR-097). The package previously stopped a consumer value
  breaking out of an HTML attribute four different, partial ways:
  `escape_attribute_value` on the tag path only, the constrain pattern on
  two closed-vocabulary templates, `bw_data_attrs` on `data-*` mappings
  only, and nothing at all on the roughly 28 remaining include-only
  template sites. `bw_attr` is the one mechanism the others fold into: it
  emits a complete `name="value"` attribute or nothing, callable from
  inside an include-only template's own body the way `bw_data_attrs`
  already is. Three modes selected by the value's own nature: the default
  escapes unconditionally (the ADR-083 rule); `allow="a b c"` matches
  against a closed, space-separated vocabulary and omits the attribute
  entirely on an unrecognised value, never raising and never falling back
  to a guessed default; `numeric=True` coerces via `float()` and clamps to
  0-100 for a numeric attribute or for one consumer value wrapped by
  template-author literal `prefix` and `suffix` text, such as a CSS custom
  property declaration. Built without `format_html`, which
  honours a `SafeString`'s `__html__` marker by documented contract and so
  passes a `mark_safe`'d attack payload through verbatim: a first spike of
  this seam using `format_html('{}="{}"', name, value)` was exploitable,
  caught by the seam's own tests. `escape_attribute_value` and
  `bw_data_attrs` remain available for their existing tag and `data-*`
  contracts.

- **The project emitted by `manage.py startsite` is now accessibility-scanned
  in CI** (ADR-095, icvoss/django-brickwork#478). The gate emits a temporary
  project, requests its landing, dashboard and docs-home URLs through that
  project's own settings and URLconf in light and dark themes, then inlines
  the shipped and emitted brand stylesheets into six Playwright fixtures. It
  has separate fixture-count and reporter-stat guards, so a broken generator
  or a Playwright run that registered zero starter tests cannot pass by
  borrowing the package-wide a11y suite's result.

### Changed

- **Every include-only template's whole-value attribute site now escapes
  through `{% bw_attr %}`** (ADR-097, icvoss/django-brickwork#363 partial).
  The applicable whole-value interpolations across `_account_menu.html`, `_breadcrumbs.html`,
  `_bulk_actions_bar.html`, `_card.html`, `_code.html`, `_data_table.html`,
  `_disclosure.html`, `_dropzone.html`, `_empty_state.html`,
  `_filter_bar.html`, `_modal.html`, `_pager.html`, `_progress.html`,
  `_slide_over.html`, `_stat.html`, `_tag_input.html`, `_tooltip.html` and
  `forms/_field.html` moved off a bare `{{ value }}` interpolation and onto
  the seam, closing the escaping gap for every site where the interpolation
  is a complete attribute value: an href, a name, a placeholder, an id
  association, an aria-label, a title, an hx-get/hx-target pair, and
  `_progress.html`'s `aria-valuenow` (now `numeric=True`). Of #363's own
  four `row.id` attribute sites in `_data_table.html`, only one closes
  here: `value="{{ row.id }}"` on the selection checkbox. The other three
  (`<tr id="{{ table_id }}-row-{{ row.id }}">`, its matching
  `<label for=...-{{ row.id }}-select>`, and the checkbox's own
  `id=...-{{ row.id }}-select`) build a composed string around `row.id`,
  not a bare interpolation, and `bw_attr` emits one complete attribute from
  one value: it cannot compose a prefix and suffix around it. `row.url`
  (the row-link `href`) closes; `col.sort_key`, embedded inside the sort
  header's own conditionally-built href, stays open for the same composed-
  string reason. A site where the interpolation is only PART of a `class`
  value (`_card.html`/`_stat.html`'s `bw-card--{{ size }}`/
  `bw-stat--{{ size }}`, `_chart_card.html`'s
  `bw-chart-card--legend-{{ legend_position }}`, `_stepper.html`'s
  `bw-stepper__step--{{ step.status }}`) is unchanged for the same reason.
  A value composed from multiple consumer inputs, including the remaining
  class and id values, is outside this one-value seam and remains tracked by
  icvoss/django-brickwork#390 and icvoss/django-brickwork#363.

- **QUICKSTART carries the seven-token brand inline** (icvoss/django-brickwork#472).
  The fourteen-line light-plus-dark snippet that re-skins a whole site already
  existed at `docs/BRANDING.md:53-75`, thirty-three lines into a 711-line
  document reached through an onward link that advertised topics rather than the
  payload. It now sits in QUICKSTART itself, immediately after install, with the
  cascade-order rule and the `--bw-color-fg-on-accent` contrast caveat that stops
  a copy-paste walking into the documented trap.

### Fixed

- **`resolve_active_item` now disambiguates by `url_kwargs`, not just
  `url_name`** (icvoss/django-brickwork#273). A nav built over one
  parameterised route (a docs sidebar where every page shares `docs:page` and
  differs only by `slug`) previously matched EVERY item sharing the route
  name, and kept the last match in depth-first order, so a fixed wrong item
  carried `aria-current="page"` on every page. Matching now also checks each
  candidate's `url_kwargs` as a subset of `resolver_match.kwargs`; an item
  declaring no `url_kwargs` keeps matching the whole route as before, so an
  unparameterised nav is unaffected. The full matching and tie-break contract
  (subset match, deepest-match-wins, last-match-wins on a genuine tie) is now
  stated in `resolve_active_item`'s docstring.

- **The component class-contract registry coverage check is now structural,
  not hand-maintained** (icvoss/django-brickwork#331). `test_the_registry_covers_every_shipped_component_form_nav_and_marketing_template`
  compared a hand-written `covered_stems` set against shipped templates, but
  never against the render registry itself, so a component could be
  registered and absent from `covered_stems` (or vice versa) and only one
  direction would fail. `covered_stems` is now derived from the registry's
  own keys, with a guard that every key leads with its template stem before
  the derivation runs.

- **`_empty_state.html`'s `variant` is now constrained, matching `size` on the
  same line** (icvoss/django-brickwork#391). `variant` was interpolated
  straight through `{% firstof variant 'no_data' %}` with nothing matching it
  against its documented vocabulary, so a `mark_safe`'d value could break out
  of the `class` attribute and land a live handler on the outer `div`. This
  file is cited as the reference implementation of the constrain pattern, so
  the defect was in the exemplar itself. `variant` now matches against an
  author-written literal (`"no_data"` or `"no_results"`) the same way `size`
  already does; an unrecognised value falls back to the `"no_data"` literal
  rather than reaching attribute position. Output for both documented values
  is unchanged.

- **`examples/base.html` is no longer counted as an archetype** (icvoss/django-brickwork#464). The catalogue manifest classified it `kind: "archetype"` with `family: null`, the only archetype ever carrying no family, which was itself the tell it did not belong there: it is a raw document skeleton a consumer copies to become their own `templates/base.html` (its own header says so), not a complete page. Every published archetype figure (`counts.archetypes`, `docs/POSITIONING.md`'s Archetypes/Examples/A11y gate rows, `README.md`'s example and accessibility figures) was one too high as a result. It now carries its own catalogue kind, `"skeleton"`, with `family: null` and a new `counts.skeletons` field (currently `1`). `counts.archetypes` drops from 23 to 22; the total item count is unchanged. If you read `catalogue-manifest.json` directly (rather than through `items_by_kind()`), check any code that assumed every `kind: "archetype"` item belongs to a family, or that summed `counts.archetypes` expecting `examples/base.html` to be included in it. The accessibility gate still scans it: `a11y/generate_archetype_fixtures.py` discovers over every whole-document catalogue kind rather than over `archetype` alone, so the a11y total stays at 176 documents and correcting a published count does not quietly withdraw a page from the axe, no-JS and keyboard gates.

- **QUICKSTART names the opt-in marketing app** (icvoss/django-brickwork#471).
  Its install section listed only `brickwork`, so a reader who reached for the
  marketing shell hit `TemplateDoesNotExist` on a guessed
  `brickwork/shell/marketing.html` with nothing pointing at the cause. The
  section now shows `brickwork.marketing` alongside `brickwork`, names the real
  path `brickwork_marketing/shell/marketing.html`, and says why the split
  exists: a project that never adds the app gets byte-identical output, and the
  separate template namespace keeps the two versioning independently.

- **QUICKSTART's accessibility figure matches the gate it describes.** It
  claimed 112 documents across 56 fixtures; the gate has since grown to 176
  documents, 130 hand-maintained fixture pages plus 46 catalogue archetype
  pages, each rendered in both themes. `README.md` and `docs/POSITIONING.md`
  already carried the current figure, so QUICKSTART was the last surface
  understating it.

- **README's composition claim states the measured figure.** It said 47 of the
  examples add no CSS, which contradicted `docs/POSITIONING.md`'s "50 of the 51"
  and was internally incoherent: it named a single exception while leaving three
  files unaccounted for. Measured against the shipped tree, exactly one example
  carries a `<style>` block (`examples/app/date-range-picker.html`), so 50 of the
  51 files add none. POSITIONING was right and README was wrong; both now agree.

## [3.16.0] - 2026-09-01

**Wave 2's documentation surface goes from a shell with no consumers to a
working documentation family.** `brickwork/shell/docs.html` shipped in 3.15.0
with nothing built on it; this release gives it its first two archetypes
(`examples/docs/home.html`, `examples/docs/article.html`), a site-wide chrome
seam so a docs page can carry the same header and footer as the rest of a
site, a code-display content primitive, heading anchors for linking into
long-form content, and a prev/next pager for sequential documents. Two defect
fixes reach every consumer of the content floor, not just documentation
pages.

**Read this before upgrading if you render CMS, Markdown or rich-text content
through `bw-prose`: your vertical spacing will change.** `.bw-prose`'s
per-element resets were cancelling the flow rule's spacing on every adjacent
pair not separately covered by the heading-specific rules, not just
paragraphs: lists, blockquotes and code blocks were equally affected, eight
of thirteen adjacency types rendered a 0px gap where the flow rhythm should
have applied. This is now fixed, so long-form content on `bw-prose` gains
back its intended spacing between elements on upgrade, with no markup change
required.

### Added

- **The Documentation family opens with two copy-paste archetypes**
  (icvoss/django-brickwork#408, icvoss/django-brickwork#409).
  `examples/docs/home.html` is a documentation home: a search box leading the
  page, three hand-ranked start-here cards, a short list of frequently opened
  pages, and a real empty state for a docs site whose shell has shipped ahead
  of its content. `examples/docs/article.html` is a documentation article: a
  lede, linkable headings, two code panels taking their multi-line source
  from the view, an editorial warning callout, a scrollable data table and
  prev/next links. Both extend `brickwork/shell/docs.html`, so they are the
  first shipped templates to use the docs shell, and the first bound by
  `tests/test_family_boundary.py`'s docs entry: neither emits a
  marketing-family class, and the arrangement uses `.bw-band-grid--3` rather
  than `.bw-feature-grid--3`, per ADR-090 decision 1.

  Both are pure composition, with no bespoke CSS, and both are enrolled in
  the archetype harness, so each is now rendered and axe-scanned in light and
  dark at every supported width. The Documentation family previously shipped
  nothing at all, so a team wanting a docs site had to compose the surface
  from the marketing shell and invent the rest; the required-archetype table
  in `docs/INTERFACE-SYSTEM.md` names seven for this family, and these are
  the first two of them.

- **The docs shell gains a seam for site-wide header and footer chrome**
  (icvoss/django-brickwork#448). `brickwork/shell/docs.html` had no override
  point outside `<main>`, so a consumer wanting the same header and footer
  the rest of their site carries had to override `{% block shell %}`
  wholesale and reproduce the marketing shell's own internal markup.
  `docs_site_header` and `docs_site_footer` (with `docs_site_header_region` /
  `docs_site_footer_region` wrappers) fill that gap: site-wide chrome, sited
  outside `<main>` entirely, distinct from the pre-existing page-local
  `docs_header` / `docs_footer` (ADR-091 decision 2 is unchanged; a docs page
  header or footer is still for a version switcher or feedback control,
  never site chrome). The whole shell is now wrapped in `.bw-docs-shell`, a
  flex column supplying the sticky-footer layout `.bw-docs` alone could not,
  so a short docs page no longer floats a filled site footer mid-viewport.
  Both new regions are empty by default: an existing consumer's output is
  unaffected until they fill one.

- **`_code.html`, a labelled, scrollable code-display content primitive**
  (icvoss/django-brickwork#259). An `{% include %}`-consumed panel (matching
  `_card.html`/`_data_table.html`'s own convention) with an optional header
  (filename, language label, copy control) and a scroll region that is
  keyboard-focusable and accessibly named (`role="region"`, `tabindex="0"`,
  `aria-labelledby`/`aria-label`), matching the existing
  `.bw-prose__table-wrap` precedent. The copy control (`copyable=True`)
  ships `hidden` and is revealed by the new `bwCodeCopy` Alpine component at
  init, so the no-JS floor never shows a dead button; copying uses
  `navigator.clipboard.writeText` with a real `document.execCommand("copy")`
  fallback, and every outcome (success or failure) is announced through a
  translated, visually-hidden `aria-live="polite"` status line, never colour
  or icon alone. Syntax highlighting is a stated boundary, not a shipped
  feature: brickwork bundles no tokenizer for any language (the same
  reasoning ADR-081 gives for never bundling a charting engine); a consumer
  highlights server-side (Pygments, `nowrap=True`) or client-side and passes
  the result in as `code`, already marked safe, and this component's CSS
  does not style or fight injected token markup. CSS lives in
  `frontend/src/components.css` (a content primitive, never `marketing.css`,
  per ADR-090's amended family-by-kind rule), so it is legal on the docs
  shell as well as marketing. Where a filename is shown, an optional `id`
  distinguishes one panel from another so two panels sharing a filename
  cannot emit a duplicate element id and break `aria-labelledby` for both
  (the caller-supplies-the-id doctrine `_tooltip.html` and `_modal.html`
  already follow); it falls back to the slugified filename. Ships with a
  copy-paste example (`examples/sections/content/code.html`).

- **Headings on the prose floor can carry a permalink affordance**
  (icvoss/django-brickwork#457). A documentation or blog reader could not
  link to a section of a long document, and a docs site could not offer one
  without inventing the whole treatment. `.bw-prose__anchor` styles a
  permalink next to any heading that already carries an id, following the
  naming convention `.bw-prose__lede` and `.bw-prose__table-wrap` already
  set. The division is the same one ADR-091 draws for the table of contents:
  the package styles the affordance, the consumer supplies the heading id,
  the matching `href` and an accessible name naming the section. Generating
  heading ids stays a content-pipeline concern this package does not own, so
  nothing here parses content. Every Markdown renderer and CMS heading block
  already emits the id, so the consumer half costs nothing.

  The resting state is `opacity: 0` rather than `display: none` or
  `visibility: hidden`, both of which would remove the link from the
  accessibility tree and the tab order together; the anchor stays focusable
  and is revealed on the heading's hover AND on its own `:focus-visible`, so
  a keyboard user never lands a focus ring on something invisible. The
  hidden-until-hovered rule is scoped to `@media (hover: hover)`, so on a
  touch device, which has no hover state to offer, the anchor is permanently
  visible rather than permanently unreachable. Rules live in
  `frontend/src/components.css` as a content primitive, never
  `marketing.css`, per ADR-090's amended family-by-kind rule, so the
  treatment is legal on the docs shell as well as on marketing pages.

- **A prev/next pager treatment for sequential documents**
  (icvoss/django-brickwork#460): `.bw-pager`, `.bw-pager__link`,
  `.bw-pager__next`, `.bw-pager__direction`, `.bw-pager__title`, plus an
  include-shaped `_pager.html` component
  (`brickwork/components/_pager.html`). Two labelled slots, previous and
  next, laid out at opposite ends of the row at wide viewports and stacked
  at narrow ones with no breakpoint of its own; either slot can be omitted
  (`.bw-pager__next`'s `margin-inline-start: auto` keeps a solitary "Next" at
  the inline end rather than drifting to the start, the common case at the
  first and last page of every sequence). The link reads as a link at the
  docs footer's own secondary tier: muted colour plus a real underline on
  the destination title, beating the footer's zero-specificity
  `text-decoration: none` rule cleanly with no `!important`, and deliberately
  short of restoring the full prose link tier. The underline sits on the
  title rather than on the anchor because the anchor stacks the direction
  caption above the title in a column, and a decoration on the anchor paints
  one run per line box, which gave "Next:" its own short underline and made
  it read as a second, truncated link. Direction is carried in the link's
  own visible text ("Previous: ...", "Next: ...", a literal colon so it
  survives into plain text and the accessible name), never by the decorative
  chevron-back/chevron-forward icon alone (WCAG 2.4.4), and the icon mirrors
  under RTL automatically via the same logical icon pair `_pagination.html`
  uses. A content primitive under ADR-090's amended family rule
  (`frontend/src/components.css`, not `marketing.css`): legal on the docs
  shell, the marketing shell, and anywhere else a sequential article lives.
  `examples/docs/article.html`'s `docs_footer` now includes the real
  component in place of the `<ul>`-in-`bw-prose` workaround it shipped with,
  and `examples/sections/content/pager.html` demonstrates both the two-link
  and single-link shapes. A new `a11y/pager.spec.mjs` measures the rendered
  layout (real separation between the two links, the underline, and the
  single-link degradation landing at the correct inline edge), because the
  workaround this replaces was semantically correct and passed every
  existing gate while still reading as one run-on line of inert grey text.

- **Wiring CMS-rendered content onto `.bw-prose` is documented**
  (icvoss/django-brickwork#448). The flow-rhythm rule is a child combinator,
  so a block-based CMS that wraps each block's content in its own element
  renders that content outside the rule's reach: blocks space correctly from
  each other, but paragraphs inside a block sit flush with no vertical gap.
  `docs/INTEGRATION.md` section 11 names the cause, explains why the rule is
  a child combinator on purpose, and gives the one-rule, zero-`!important`
  consumer remedy (worked against icv-cms 1.0.0rc9); `docs/ADOPTION.md`
  cross-references it from the content-migration boundary. No CSS changed.

### Fixed

- **`.bw-callout` is now usable on documentation and application surfaces,
  not only marketing ones** (icvoss/django-brickwork#452). The class was a
  content primitive misclassified as marketing-family purely because its
  rules sat in `frontend/src/marketing.css`; the family-boundary test in
  `tests/test_family_boundary.py` therefore forbade it on `docs.html`,
  `app.html`, `auth.html` and `centred.html`. Its CSS now lives in
  `frontend/src/components.css`, alongside `.bw-prose`, matching ADR-090's
  amended rule that a class's family follows its kind, not the file its
  rules happen to sit in. No call site changes: the class names, markup and
  compiled selectors are unchanged, so existing consumers need no edits.

- **`.bw-prose` restores vertical rhythm between adjacent flow siblings**
  (icvoss/django-brickwork#461). The flow rule
  `.bw-prose > * + * { margin-block-start: var(--bw-space-5) }` and every
  per-element reset that follows it (headings, `p`, `ul`/`ol`, `blockquote`,
  `pre`, `figure`) are all written at the same `(0,1,0)` specificity, because
  the resets use `:where()` deliberately, to stay overridable without
  `!important`. Every reset used the `margin` shorthand, which also zeroed
  `margin-block-start`, and being authored after the flow rule, every reset
  won the tie. **The result: any adjacent pair not separately covered by the
  heading-specific rules rendered with a 0px gap, not just paragraphs (the
  original report understated this): lists, blockquotes and code blocks were
  equally affected**, and a heading lost its trailing space while keeping
  its leading one, since only the leading-space rule is authored after the
  reset. The resets now leave `margin-block-start` alone, resetting only
  `margin-block-end` and `margin-inline`, and a new
  `.bw-prose > :first-child { margin-block-start: 0 }` rule takes over
  supplying "no stray leading space" for the first child, which the old
  shorthand used to provide as a side effect. `:where(pre):not(.bw-code__pre)`
  (icvoss/django-brickwork#462) is unaffected: it no longer sets `margin` at
  all, so its higher `(0,2,0)` specificity from `:not()` no longer matters
  here either. `hr`'s own explicit `margin-block: var(--bw-space-10)` was
  never affected and is unchanged.

  **Anyone rendering CMS, Markdown or rich-text content through `bw-prose`
  will see their vertical spacing change on upgrade.** No markup change is
  needed: the fix is entirely in the shipped CSS, and a page carrying
  affected adjacency types (most long-form content does) gains back its
  intended spacing on upgrade. A new `a11y/prose_rhythm.spec.mjs` measures
  rendered gaps between real adjacent siblings in both themes: a
  presence-only or axe-only assertion cannot see this defect, because the
  DOM and accessibility tree are identical either way and only the rendered
  gap changes.

- **A code panel nested inside `.bw-prose` no longer creates a second,
  keyboard-unreachable scroll region** (icvoss/django-brickwork#462).
  `_code.html`'s scroller is `.bw-code__body`, which carries `overflow-x`
  together with the `tabindex="0"`, `role="region"` and accessible name that
  make it reachable; `.bw-code__pre` deliberately sets no overflow of its
  own. But `.bw-prose :where(pre)` is a bare-element rule, so a panel placed
  inside a prose wrapper, which is the documented way to put a code sample
  in long-form content, also gave its `<pre>` that rule's own `overflow-x`.
  The result was two scrollable regions where the package intends one, and
  the inner one had no `tabindex`, so a keyboard user could not scroll to
  the end of a wide line. `.bw-prose :where(pre)` now excludes
  `.bw-code__pre`.

  Only reachable with a sample wide enough to overflow, which is why it
  survived the component's own release: the section example's snippets are
  all one line, since Django's tag tokenizer cannot carry a multi-line
  literal through an `{% include %}` argument. The first shipped template to
  nest a panel with real view-supplied multi-line source was the Wave 2
  documentation article, and it failed the axe gate at 375px in both
  themes. A comment on `.bw-code__code` asserting that nesting "never
  doubles up or conflicts" is corrected in the same change: that held for
  the code element and never for the pre, which the prose rule also gives a
  border, background and padding the panel does not want.

- **The docs shell's navigation rail is visible again on desktop**
  (icvoss/django-brickwork#451). Through 3.15.0, a page extending
  `brickwork/shell/docs.html` rendered a zero-height rail at and above the
  layout breakpoint (64rem): the 16rem grid track was reserved, every
  navigation link was present in the DOM, and none of it had any height,
  with the disclosure's summary hidden so there was no control anywhere on
  the page to open it. A consumer only escaped this by setting `[open]` on
  the rail itself, which the shell's own docstring described as an optional
  preference rather than the requirement it actually was. The cause: the
  rule meant to reveal the rail targeted `.bw-docs-layout__nav-body`, a
  child of the `<details>`, but a closed `<details>` collapses its content
  on the `::details-content` pseudo-element wrapping it, so no display rule
  on anything inside that wrapper can take effect. The desktop scale-up now
  targets that pseudo-element instead. Narrow viewports are unchanged: the
  rail is still a disclosure, closed by default, with a visible 44px summary
  that toggles with no JavaScript. Consumers already setting `[open]` need
  no change. A new rendered-geometry suite (`a11y/docs_shell.spec.mjs`)
  asserts the rail has height, sits at the inline start and does not scroll
  the page, at three desktop widths in both themes: the existing gates all
  passed while this was broken, because the markup was correct and links in
  the accessibility tree are not a WCAG violation, so only measuring a
  rendered page catches it.

## [3.15.0] - 2026-08-30

**Wave 2 of the interface-system delivery opens here: the documentation
surface.** The release ships `brickwork/shell/docs.html`, the package's fifth
shell and the first with a contextual navigation rail, so a documentation page
no longer hand-builds its own two-column layout on the marketing shell. It also
closes out Wave 1's loose ends: the app-surface arrangement primitives shipped
in 3.14.0 are now actually emitted by a shipped template and documented, and
the ops archetype's comments no longer describe limits that two earlier
releases removed.

**Three things a consumer upgrading should read rather than skim.**

**A wide table inside `bw-prose` renders differently, and this is the point.**
`.bw-prose__table-wrap` gains `contain: paint`. If you already use that class,
a wide table that previously dragged the whole document sideways now scrolls
within its own box. That is the fix, but it is a visible rendering change on a
page you did not edit, so look at any long-form page carrying a wide table.

**`_card.html` accepts `title` as a context variable.** Passing
`title="..."` to an `{% include %}` of `_card.html` (or anything extending it,
including `_chart_card.html`) previously rendered nothing at all, silently:
`title` was block-only, and Django discards both an unmatched context variable
and an unmatched block name without an error, even in DEBUG. It now renders. A
caller filling `{% block title %}` by extending the template is unaffected and
still wins.

**The changelog gate's opt-out is stricter.** If your workflow relies on
`changelog-fragment-not-required`, that marker must now stand alone on its own
line of the PR body. It previously matched anywhere in the body as a substring,
so a PR merely mentioning the marker waived the gate.

### Added

- **The marketing shell gained three `*_region` wrapper blocks**
  (icvoss/django-brickwork#263): `marketing_nav_region` (wraps the primary
  `<nav>`), `marketing_actions_region` (wraps the header-end actions cluster)
  and `marketing_footer_region` (wraps the whole `<footer>`), extending the
  app shell's `subnav_region`/`breadcrumbs_region`/`page_header_region`/
  `footer_region` idiom to the marketing shell for the first time. Before
  this, adding a mobile navigation toggle as a sibling of the marketing nav
  meant filling the outer `marketing_header` block and reproducing
  `brand_logo`, `brand_wordmark`, `marketing_nav` and `marketing_actions`
  verbatim, pinning the consumer to that shell version's internal markup. A
  consumer can now override `marketing_nav_region` (or
  `marketing_actions_region`) to insert a sibling element next to the
  existing `<nav>`/`<div>` without touching anything else in the header, or
  override a `_region` block empty to remove that region and its chrome
  entirely, a capability filling the inner block alone could never offer.
  Filling only the existing inner blocks is unaffected: the markup a
  consumer already writes is unchanged and renders the same elements,
  attributes and document order as before. The rendered bytes differ only by
  the whitespace-only lines the new wrapper tags leave behind, so a consumer
  comparing raw rendered HTML in a snapshot test should collapse whitespace
  before comparing.

- **Changelog gate, wired in both directions** (icvoss/django-brickwork#375).
  A PR that changes a component template under
  `src/brickwork/templates/brickwork/components/` or adds a new
  `@register.` template tag now fails CI unless it also adds a
  `changelog.d/` fragment; opt out deliberately by adding the line
  `changelog-fragment-not-required` to the PR body. Separately, the release
  workflow now fails if `changelog.d/` still holds unconsumed fragments at
  the tagged commit, since `scripts/assemble_changelog.py` deletes every
  fragment it consumes. Both close the gap that let v3.13.0 ship without
  naming four capabilities (icvoss/django-brickwork#361): a heading-only
  check could not tell a hand-written `## [<version>]` section from one the
  assembler actually produced.
- **`scripts/assemble_changelog.py` gained a real `--dry-run`** that prints
  the rendered section to stdout and writes nothing. The previous
  `--keep-fragments` flag is renamed to `--no-delete-fragments`: its help
  text said "for a dry run" while it still wrote `CHANGELOG.md`, which is
  not a dry run.

- **An app-surface N-column arrangement primitive, a band heading primitive,
  and a check that keeps marketing-family classes out of app-surface
  templates** (icvoss/django-brickwork#399, the ruling on
  icvoss/django-brickwork#371 gap 3). Before this, an app-surface page could
  express a vertical stack of full-width bands and nothing else: two ranked
  lists side by side had no shipped route.

  `.bw-band-grid` (an alias of `.bw-band-grid--2`) plus `.bw-band-grid--3`
  and `.bw-band-grid--4` are the app family's own N-column arrangement,
  matching `.bw-stat-grid`'s `auto-fit`/`minmax(min(X, 100%), 1fr)` idiom
  and single-column collapse on narrow viewports, and carrying the same
  `min-inline-size: 0` guard on every direct child that `.bw-section-stack`
  already carries (icvoss/django-brickwork#136), so a wide child (a card
  wrapping a data-table scroll wrap) does not blow out the track.

  `bw-feature-grid`, `bw-media-text` and `bw-listing-list__item` ship in the
  same compiled `brickwork.css` bundle an app-surface page loads and would
  work there mechanically, but they are marketing-family: styled for
  marketing surfaces and restyled for marketing reasons. Permitting them on
  app pages would make a marketing visual change silently an app-surface
  regression. `.bw-band-grid` is the app family's own primitive instead, and
  `tests/test_family_boundary.py` is the check that keeps the boundary real
  rather than reviewer memory: it derives the marketing-family class list
  from `frontend/src/marketing.css` itself, so a new marketing class is
  covered the moment it ships, and fails if any of them appear in a template
  extending `brickwork/shell/app.html`, `auth.html` or `centred.html`.

  `.bw-band-heading` is a standalone visible heading for one band, sized at
  the heading-lg role (one step under the page title's heading-xl, matching
  `.bw-empty-state__heading`'s own precedent for a heading outside
  `bw-prose`). It replaces reaching for `bw-prose` to get a sized `<h2>`,
  which borrows that class's whole `max-inline-size: 65ch` content-measure
  contract along with its typography: a band wrapped in `bw-prose` for a
  heading measured 655px against its siblings' 976px.

- **`.bw-band-grid` and `.bw-band-heading` are now adopted by a shipped
  template and documented** (icvoss/django-brickwork#438, ADR-090 decision
  5). Both classes shipped in 3.14.0 but were used by no template and
  documented in no doc, so the option-vocabulary and unstyled-class
  contract tests had no rendered markup to check them against. ADR-090
  makes this a standing rule: a CSS primitive is not complete until a
  shipped template emits it.

  `examples/ops/analysis-dashboard.html` is the first consumer: its two
  side-by-side ranked lists (previously a `.bw-section-stack`, with a
  comment saying side-by-side was impossible) now use `.bw-band-grid--2`,
  and three of its four bands now carry a real, visible `.bw-band-heading`
  in place of a visually hidden `<h2>`, wherever the band's title was not
  already carried by a card.

  `docs/DESIGN.md` section 6.9 documents both classes at the token level:
  the auto-fit floors (24rem/18rem/14rem), that the grid is content-driven
  rather than breakpoint-driven and deliberately does not consume the
  ADR-079 breakpoint tokens, that `.bw-band-heading` is sized at the
  `heading-lg` role (one step under the page title, deliberately not
  `heading-md`, which is reserved for card titles) with no `inline-size`
  rule of its own, and that these two classes are the complete and closed
  app-family arrangement vocabulary, with marketing-family classes forbidden
  on app-family surfaces per `tests/test_family_boundary.py`.
  `docs/CATALOGUE.md` cross-references the same section from the family
  matrix.

- **A new documentation shell, `brickwork/shell/docs.html`** (ADR-091,
  icvoss/django-brickwork#439): the package's first shipped answer for a
  documentation surface, rather than a consumer hand-building a two-column
  layout on top of the marketing shell. It carries a single `content` block
  for the article, `docs_header`/`docs_footer` blocks inside it, and a
  `docs_nav` block for the section rail, each wrapped in a `docs_header_region`/
  `docs_footer_region`/`docs_nav_region` override seam (the `*_region` idiom
  from #263/#434): filling an inner block is unaffected by the wrappers,
  overriding a `_region` block replaces its wrapper element, and overriding
  one empty removes the region and its landmark entirely. Source order is
  normative: the article always renders before the rail in the DOM, restored
  to the visual inline-start by `order: -1` only at the `--bw-breakpoint-lg`
  layout breakpoint, so a consumer's own docs pages cannot regress the
  accessibility defect this shape was built to avoid (an article heading
  sitting a full screen below an unread nav rail on narrow viewports). The
  rail's mobile disclosure is a native `<details>`/`<summary>`, no
  JavaScript required. A table of contents, version switcher, and feedback
  region were considered and declined: none has a driving consumer yet, so
  none ships as an empty seam with nothing behind it; each has a documented
  home to compose into instead (`docs_nav_region`, `docs_header_region`,
  `docs_footer_region` respectively). `docs/INTEGRATION.md` gains the shell
  contract (extend `base.html`, override `shell_variant` and `shell`, render
  `<main id="bw-main" tabindex="-1">` exactly once, provide `content`, write
  the structured docstring) and the migration path for a consumer moving a
  docs page off the marketing shell.

  A bare `<a>` in `docs_footer` takes themed ink rather than the browser
  default link blue, mirroring the marketing footer's rule (BR-BW-MKT-002)
  and carrying the same WCAG 2.5.8 target-size floor and coarse-pointer
  tier. Without it a plain anchor, which is the obvious thing to write in a
  consumer-owned block, measured 2.12:1 against the dark theme's surface.

### Changed

- **Wave 1's carry-forward is scoped per pattern rather than carried as a list**
  (icvoss/django-brickwork#440, ADR-092). `docs/ROADMAP.md` previously named
  five unshipped slice 3 patterns and two chart items with no outcome for any
  of them, and asserted three times that they had no spec brick. Each of the
  seven now has one of three outcomes: timeline and saved views are bricked
  (VIZ-029, TBL-023) and available to be scheduled; advanced filters, chart
  annotation and chart export are refused with reasons (TBL-024, CHT-027, and
  CHT-022's existing `chart_toolbar` slot affirmed as the answer); audit trail
  and queue were duplication between the delivery plan's slice 3 and slice 4,
  and shipped in 3.14.0 as archetype-only compositions.

  Documentation only. No package behaviour changes.

### Fixed

- **`bw_gauge` and `bw_ranked_list` no longer honour a `mark_safe`'d `label` in
  attribute position, closing a break-out that could land a live event
  handler** (icvoss/django-brickwork#339). Both tags render `label` only into
  an `aria-label` attribute (the SVG root for `bw_gauge`, the `<ol>` root for
  `bw_ranked_list`), never into markup, and both templates interpolated it
  with no escaping filter, passing the tag's raw value straight through. A
  caller-supplied `mark_safe('a" onload="alert(1)')` closed the attribute's
  quote and added a live `onload` to the element, the same defect class
  #349 fixed for `bw_button` and `bw_dropdown`. `label` on both tags now goes
  through `escape_attribute_value`, the same unconditional `escape()` (never
  `conditional_escape`) this package already uses for every other
  attribute-value seam (`bw_data_attrs`, `bw_chart_mount`, `bw_button`'s and
  `bw_dropdown`'s own `aria_label`). **Accepted cost, not a defect:** an
  accessible name that is a `mark_safe`'d or `format_html`-produced
  `SafeString` is escaped like any other value here, so its entities are
  escaped again in attribute position, so a screen reader announces the
  literal characters `&amp;` rather than `&`. The supported path for an
  attribute-position accessible name is plain text; the trade is against
  script execution, and it is not close.

  **What this does not cover.** `_progress.html`'s own `label` renders into
  `aria-label` the same unescaped way and is NOT fixed here: it is a
  structural include with no tag-side Python to route a fix through (no
  render-time enforcement seam at all), so it needs a different mechanism
  than the tag-side fix `bw_gauge` and `bw_ranked_list` use. That mechanism
  is tracked separately at icvoss/django-brickwork#358, alongside any other
  attribute-value seam the same defect class turns up at, not just accessible
  names.

- **A wide table inside `bw-prose` no longer drags the page sideways**
  (icvoss/django-brickwork#370). `.bw-prose__table-wrap` set `overflow-x: auto`
  and nothing else, which is not sufficient on its own: an ancestor that blows
  out its own box can let the wrap's overflow paint outside that box instead of
  clipping to it, so the wide table scrolled the whole document rather than
  scrolling within its own container. It now also sets `contain: paint`, making
  the wrap the clipping boundary for its own descendants whatever an ancestor
  does.

  This is the fix `.bw-data-table-wrap` already carried from
  icvoss/django-brickwork#136, and that the pricing comparison table states
  independently in its own header. It was never propagated to `bw-prose`, which
  is the general-purpose long-form wrapper and so the surface most likely to
  hold a wide table from a CMS or a Markdown renderer.

  Measured on a five-column table in `bw-prose`: the document scrolled to 374px
  at both 300px and 340px viewports without the declaration, and to the viewport
  width with it. No markup change is needed; a consumer already using
  `.bw-prose__table-wrap` gets the fix on upgrade.

- **The changelog gate's opt-out marker must now stand alone on its own line**
  (icvoss/django-brickwork#380). `check_changelog_fragment_required.py` waived
  its fragment requirement whenever `changelog-fragment-not-required` appeared
  anywhere in the PR body, as a substring. So a PR that merely mentioned the
  marker waived the gate: prose describing the escape hatch, a linked
  discussion of it, or a body quoting the gate's own failure message, which
  names the marker in full. The script's docstring has always said "the exact
  line"; the check now matches that, accepting the marker only when it is the
  whole of a line, with surrounding whitespace tolerated.

  A PR that genuinely opts out is unaffected: the marker on its own line
  works exactly as documented. Nothing else about the gate changes.

  The script shipped with no tests of its own, which is why the gap between
  its stated contract and its check went unnoticed. It has them now, and they
  fail against the old substring behaviour rather than merely passing against
  the new one.

- **The multi-line `{# #}` guard now scans every shipped template, not just
  `src/brickwork/templates/`** (icvoss/django-brickwork#384).
  `test_no_shipped_template_uses_a_multiline_inline_comment` walked only the
  `templates/` tree, so the 47 templates under `src/brickwork/examples/`
  (archetypes and sections shipped as package data, which consumers copy
  verbatim) and the templates under `src/brickwork/marketing/templates/`
  were never scanned: a multi-line `{# #}` in any of them would render as
  literal page text in whatever project copied it, the same defect class the
  guard exists to catch. The walk's root is now `src/brickwork` filtered to
  `*.html`, so `templates/`, `examples/`, `marketing/templates/`, and any
  future template-bearing directory are covered by construction rather than
  by an enumerated list of roots. All 106 shipped templates are clean today.

- **`ops/comparison.html` closed `.bw-prose` before its two tables, so no
  prose table styling applied** (icvoss/django-brickwork#387). Both
  `bw-prose__table-wrap` sites (headline metrics, revenue by region) sat as
  siblings of `.bw-prose` rather than descendants, so every prose table rule
  (`.bw-prose :where(table)`, `.bw-prose :where(th, td)`, and the rest) is a
  descendant selector that could not match: no cell padding, no borders,
  colliding columns. Both wrappers, and the prose text either side of them,
  now sit inside one continuous `.bw-prose` div per section, matching the
  shape `ops/report.html` already used correctly. Swept every other
  `bw-prose`-bearing example and section template (`ops/analysis-dashboard.html`,
  `ops/report.html`, `sections/content/callout.html`,
  `sections/content/media-and-text.html`, `sections/content/prose-block.html`)
  for the same class of defect (any `.bw-prose`-styled element sitting
  outside its `.bw-prose` ancestor): none found. `ops/report.html`'s two
  wrappers were already correctly nested.

- **`.bw-trend--up`/`--down` no longer hard-code judgement colour onto
  direction** (icvoss/django-brickwork#388). `_trend_indicator.html`'s own
  contract is that `trend` names the way a number moved, never whether that
  is good news ("judgement belongs in `trend_label`"), but the shipped CSS
  painted `trend="up"` success-green and `trend="down"` danger-red
  regardless. A falling cost (`trend="down"`, correctly announcing
  "decreased" to assistive tech) rendered danger-red beside a `trend_label`
  reading "which is better": sighted and assistive-tech readers got opposite
  meanings from the same element, visible in production on
  `/examples/ops/comparison/` and `/examples/ops/report/`. All three
  direction states (`up`/`down`/`flat`) now render in the same neutral ink,
  `--bw-color-fg-muted`, on `.bw-trend`, `.bw-stat__trend` and
  `.bw-stat-comparison__trend` alike (the retained aliases of one
  implementation, icvoss/django-brickwork#334).

  Judgement colour is now opt-in: `_trend_indicator.html`, `_stat.html` and
  `_stat_comparison.html` all take a new `sentiment` argument (`"good"` or
  `"bad"`), rendering an additional `bw-trend--good`/`bw-trend--bad` modifier
  (and its matching alias) layered on top of the direction modifier, never
  instead of it. A caller with a falling cost that is good news now passes
  `trend="down" sentiment="good"`, keeping the accessible text correct
  ("decreased") while stating the judgement deliberately, rather than
  getting it wrong by default.

  **Every existing caller keeps working**: omitting `sentiment` (the
  existing shape of every call site) renders the direction modifier only,
  in neutral ink, which is a strict loss of an implication that was wrong
  for roughly half of them and never a signal any caller relied on for
  correctness.

- **`_card.html`'s `title` block now also accepts a `title` context variable**
  (icvoss/django-brickwork#398). `{% include "brickwork/components/_card.html"
  with title="Net revenue by month" %}` previously rendered untitled with no
  error, because `title` is a block and `{% include %}` cannot fill one: the
  value and the unmatched block were both silently discarded, even in DEBUG.
  A caller filling `{% block title %}` by extending the template is
  unaffected and still wins when both are supplied, since block override
  already takes precedence by construction. The deprecated `card_title`
  block does not gain the same treatment, so it keeps no working path beyond
  its existing block-only one ahead of its 4.0 removal.

  A wider sweep run against the same defect shape found 41 block-named
  arguments silently discarded across 9 components in total. Of those, 7
  already had a working context-variable passthrough (`_disclosure.html`,
  `_empty_state.html`, `_modal.html`, `_page_header.html`,
  `_slide_over.html`), and the remaining 33 are markup-shaped regions with no
  single string a context variable could stand in for (button clusters,
  composed tag calls, forms, deprecated names being retired): each is now
  documented as such in its component's own header comment, rather than
  fixed, so the judgement is recorded at the component rather than
  rediscovered per caller.

- **`examples/ops/analysis-dashboard.html`'s three stale comment blocks now
  describe what is true today** (icvoss/django-brickwork#437, tracked by
  ADR-090). They asserted three limits that #431 and #432 had already
  removed, and steered a consumer copying the file toward workarounds that
  are no longer necessary:

  - That a card's `title` is block-only and `{% include %} with title="..."`
    does nothing. Fixed by #398/#432: `_card.html:132` renders its own
    `title` context variable inside the block, so an include-passed title
    now renders, and the comment now says so, on both the chart card band
    and the band that adopts it.
  - That there is no general two-column layout helper on an app surface and
    the only shipped grids are the stat row, the scorecard and the section
    stack. Fixed by #431: `.bw-band-grid`/`--2`/`--3`/`--4` ship. The
    comment now points at `.bw-band-grid--2` instead.
  - That the only shipped route to a correctly sized band heading is
    `bw-prose`, whose 65ch measure narrows the band, so a visually hidden
    heading is the necessary compromise. Fixed by #431: `.bw-band-heading`
    is sized `heading-lg` and carries no `inline-size` rule, which is
    exactly the fix for that trap. The comment now explains when a band
    still keeps a hidden heading (its title is genuinely carried by a card)
    against when it should not (nothing else on the band carries one).

## [3.14.0] - 2026-08-29

**Wave 1 of the interface-system delivery closes here: data-heavy
applications.** The release completes the viz primitive set (gauge,
scorecard, stat comparison), closes the chart contract's accessible-data half
(`bw_chart_data_table`, CHT-012 and CHT-013), and opens the **Data-heavy
operations archetype family** with all five of its pages: analysis dashboard,
report, comparison, queue and audit trail. The wave's exit criterion is that
a data-heavy dashboard and report ship from Brickwork alone, and they do.

**Two things a consumer upgrading should read rather than skim.**

The `### Added` section below also announces four capabilities that
**shipped in 3.13.0 and were never named in its release notes**
(icvoss/django-brickwork#361): the chart token vocabulary, `bw_sparkline`,
`bw_chart_mount` with `_chart_card.html`, and `_trend_indicator.html`. They
have been installable since 2026-08-28 and nothing about their behaviour has
changed; only the announcement is late. If you are already on 3.13.0 you have
had them all along.

Attribute escaping changed at the package's seam (ADR-084). A consumer value
reaching an HTML attribute is now escaped unconditionally, so a `mark_safe`
value passed into a tag argument that lands in an attribute will be escaped
rather than rendered as markup, and a pre-escaped `SafeString` accessible
name will announce its literal entities. An attribute value has no legitimate
use for embedded markup, so a correctly behaved consumer loses nothing, and
the supported path is plain text. **URL-scheme validation is explicitly not
part of what shipped**: brickwork emits `href` values as given, and a caller
passing user-supplied URLs validates them itself.

### Added

- **`_data_table.html`'s empty state can carry an action CTA**
  (icvoss/django-brickwork#185). The empty branch already composed
  `_empty_state.html`, but the include never passed through an action, so a
  consumer wanting "No properties yet" plus an "Add your first property"
  button had to bypass the built-in empty state and wrap the table in a
  separate `_empty_state.html` include. Two new optional context variables,
  `empty_action_href` and `empty_action_label`, close the gap: supply both
  and the empty state renders the same real `<a class="bw-btn bw-btn--primary">`
  anchor `_empty_state.html` always has, keyboard-reachable and labelled with
  no extra wiring. Supplying neither (or only one) renders exactly what the
  empty branch always rendered; this is a purely additive, backwards
  compatible change. The naming matches `_ranked_list.html`'s own
  `empty_action_href`/`empty_action_label` passthrough, so the convention is
  now the same across both components.

- **ESLint guards the a11y Playwright specs against unawaited async assertions**
  (icvoss/django-brickwork#276). `npm run a11y:lint`, wired into the CI
  `a11y-gate` job, adopts `eslint-plugin-playwright` scoped to
  `a11y/**/*.spec.mjs` only. It bans the `toThrow`/`not.toThrow` matchers
  outright, since `expect(async () => {...}).not.toThrow()` is a
  synchronous check on an async callback that can never fail: the
  unawaited work inside leaks past teardown and surfaces later as
  `Error: page.evaluate: Test ended`, which reads as infrastructure flake
  rather than the assertion bug it is. `missing-playwright-await` and
  `valid-expect-in-promise` catch the related missing-`await` and
  unreturned-`.then()` shapes.

- **Announced late: four capabilities that shipped in 3.13.0 and were never
  named in its release notes** (icvoss/django-brickwork#361). `3.13.0`'s
  `### Added` section carried a single entry, about a `bw_dropdown`
  docstring, and named none of the following. They have been installable
  since `v3.13.0` on 2026-08-28; only the announcement is new here, and
  nothing about their behaviour has changed. A consumer already on 3.13.0
  has had them all along.

  - **The chart token vocabulary** (ADR-082): `--bw-color-chart-1` through
    `--bw-color-chart-8` for categorical series, plus
    `--bw-color-chart-axis`, `--bw-color-chart-axis-label`,
    `--bw-color-chart-grid`, `--bw-color-chart-tooltip-bg`,
    `--bw-color-chart-tooltip-border` and `--bw-color-chart-tooltip-text`.
    Token names are public API under the versioning contract above.
  - **`{% bw_sparkline %}`** (`_sparkline.html`): an inline trend
    geometry, deliberately geometry rather than a chart.
  - **`{% bw_chart_mount %}` and `_chart_card.html`**: the chart card
    chrome (frame, legend, loading, error and empty states) and the mount
    point a charting library attaches to. `_chart_card.html` extends
    `_card.html`, so its `title` is a **block, not a context variable**:
    passing `title="X"` through `{% include %}` is discarded silently and
    renders untitled, with no error even under `DEBUG`.
  - **`_trend_indicator.html`** (VIZ-017): the stat tile's trend caption as
    a standalone partial, consumed via `{% include %}`. It renders a
    directional glyph plus a visually hidden word ("increased" /
    "decreased" / "unchanged") that a consumer cannot override, so `trend`
    is the direction the number moved, never a judgement about whether that
    is good news. A falling cost is `trend="down"` with the judgement put
    in `trend_label`; conflating the two makes a screen reader announce the
    opposite of what a sighted reader sees.

  The cause was not a mis-assembled section. `scripts/assemble_changelog.py`
  never ran for the release: the release commit (`0682459`) inserted a
  `## [3.13.0]` heading above content that had accumulated under
  `## Unreleased`, changing two lines in `CHANGELOG.md` and consuming no
  fragments. Three of the four capabilities had written no fragment at all;
  `changelog.d/trend-indicator.added.md` had, and survived the release
  untouched, which is what made the omission visible. The publish gate
  greps only for a `## [<version>]` heading, which a hand-written heading
  satisfies, so nothing downstream could catch it.

- **`{% bw_chart_data_table %}` (CHT-012/CHT-013): the chart's accessible
  fallback table, rendered as a sibling of the mount rather than inside it.**
  Renders `caption`, `columns` and `rows` as a plain semantic table (a real
  `<caption>`, `<th scope="col">` column headers, `<th scope="row">` row
  headers), so the series a canvas or SVG plots reach assistive technology as
  data rather than as one opaque graphical object. `data_table_mode` is a
  closed, validated vocabulary of `hidden` (the default: visually hidden via
  the clip pattern, never `display: none`, so the table stays in the
  accessibility tree), `toggle` (composing `_disclosure.html`'s native
  `<details>`, so the no-JS floor holds by construction) and `visible` (the
  base state, emitting no wrapper). `caption` is required: a fallback table
  with no accessible name is announced as an anonymous grid of numbers.

  The placement is the contract, not an arrangement choice. `bw_chart_mount`
  emits `role="img"`, which makes every descendant presentational, so a table
  rendered inside the mount is unreachable to the assistive technology it
  exists for while still producing valid-looking markup that errors nowhere
  and passes axe. `_chart_card.html` therefore gains a `chart_data_table`
  block and a `data_table` context variable positioned OUTSIDE
  `.bw-chart-card__mount`, and the nesting is pinned by a structural test that
  parses the render rather than matching strings. This does not resolve
  `icvoss/django-brickwork#326`, which is the separate, still-unserved case of
  an interactive chart with traversable focusable children wanting its own
  role and keyboard story; the sibling placement is what lets this ship
  without widening what `role="img"` means.

  `_data_table.html` is deliberately not reused: its rows are dicts carrying
  stable per-row ids for HTMX swap targeting, and it ships sortable headers, a
  bulk-selection contract, an empty-state branch and a scroll/stack responsive
  contract, none of which an inert transcript wants. Its `definition` variant
  is one entity's key/value facts, not a series-by-category matrix. No new
  token is authored.

- **`{% bw_gauge %}` (VIZ-007/VIZ-010): a radial gauge whose value is always
  readable as text.** Renders an SVG arc for a `value` between `min` and `max`,
  in three fixed sizes (`sm`/`md`/`lg`), with optional `threshold_bands`
  recolouring the arc against the four already-shipped semantic tokens
  (`accent`, `success`, `warning`, `danger`). No new colour token is authored.
  COL-030 is enforced structurally rather than documented: the label falls back
  to the computed percentage whenever `gauge_label` is absent, so there is no
  code path that renders a threshold-coloured arc without its paired visible
  numeric text. Arc geometry is computed in Python and passed as fixed-format
  numbers, so the template never builds a dash string. Adds two dimension
  tokens only (`gauge.diameter.sm/md/lg`, `gauge.stroke-width`).

- **The Data-heavy operations archetype family opens, with a queue and an
  audit trail** (`examples/ops/queue.html`, `examples/ops/audit-trail.html`).
  Both are copy-paste page templates in the established shape: they extend
  `brickwork/shell/app.html`, carry real content so they render from a
  near-empty context, and are deliberately not on the template loader path
  (ADR-056), so you copy them rather than extend them. `docs/CATALOGUE.md`
  previously listed this family as planned and not yet shipped.

  The two pages are structurally different on purpose rather than one table
  page twice. The queue carries triage tabs with counts, a stat row about
  waiting (oldest item, blocked) rather than volume, and a selectable table
  sharing one form with a bulk actions bar, because the bar's buttons submit
  the table's own checkboxes and splitting them into two forms would submit
  nothing. The audit trail has no selection, no row links and no destructive
  actions, because nothing in a trail is actionable; it adds a native
  `<details>` disclosure to expand one entry in place and a ranked list of
  most active accounts. Each page's header states that reasoning, so a
  consumer copying one understands why the shapes differ.

  Status, priority and outcome are badge labels throughout, never colour
  alone, and each header says so at the point of use.

  Known limitation, documented in `queue.html` rather than worked around:
  `_bulk_actions_bar.html` is extends-consumed, so an example cannot fill its
  block with an include. The page documents the small extending template to
  write in your own project and marks where to include it.

- **Two more archetypes for the Data-heavy operations family: a printable
  performance report and a period comparison** (`examples/ops/report.html`,
  `examples/ops/comparison.html`). Both are copy-paste page templates in the
  established shape: they extend `brickwork/shell/app.html`, carry real
  content so they render from a near-empty context, and are deliberately not
  on the template loader path (ADR-056), so you copy them rather than extend
  them.

  The report is long-form and narrative-led: an executive summary in prose,
  headline `_stat.html` figures, a regional breakdown table, a
  `{% bw_ranked_list %}` of top accounts, and a methodology section, the
  document someone actually circulates at month end rather than a dashboard.
  The comparison page is table-led: two measured periods set side by side on
  quantitative metrics with deltas, deliberately distinct from
  `sections/pricing/comparison-table.html` (a marketing tick-or-dash grid
  over plan tiers, not a measurement comparison) and built from ordinary
  tables and `_trend_indicator.html` rather than that section's private
  `bw-pricing-comparison__*` CSS.

  Every delta on both pages renders through `_trend_indicator.html`, which
  always pairs its glyph with visually hidden increased/decreased/unchanged
  text, so meaning never rides on colour alone; each page's own header
  documents the trend-direction-versus-good-news trap this pattern is prone
  to getting backwards. Wide tables sit in their own scrollable,
  keyboard-reachable region (`role="region"` plus `aria-label`,
  `tabindex="0"`) so a narrow viewport never scrolls the whole page
  sideways.

- **`_scorecard.html` (VIZ-011/VIZ-012): a responsive grid arranging N
  pre-rendered cards.** Structural, consumed via `{% include %}` with
  `items=` (a list of `{content, span?}` mappings, each `content` a
  caller-rendered card such as a `_stat.html` tile or a `_chart_card.html`
  card, marked safe). Column count steps at `--bw-component-scorecard-columns-base/-sm/-lg`
  (1 -> 2 -> 4 across the shared breakpoints); gap reuses the density-aware
  `--bw-density-stack-gap` token, no scorecard-specific gap is authored. Per
  VIZ-012, `span=2|3|4` widens an individual item via a closed CSS-class
  vocabulary (`bw-scorecard__item--span-<n>`), equal by default. Per CHT-026
  this is the SAME grid a dashboard composes stat tiles and chart cards
  into: it never imports or special-cases either component, so there is no
  chart-specific grid duplicate. Adds one number token family
  (`scorecard.columns.base/sm/lg`) only.

- **`_stat_comparison.html` (VIZ-019/020): a this-vs-last-period KPI tile.**
  Stacks an overline label, the current pre-formatted value, a visible
  previous-period caption (`period_label`, e.g. "vs last month"), and an
  optional trend caption. The delta renders via `_trend_indicator.html`
  internally (VIZ-017), never a second copy of its markup, matching
  `_stat.html`'s own composition. VIZ-020 boundary: brickwork does not
  compute the delta. `current`, `previous` and `trend_label` all arrive
  pre-formatted from the caller, and `trend` ("up"/"down"/"flat") is
  caller-supplied rather than derived from `current`/`previous`, following
  the same rule VIZ-002 already sets for every other trend-bearing
  component in the package. Structural, consumed via `{% include %}`, with
  the same `size="sm"|"lg"` seam `_stat.html` ships (VIZ-027).

- **`_trend_indicator.html` (VIZ-017): the stat tile's trend caption, now a
  standalone reusable partial.** `_stat.html`'s own trend block (VIZ-002,
  BR-BW-TPL-007) always rendered a directional glyph plus a visually
  hidden text fallback ("increased"/"decreased"/"unchanged") whenever
  `trend` was set, refined by an optional `trend_label`, so direction
  never rode on colour alone. That contract was previously reachable only
  inside the whole KPI tile. `_trend_indicator.html` extracts it unchanged
  behind the same `trend`/`trend_label` context, so a table cell or a
  scorecard can render the same accessible trend caption on its own,
  structural and consumed via `{% include %}` exactly as `_stat.html`
  itself is. The extracted root class is `bw-trend`, not
  `bw-stat__trend`: the shipped name is a BEM element scoped to `.bw-stat`
  and carries no meaning outside it. `_stat.html` is unchanged and keeps
  rendering its own `bw-stat__trend` markup; wiring it to consume the new
  partial is a separate, deliberately follow-up change.

### Changed

- **`_stat.html` now renders its trend row via `_trend_indicator.html`
  (icvoss/django-brickwork#334).** One implementation instead of two: the
  accessibility contract (BR-BW-TPL-007, AC-BW-073/074) that a directional
  glyph always pairs with visually-hidden text, colour being reinforcement
  only, now lives in one place rather than being duplicated between the tile
  and the extracted partial.

  **The rendered element carries additional classes.** It now emits
  `bw-trend bw-trend--<direction> bw-stat__trend bw-stat__trend--<direction>`
  where it previously emitted only the `bw-stat__trend` pair.
  `bw-stat__trend` and its modifiers are **retained as live aliases**, not
  deprecated and not removed, and the package still styles all four, so a
  stylesheet selecting either family keeps working. The modifiers are
  retained deliberately alongside the base: the base carries layout and the
  modifiers carry the colour, so a consumer overriding trend colour selects a
  modifier, and retaining only the base would break exactly the override
  these classes exist to enable.

  The one consumer affected is an exact-match selector such as
  `[class="bw-stat__trend bw-stat__trend--up"]`, which is legal but unusual
  and no longer matches. A normal `.bw-stat__trend--up` selector is unchanged.

### Fixed

- **Wired the dead `--bw-text-*-family` tokens, removed the rest** (icvoss/django-brickwork#288). Three roles (`heading-md`, `heading-sm`, `overline`) defined a `family` token that no rule consumed: a consumer setting it saw no effect. Every rule that already binds that role's size, weight or line-height now also binds `font-family`. Three roles (`body-lg`, `body-sm`, `label`) never had a consuming rule and were never meant to: body copy deliberately inherits the sans stack from `.bw-body`, so their `family` token is removed rather than wired. A brand wanting a different label face overrides `--bw-font-family-sans`. `--bw-text-code-family` remains defined but unwired: the `code` role's two rules (`.bw-prose code`, `.bw-prose pre`) bypass the role layer entirely and read the raw `--bw-font-family-mono` scale step, which is a different defect from the false affordance this fix addresses and is tracked as icvoss/django-brickwork#293.

- **Status text (`--bw-color-X-fg` for danger/success/warning/info) now tracks `--bw-color-surface`, and is independent of `--bw-color-fg`, instead of mixing toward a fixed black or white** (icvoss/django-brickwork#289). Through 3.12.0, `X-fg` was a constant mix toward literal black in light mode (white in dark), while the `X-subtle` background it is most often painted on mixed toward `--bw-color-surface`. Because `--bw-color-surface` is a documented, load-bearing, brand-overridable token, an ordinary customisation, darkening surface with no status colour touched at all, silently dropped `warning-fg` and `success-fg` below WCAG AA: the shipped default measured only 4.68:1 against a 4.5:1 requirement, and any surface darker than roughly `oklch(0.986 ...)` failed outright. An initial fix mixed light `X-fg` toward `var(--bw-color-fg)` (the theme's own ink) instead of black, which closed that gap but opened an equivalent one: `--bw-color-fg` is itself one of the seven load-bearing tokens this package's own BRANDING.md tells every brand to author, so an ordinary, documented `fg` override (no surface or status colour touched) could silently drop status-text contrast the same way (a light `fg` override to `oklch(0.95 0.01 265)` measured `danger-fg` on `danger-subtle` at 3.55:1). **The shipped fix mixes `X-fg` toward a new, dedicated `--bw-color-status-fg-ink` token** instead, defaulting to the same ink `fg` defaults to but never moved by an `fg` override: status-text contrast now tracks surface exactly as before, and is unaffected by `fg`. This holds AA against both `X-subtle` and plain surface for `--bw-color-surface` overridden anywhere down to a conservative published floor of lightness 0.94 (measured worst-family crossing 0.9390), independently of any `--bw-color-fg` value; `render_brand_css()`'s check also re-resolves against an overridden status base or an overridden `--bw-color-status-fg-ink` itself, so an extreme value in either raises the same way a surface override does. What it does not, and cannot, check is a literal you author directly for `--bw-color-X-fg` or `--bw-color-X-subtle`, which bypasses the derivation the check verifies; that needs its own verification the same way `fg-on-accent` does. Dark `danger-fg`'s mix constant is tightened from 78% to 73% toward white for the equivalent plain-surface case (`.bw-account-menu__item--danger`), holding to a dark-surface lightness ceiling of 0.29 (a correction of the originally published, unverified "up to 0.35"); warning, success, and info already held at 78% and are unchanged. **Consumer-visible change:** if you override only `--bw-color-surface` (or a status base) and rely on the shipped default status text colours, those colours shift slightly, all four families measure roughly 5.3-5.8:1 against their `-subtle` background at the package default surface, up from 4.67-5.84:1, a small, deliberate increase in headroom, not a regression. If you have hand-authored `--bw-color-X-fg` directly, your override is unaffected: derivation is always the default, never a lock. The token manifest (`token-manifest.json`) gains a `contrastPairs` section declaring BOTH backgrounds `X-fg` is actually painted on (`X-subtle` and plain `surface`, distinct from `loadBearing` since none of the three need be brand-authored), and `render_brand_css()` now checks both even when your override touches only `--bw-color-surface` or a status base, with neither derived token named explicitly, catching the exact silent-failure pattern this issue reported.

- **Wired the `code` type role** (icvoss/django-brickwork#293). `.bw-prose code` and `.bw-prose pre` bypassed the role layer and read raw scale steps, so the `code` role's tokens were shipped, documented as overridable, and read by nothing. Both rules now consume the role: `--bw-text-code-family` (both), plus `--bw-text-code-size` and `--bw-text-code-line-height` (the block rule). Overriding the `code` role now changes the render, which it previously could not. **If you size your code blocks by overriding `--bw-text-body-sm-size`, override `--bw-text-code-size` instead.** `.bw-prose pre` previously took its font size from the `body-sm` role, so it moved whenever you retuned small body copy; it now follows the `code` role, which does not reference `body-sm`. That override is silently dropped rather than erroring, so it is worth checking even though nothing looks different at package default. Overrides of `--bw-font-family-mono` and `--bw-font-line-height-normal` are unaffected: the role's family and line-height tokens still reference those scale steps, so setting either continues to reach code blocks. Renders identically at package default in both light and dark.

- **`npm run a11y:lint` no longer walks into a local Python virtualenv** (icvoss/django-brickwork#313, duplicate #335). In ESLint's flat config, the `files` key on a rules block scopes which rules apply to a matched file, not which files ESLint discovers, so `eslint.config.mjs`'s `files: ["a11y/**/*.spec.mjs"]` never narrowed the walk itself. A contributor with a `.venv` checked out locally (the umbrella setup's own convention) hit errors from Django's vendored admin JS and a parse failure on `i18n_catalog.js`, a Django template rather than JavaScript that no parser configuration can accept. CI stayed green throughout only because its runner never has a local venv to walk into, so the gate was red locally and green in CI for anyone following the documented setup. `eslint.config.mjs` now carries a separate `ignores`-only block (`.venv/**`, `venv/**`, `env/**`) that governs discovery; the `files` key is unchanged and continues to scope the rule set to `a11y/**/*.spec.mjs`. `eslint.config.mjs`'s header comment and `CONTRIBUTING.md`'s "Accessibility spec linting" section are corrected to describe this distinction.

- **Two comparison claims in the 3.12.0 release notes were not verifiable
  when published; both are corrected in place with a marked note rather than
  silently rewritten** (icvoss/django-brickwork#315). The `bw_ranked_list`
  entry's claim that its empty-state passthrough matched what
  `_data_table.html` "already uses" was false at the `v3.12.0` tag:
  `_data_table.html` passed only `variant`, `heading` and `body`, and gained
  the matching `empty_action_href`/`empty_action_label` passthrough
  afterwards, in icvoss/django-brickwork#317, closing icvoss/django-brickwork#185.
  The `bw_theme_switch` entry's claim that its new 24x24 tap-target floor
  matched what "every other interactive control in this package already
  meets" was asserted while the package's own tap-target sweep exempted
  `.bw-toggle` and `.bw-listing-list__link`; this one needed no wording fix,
  since icvoss/django-brickwork#323 has since closed both exemptions (issue
  #316) and the claim now holds. `CONTRIBUTING.md` and `changelog.d/README.md`
  gain a rule: a fragment should not assert the current behaviour of a
  component the change does not touch, since that half of the claim is
  recalled rather than checked by the work in front of the author.

- **`.bw-toggle` and `.bw-listing-list__link` now clear the WCAG 2.5.8 24x24
  tap-target floor; both were previously exempted from the sweep that would
  have caught the shortfall** (icvoss/django-brickwork#316). Measured at
  375px both were undersized in every fixture and both themes: the toggle
  switch rendered 36x20 (4px short), the listing title link rendered
  231x17/216x17/317x17 depending on entry (7px short). **This is a visual
  layout change, not a silent internal fix.** `.bw-listing-list__link` now
  takes `min-block-size: 1.5rem` and `display: block` (the same pattern as
  `.bw-data-table__row-link`, #208): a row's title link grows from 17px to
  24px, which adds up to 7px to the stacked layout below the `sm` (40rem)
  breakpoint, where the row height is the link-and-summary column rather
  than the thumbnail; above `sm` the thumbnail column already governs row
  height and absorbs the change invisibly. `.bw-toggle` keeps its 20px-tall
  visible track (a deliberate fixed-shape switch proportion, not
  incidental line-height, so it is not grown) and instead grows its own
  hit area to 24px tall via the input's `block-size`, with the track drawn
  independently on `::after` so the visible proportion is unchanged; a
  settings row using the standalone `{% bw_toggle %}` tag grows 4px taller
  as a result. Both changes hold across all three densities and both
  themes. The two exemptions are removed from `TAP_TARGET_EXEMPT_SELECTORS`
  in `a11y/axe.spec.mjs`; the remaining four are now documented in place
  with their own load-bearing reasons, including that `.bw-dropzone__input`
  measures 1x1 (not 0x0, so the sweep's own zero-size filter does not make
  it redundant) and that `a:not([class])` is currently suppressing 74
  undersized consumer/testapp links, which is sound but worth knowing.

- **The changelog claim rule now says to cite what landed, not the issue that
  asked for it** (icvoss/django-brickwork#347). The rule adopted under
  icvoss/django-brickwork#315 told an author to "cite the issue or ADR that
  established the convention", and an issue number names a request rather than
  a change: a reader following it cannot tell whether the thing landed, or in
  what form. That failure is easy to miss because an issue citation looks like
  a citation, having a number that resolves to the right subject while being
  unable to answer the question the reader is asking. `CONTRIBUTING.md` and
  `changelog.d/README.md` now say to cite the merge commit, the PR, or the tag
  a change shipped in, and keep the issue or ADR citation for the case it is
  right for, a claim about a convention rather than about code.

- **`bw_button` and `bw_dropdown` no longer honour a `mark_safe`'d `aria_label`
  or `trigger_label` in attribute position, closing a break-out that could
  land a live event handler** (icvoss/django-brickwork#349). `aria_label` on
  `bw_button` (all three root branches) and on `bw_dropdown`'s trigger and
  panel landmark, and `trigger_label` where it names the panel landmark when
  the trigger is not icon-only, are rendered only into an `aria-label`
  attribute, never into markup. Both previously ran through the same
  `conditional_escape`-based helper text-position accessible names use, which
  honours a `SafeString`'s `__html__` marker: a caller-supplied
  `mark_safe('a" onclick="alert(1)')` closed the attribute's quote and added a
  live `onclick` to the element. Attribute-position accessible names now go
  through a separate, unconditional `escape()` (never `conditional_escape`),
  matching this package's existing rule for every other attribute-value seam
  (`bw_data_attrs`, `bw_chart_mount`, `bw_icon`'s `label`). `trigger_label` is
  rendered in both text position (the visible trigger label) and attribute
  position (the panel landmark's fallback name) from the same argument, so the
  tag now carries the two independently: the text-position value keeps the
  existing `mark_safe` pass-through, and a second, attribute-only value is
  escaped separately for the landmark. **Accepted cost, not a defect:** an
  accessible name that is a `mark_safe`'d or `format_html`-produced
  `SafeString` is escaped like any other value in attribute position, so its
  entities are escaped again there, so a screen reader announces the literal
  characters `&amp;` rather than `&` (browsers decode entities in an attribute
  value before assistive technology reads it). The same value still renders as
  markup at the text-position site, which is why the tag carries two values
  rather than one: unifying them would either reintroduce the break-out or
  strip markup the text site is meant to render. The supported path for an
  attribute-position accessible name is plain text; the trade is against
  script execution, and it is not close.

  **What this does not cover.** The same defect class, a consumer-supplied
  value reaching an HTML attribute where auto-escaping does not fire for a
  `SafeString`, exists at further sites beyond the three fixed here, including
  attributes that are not accessible names. Those are measured and tracked
  separately in icvoss/django-brickwork#358.

- **`{% bw_chart_mount %}` no longer raises `AttributeError` for a non-str
  `aria_label=`/`aria_describedby=`** (icvoss/django-brickwork#351). Both
  arguments were stripped with a bare `.strip()`, which only `str` has, so an
  int, a model instance, or any other ordinary `__str__`-able value raised
  `AttributeError` instead of rendering. Both are now coerced with `str()`
  before stripping, so `aria_label=some_count` and
  `aria_label=some_model_instance` render their string form like any other
  template value.

  **A `SafeString` (`format_html()`, `mark_safe()`, a model property marked
  safe) is not a supported input for `aria_label=`/`aria_describedby=`,
  because an accessible name is not markup.** Escaping at this seam is
  unconditional `escape()`, including for a `SafeString`, since nothing
  distinguishes a `SafeString` carrying pre-escaped entities from one
  carrying an attacker-supplied, attribute-breaking payload
  (`mark_safe('a" onmouseover="alert(1)')`), and honouring the marker to
  avoid the former would also honour it for the latter, a real break-out.
  The accepted cost: a `SafeString` accessible name is escaped a second
  time, so a screen reader announces the literal entity text (`&amp;`)
  rather than the intended character. Pass plain text instead
  (`aria_label="Tom & more"`), which escapes exactly once and announces
  correctly; this is unchanged from before this fix.

### Removed

- **Removed seven dead `--bw-text-*-tracking` tokens** (icvoss/django-brickwork#312). `heading-md`, `heading-sm`, `body-lg`, `body-md`, `body-sm`, `label` and `code` each defined a `tracking` token that no rule consumed: setting it changed nothing. If you overrode one of these seven, the override already had no effect and continues to have no effect, but the token itself no longer exists, so a typo or a stale override in your brand stylesheet is now visibly an unknown custom property rather than a silently inert one. `--bw-text-heading-lg-tracking` and `--bw-text-caption-tracking` are unchanged: both are read by `shell.css` to hold `letter-spacing` at `0em` against an inheriting ancestor, and remain overridable. `--bw-text-heading-display-tracking`, `--bw-text-heading-2xl-tracking`, `--bw-text-heading-xl-tracking` and `--bw-text-overline-tracking` are unchanged; each carries a real typographic value (`tight` or `wider`) and is read by its role's rules. `--bw-text-body-lg-weight` and `--bw-text-code-weight` are also unchanged, decided separately on their own merits.

## [3.13.0] - 2026-08-28

### Fixed

- **Accessible-name stripping (#327) raised `AttributeError` on a non-`str`
  value and double-escaped an already-safe one** (icvoss/django-brickwork#330).
  `#327`'s whitespace-only fix called `.strip()` directly on `bw_icon` label,
  `bw_button` `aria_label`, `bw_toggle` label, `bw_dropdown`
  `aria_label`/`trigger_label`/item `label`, and `bw_tabs` tab `label`. Two
  regressions followed: an int, a model instance, or any other
  `__str__`-able value (ordinary through `{% bw_toggle some_obj id="x" %}`)
  raised `AttributeError`, since only `str` has `.strip()`; and a
  `SafeString` value (from `format_html`, a model property, or any helper
  returning pre-escaped HTML, the same realistic sources #329 names) lost
  its `__html__` marker on `.strip()`, since `str` subclass methods do not
  preserve the subclass, so the template's own auto-escaping then escaped it
  a second time and visibly corrupted the rendered text. The four
  inclusion-tag/dict-field sites now coerce and strip via
  `conditional_escape()` before re-marking the result safe, which fixes both
  at once without marking an ordinary, never-safe string as safe (a plain
  string is escaped exactly as before). `bw_icon`'s label needed only the
  non-`str` coercion: it is separately, explicitly `escape()`d before
  reaching the output markup, so losing `__html__` there was never a
  double-escape risk.

- **`{% bw_icon %}` now escapes `css_class`/`label` with `escape()` rather
  than `conditional_escape()`** (icvoss/django-brickwork#329). Both are
  attribute values, never markup, but `conditional_escape` honours
  `__html__`, so a `SafeString` passed as either argument rendered
  verbatim instead of being escaped. A `css_class` of
  `mark_safe('a" onmouseover="alert(1)')` closed the `class` attribute's
  quote and landed a live event handler on the rendered `<svg>`, exactly
  the ADR-083 break-out class. A plain string was always escaped
  correctly and is unaffected; only a caller passing a `SafeString` (from
  `format_html`, a model property, or any helper returning pre-escaped
  HTML) was exposed.

- **Whitespace-only accessible names are no longer accepted as accessible
  names** (icvoss/django-brickwork#327). `bool("   ")` is `True`, so every
  hard-required accessible-name check in the package that tested plain
  truthiness accepted a label/aria-label consisting only of spaces, which
  is invisible to every screen reader. `{% bw_icon %}` `label`, `bw_button`
  `aria_label`, `bw_dropdown` `aria_label`/`trigger_label`/item `label`,
  `bw_tabs` tab `label`, and `bw_toggle` `label` now strip the value before
  testing it, matching `bw_chart_mount`'s existing `aria_label` handling
  (0.10.0). A whitespace-only value now raises `TemplateSyntaxError`
  instead of silently rendering an unnamed control; a real name with
  incidental leading/trailing whitespace (`"  Save  "`) is cleaned to
  `"Save"` rather than rejected. `bw_icon(decorative=True, label="   ")`
  is now accepted as decorative (the label is stripped before the
  decorative-vs-meaningful pairing is tested), where it previously raised
  a spurious "pass either decorative=True OR a label, not both" error.
  `bw_dropdown` menu-item `key`/`bw_tabs` tab `key` are untouched: `key`
  is already guarded by an id-safe token pattern that rejects whitespace
  outright.

  **Correction to the claim above:** "whitespace-only names are rejected"
  is not absolute. Stripping is `str.strip()`, which trims per Python's
  `str.isspace()`, matching what CPython treats as blank; it does not strip
  every Unicode character a screen reader or a human eye would call blank.
  U+200B (zero-width space), U+200E (left-to-right mark), U+FEFF (BOM),
  U+2800 (braille pattern blank), U+180E, U+00AD (soft hyphen), and U+2060
  (word joiner) all survive `.strip()` unchanged and reach the accessible
  name as-is: a label of only U+2800 renders `aria-label="⠀"`, passing the
  non-empty check while remaining silent or meaningless to assistive tech.
  Ordinary whitespace is correctly caught, including the accidental case
  most likely to occur in practice (a value pasted from Word or a rich text
  editor, which commonly carries a trailing NBSP, U+00A0): `" "` (U+0020),
  `" "` (NBSP), `"　"` (ideographic space) and `" "` (figure
  space) are all rejected as expected. Filtering the Unicode-blank set is a
  deliberate scope decision left for later, not an oversight; this entry
  exists so the guarantee above is read in the consumer's terms rather than
  as unconditional.

- **`{% bw_button %}` `aria_label` consisting only of whitespace now
  renders with no `aria-label` attribute at all, rather than the
  attribute's original (unstripped) value** (icvoss/django-brickwork#330).
  `aria_label` is optional on `bw_button`'s non-`icon_only` path (only
  `icon_only=True` hard-requires it), so `bw_button(label="Save",
  aria_label="   ")` previously rendered `aria-label="   "` and now strips
  to `""`, which `_button.html`'s `{% if aria_label %}` then omits
  entirely. No error is raised on this path, since `aria_label` is not
  required here; a button that already carries a visible `label` remains
  correctly named by that visible text regardless.

- **Consumer attribute values are now escaped even when already marked
  safe** (ADR-083). `format_html` does not escape a value that is already a
  `SafeString`, by its documented contract, so a consumer value carrying
  `mark_safe` closed the attribute's quote and injected arbitrary live
  attributes onto the component's own element. A value of
  `mark_safe('" role="progressbar"')` rendered a real `role="progressbar"`,
  which is precisely the outcome ADR-083's abstentions argument exists to
  prevent: the seam's name grammar cannot defend it, because the value
  reaches the same markup position. Affected every call site of both
  seams (`_stat.html`, `_data_table.html` rows, `bw_ranked_list` roots and
  rows, `bw_dropdown` items), and both now escape explicitly.

  A consumer holds a `SafeString` routinely, from `format_html`, a model
  property, or any helper returning pre-escaped HTML, without intending
  anything by it. Plain string values were always escaped correctly and are
  unaffected; verified byte-identical rendering for strings, integers,
  `Decimal`, `None`, booleans, lists and lazy translations.

  **Also a behaviour change worth naming separately:** a value implementing
  the `__html__` protocol is now escaped through its `__str__` rather than
  being trusted as pre-rendered HTML. That closed the same injection by a
  second route. If you were relying on `__html__` to emit markup through
  this seam, that never worked as a supported path and now does not work at
  all: this seam carries consumer metadata, never HTML.


- **`{% bw_dropdown %}` item `attrs` no longer accepts `data-bw-*`**
  (icvoss/django-brickwork#305). The reserved namespace exclusion that
  `bw_data_attrs` already enforces for `_data_table.html`, `_stat.html` and
  `bw_ranked_list` had never been applied to `bw_dropdown`'s own `attrs`
  seam, so a consumer could stamp `data-bw-dropdown-item` (or any other
  `data-bw-*` name) beside the package's own reserved hooks on the same
  element, indistinguishable to any later reader of that namespace. It is
  now rejected everywhere the seam exists, matching the rule's existing
  behaviour at every other call site.

- **`bwTooltip` now opens on keyboard and touch focus, not just hover**
  (icvoss/django-brickwork#355). The bubble never opened with the
  component's own documented usage, a real focusable element (e.g. a
  `<button>`) inside the trigger block, per `_tooltip.html`'s own header
  example. Root cause: the component bound `focus`/`blur` directly on the
  trigger wrapper span, but those events do not bubble and the wrapper is
  not itself focusable, so focus landing on the inner button never reached
  the listener; only `mouseenter`/`mouseleave` worked, because those do
  bubble from a descendant. Fixed by binding `focusin`/`focusout` instead,
  which bubble the same way, with `focusout` guarded so the bubble only
  closes once focus genuinely leaves the trigger subtree (checked via
  `event.relatedTarget`), so focus moving between elements inside the
  trigger no longer flickers the bubble shut. Hover behaviour is
  unchanged. **Behaviour change:** if your trigger block contains a
  focusable element, keyboard and touch focus now opens the bubble, as the
  header's "hover AND focus" contract has always documented.

### Added

- **`{% bw_dropdown %}`'s item `attrs` seam is documented** for the first
  time, in the tag's own docstring and in `README.md` beside the equivalent
  `data` seam on `_data_table.html`, `_stat.html` and `bw_ranked_list`, so
  the two read as the one rule they now are. The seam has existed since
  0.8.0 with no mention in any docstring, doc page, README or changelog
  entry; that absence is why the narrowing above ships without a
  deprecation window, since nobody could have learned the capability from
  the package's own documentation.

### Changed

- **`{% bw_dropdown %}` item `attrs` now accepts only `data-*` names**
  (ADR-083). Previously the seam accepted any syntactically valid HTML
  attribute name, so a consumer could pass `role`, `aria-*`, `hx-*`,
  `onclick`, `style` or any other attribute onto a rendered dropdown item.
  That protected what the component emits (a browser honours the first of a
  duplicate attribute), but gave no protection at all for what a component
  deliberately withholds, such as `bw_ranked_list`'s own reasoned decision
  not to stamp `role="progressbar"` on each row (VIZ-015): an open seam let
  a consumer add exactly that, uncontested, on any component that reached
  for the same mechanism. The seam is narrowed to the same grammar
  `bw_data_attrs` already enforces (`^data-[a-z][a-z0-9_.:-]*$`, excluding
  `data-bw-*`), so it is now, and can only ever be, consumer-owned metadata
  for the consumer's own JS or htmx to read back. **Breaking**: a call
  passing a non-`data-*` name (including the previously-working `hx-post`)
  now raises `TemplateSyntaxError`. For an htmx interaction on a rendered
  item, author `hx-*` on an element you render yourself (`bw_dropdown`
  renders no id of its own to target), or wait for a named option on the
  component itself (the `_filter_bar.html` `hx_get`/`hx_target` pattern) if
  that need resurfaces.

## [3.12.0] - 2026-08-26

The first Wave 1 data-visualisation component, and a layout-shift fix to the
theme switch that affects any consumer placing it in a visible header.

**What changes for you on upgrade.** If you place `{% bw_theme_switch %}` in a
header, the control now reserves its box before JavaScript runs instead of
appearing after first paint, so the page no longer jumps. Two consequences: a
visitor without JavaScript now sees an invisible reserved space where the
control would be rather than nothing at all, and the `hidden` attribute is gone
from the control's pre-init state, so a CSS selector or test keyed to that
attribute stops matching. The migration is one line and is described in the
Fixed entry below. Nothing else in the public contract moves: option names,
block names, HTMX target IDs, Alpine component names, event names and token
names are all unchanged.

### Added

- **`{% bw_ranked_list %}`, a ranked bar list** (icvoss/django-brickwork#183).
  An ordered list of label/value rows, each paired with a proportional
  decorative bar (a leaderboard or a top-N breakdown), rendered as an `<ol>`
  with visible label and value text and an `aria-hidden` bar rather than a
  per-row `role="progressbar"` (VIZ-015: the bar is one of an N-way
  comparison, not one quantity's progress toward a known target). Bar
  geometry (`basis="max"` default, or `"total"`) is computed in Python
  against a validated closed vocabulary, never built as a percentage string
  in the template; a zero or negative denominator degrades every bar to
  zero-width rather than raising. Rows require `label` and `amount`, and may
  carry a pre-formatted `value`, an `href` (the row becomes a real anchor),
  and consumer-owned `data-*` attributes. `loading=True` renders a skeleton
  row set; an empty `rows` composes `_empty_state.html` at `size="sm"` with
  the same `empty_heading`/`empty_body`/`empty_action_href`/
  `empty_action_label` passthrough `_data_table.html` already uses [corrected,
  see "Correction" note below]. New component tokens
  `--bw-component-ranked-list-bar-thickness` and
  `--bw-component-ranked-list-row-gap`.

### Fixed

- **`{% bw_theme_switch %}` no longer shifts the page when it reveals**
  (icvoss/django-brickwork#272, sev high). The control's root shipped with
  the `hidden` attribute unconditionally, collapsing it to zero footprint
  until `bwThemeSwitch`'s init script revealed it roughly 125ms after first
  paint; every consumer composing the control into a visible header
  inherited the resulting layout shift, measured at CLS 0.16 to 0.19 on a
  consumer's highest-traffic pages. The root now ships with a
  `bw-theme-switch--pre-init` class (`visibility: hidden`, kept in normal
  flow) instead, so the control's real, label-dependent box is reserved from
  first paint; init swaps the class off, changing appearance only, never
  geometry, so the reveal produces no measurable layout shift. Both
  `layout="inline"` and `layout="compact"` share the fix, since both share
  the same root markup. **Behaviour change for existing consumers**: a
  no-JS visitor now gets an invisible reserved box in the header instead of
  no box at all, so a header's total height is no longer zero for the
  control before JS runs; the control itself is still inert and outside the
  accessibility tree without JS, matching the existing no-JS floor (#117).
  **Breaking for consumers whose CSS or tests select the pre-init state by
  the `hidden` attribute**: that attribute is gone, so a selector such as
  `:has([data-bw-theme-switch][hidden])` silently stops matching. The two
  signals are mutually exclusive rather than a preference: `hidden` means
  `display: none`, which is the zero-footprint reveal being fixed here, so
  an attribute-keyed pre-init state cannot reserve a box. The
  `data-bw-theme-switch` hook is unchanged, so the migration is to swap the
  `[hidden]` half for `.bw-theme-switch--pre-init`, giving
  `:has([data-bw-theme-switch].bw-theme-switch--pre-init)`.
  **Also fixed in the same change**: `visibility: hidden` keeps the control's
  descendants at their real geometry (unlike the old `[hidden]` attribute,
  which collapsed them to zero size), which exposed a pre-existing gap in
  `.bw-theme-switch__input`'s own tap-target size, previously masked because
  the raw radios were always 0x0 until JS revealed them. The plain radio now
  carries a 24x24 minimum box (sizing only, no chrome change: the control
  stays deliberately unstyled beyond native fieldset-of-radios), matching the
  WCAG 2.5.8 AA floor every other interactive control in this package already
  meets [see "Correction" note below].

### Correction (added 2026-08-28, icvoss/django-brickwork#315)

Two comparison claims above were not verifiable when this section was
published. The original wording is left in place above rather than rewritten,
so a reader who acted on it can see exactly what changed and why.

- **The `{% bw_ranked_list %}` entry's comparison to `_data_table.html` was
  wrong and is corrected here.** At the `v3.12.0` tag,
  `_data_table.html`'s empty-state composition passed only `variant`,
  `heading` and `body`; it had no `empty_action_href`/`empty_action_label`
  passthrough for the entry to compare against. `bw_ranked_list`'s own
  four-way passthrough (`empty_heading`/`empty_body`/`empty_action_href`/
  `empty_action_label`) is accurate as described. `_data_table.html` gained
  the matching passthrough afterwards, in icvoss/django-brickwork#317,
  closing icvoss/django-brickwork#185, so the comparison is true of the code
  today but was false of the code this release shipped.
- **The `{% bw_theme_switch %}` entry's claim that the 24x24 tap-target floor
  matches what "every other interactive control in this package already
  meets" needs no wording correction, but was not a true universal at the
  time.** `a11y/axe.spec.mjs`'s `TAP_TARGET_EXEMPT_SELECTORS` exempted
  `.bw-toggle` and `.bw-listing-list__link` from the 24x24 sweep when this
  release shipped, so the claim asserted a floor over controls the
  package's own gate declined to check. Unlike the `bw_ranked_list` claim
  above, **this one became true after the fact rather than being corrected**:
  icvoss/django-brickwork#323 brought both exempted components to the floor,
  closing icvoss/django-brickwork#316, so by the time of this note both
  exemptions are gone and the sweep is unconditional. The sentence is
  therefore left exactly as published because it is now accurate, not
  because it was judged not worth fixing: rewording it would make the
  record of what 3.12.0 claimed harder to read, and the claim it made is
  the claim the package now meets.

Root cause and the standing rule that stops this recurring are in
`CONTRIBUTING.md`, "Figures and claims about the codebase".

## [3.11.0] - 2026-08-26

A behaviour and accessibility release, plus gate hardening. The enhanced tag
input no longer shows a committed tag twice: bwTagInput now serialises
committed tags through a hidden carrier input that takes over the floor's
`name`, so the visible floor holds only the tag currently being typed; posts
are unchanged, including uncommitted text at submit, and the commit-on-submit
fold runs for a genuine user-originated submit or `form.requestSubmit()`
(a script calling `form.submit()` directly bypasses this fold exactly as it
bypasses every other submit handler). `{% bw_theme_switch %}` gains
`layout="inline"|"compact"` and `placement` options for a collapsed,
disclosure-based header presentation; the `"inline"` default is unchanged and
pinned byte-identical to 3.10.0, so nothing changes for a consumer who does
not opt in. Marketing header, header actions, footer and breadcrumb nav links
now grow to a 44px touch target on coarse-pointer (touch) devices, routed
through the existing `--bw-size-touch-target-min` token; fine-pointer desktop
rendering is pinned unchanged at 24px, so there is no layout shift for a
mouse or trackpad user. The footer links' touch-target floor is a reversed
position: #208 had explicitly declined to size those links, reasoning that
brickwork did not own the group's layout; this release reverses that and
owns their floor, on the grounds that the package already styles those
anchors' colour and decoration, which is the same claim of ownership a
sizing floor makes. Gate hardening: the blocking a11y gate's fixture
coverage is now drift-gated against the catalogue manifest, the
`docs/POSITIONING.md` canonical claims table is now mechanically re-derived
and drift-gated, and a flaky sortable-persistence gate race is fixed by
waiting on `htmx:afterSettle` instead of a vacuous DOM count.

### Added

- **`{% bw_theme_switch %}` gains `layout="inline"|"compact"` and `placement="start"|"end"`, a collapsed presentation for a header actions cluster** (icvoss/django-brickwork#235). The stock control renders three fieldsets side by side, which wraps onto its own line in a content-heavy header before roughly 1240px and, at phone width, presents as bare radios measuring as little as 53x21px, well under the 44px touch-target floor. `layout="compact"` (opt-in; the default `"inline"` is unchanged, byte-identical to the pre-existing render) wraps the same fieldsets in a native `<details>/<summary>` disclosure, a WAI-ARIA APG Disclosure with no ARIA menu roles, styled on the same dropdown panel tokens `bw_dropdown`/`bw_account_menu` already use, dismissible via the summary toggle, Escape, or a click outside, and never closing on radio selection (a visitor may flip more than one axis in a visit). Every compact option clears the 44px touch-target floor. `placement` (only meaningful with `layout="compact"`; passing it with `layout="inline"` raises `TemplateSyntaxError`) anchors the panel to the trigger's start or end edge. Nothing changes for a consumer who does not pass `layout=`. Unwinds the hand-built `<details>` wrapper brickworkui.com composed around the stock control as a workaround (icvoss/brickworkui.com#69).

- **Marketing header, marketing footer and breadcrumb nav links gain a 44px
  touch target on touch devices** (icvoss/django-brickwork#242). These links
  already met the WCAG 2.5.8 AA 24px floor (#208); on a coarse-pointer
  device (`@media (pointer: coarse)`) they now also meet the WCAG 2.5.5/
  platform-HIG 44px bar, routed through the existing
  `--bw-size-touch-target-min` token rather than a new hardcoded value.
  Fine-pointer desktop rendering is unchanged: the larger target only
  applies where the primary input is imprecise, so no layout shifts for a
  mouse or trackpad user.

### Fixed

- **The a11y gate's fixture coverage is now drift-gated against the catalogue
  manifest** (icvoss/django-brickwork#226). The blocking a11y gate ran over a
  hand-maintained fixture list with no check that it stayed complete: a new
  catalogue item could ship with no fixture rendering it and go unnoticed
  until a review caught it, which happened twice (a visual surface before
  3.6.0, then `bw_theme_switch` in the W0.4 slice). A new drift test
  (`tests/test_a11y_fixture_coverage.py`) now asserts every shipped shell,
  component and section has at least one fixture, and that archetype coverage
  stays auto-discovered from the manifest rather than hand-listed; it found
  two components with no fixture at all (`component/search`,
  `component/spinner`, both of which said so in their own documentation
  comments), now fixed with a new `search-<theme>.html` fixture. Consumer
  terms: no behaviour change; the a11y gate's coverage of the shipped
  component set is now mechanically verified rather than trusted, so a future
  component cannot ship with untested markup.

- **Enhanced tag input no longer displays committed tags twice**
  (icvoss/django-brickwork#237). Committing a tag showed it both as a chip
  and as comma-joined text in the still-visible floor input. bwTagInput now
  serialises committed tags through a hidden carrier input, which takes over
  the floor's `name`; the visible floor holds only the text of the next tag
  being typed. Form posts are unchanged, including text left uncommitted
  (no Enter or comma pressed) at submit time, which is still folded into the
  posted value.

  The commit-on-submit fold runs on a genuine, user-originated form
  submission or a script's own `form.requestSubmit()`, both of which fire
  the form's `submit` event. Calling the DOM `form.submit()` method
  directly does not fire a `submit` event, so it bypasses this fold exactly
  as it bypasses every other submit handler and the browser's own
  constraint validation; a consumer calling `form.submit()` programmatically
  is responsible for committing any uncommitted buffer text itself first.

  A second `init()` on the same component root (an Alpine re-mount, or a
  content-only htmx swap that keeps the root) no longer wipes committed
  chips or creates a second, wrongly unnamed carrier: it now re-syncs from
  the existing carrier's value instead of repeating the takeover
  (icvoss/django-brickwork#244).

- **`docs/POSITIONING.md`'s canonical claims table refreshed and drift-gated**
  (icvoss/django-brickwork#240). Section 5's table was hand-counted at 3.7.0
  and had gone stale by 3.10.0, worst on the component count (39 claimed
  versus 40 shipped, after `bw_theme_switch` landed in 3.9.0). Consumer
  marketing copy anchored to this table could inherit that rot silently. All
  values are now mechanically re-derived against the shipped code, and the
  mechanically derivable rows (kind counts, the core/marketing split,
  overridable token count, version, Alpine registrations, template tag
  registrations, archetype fixture count) are covered by a new drift test
  (`tests/test_positioning.py`), so a future edit that leaves the doc and the
  code disagreeing fails CI instead of shipping quietly.

## [3.10.0] - 2026-08-25

A documentation and catalogue-accuracy release: every one of the 87 shipped
catalogue items now documents its states, accessibility contract and
responsive behaviour in a parseable format the consuming site's gallery
parser reads directly, alongside two correctness fixes in the shipped
examples and the generated catalogue manifest. No template, CSS or JavaScript
runtime behaviour changes for an existing consumer on upgrade.

### Added

- **Every catalogue item's docSource now documents its states, accessibility contract and responsive behaviour, in a parseable format** (icvoss/django-brickwork#234). Previously each shipped shell, component, section and archetype carried freeform prose plus a `Required context`/`Optional` block in its leading `{% comment %}`; nothing named its states, what the blocking a11y gates actually verify for it, or its breakpoint behaviour, and 46 of 87 items had no accessibility-flavoured prose at all. Every item's leading comment now carries three line-leading labels, `States:`, `Accessibility:`, `Responsive:`, positioned after any existing context sections, matching the format the consuming site's `docs_app/gallery/docstrings.py` parser expects. Two examples that previously shipped no leading comment whatsoever, `examples/sections/hero/media-behind.html` and `examples/sections/hero/split-media.html`, now carry a complete header including their context contract. A new drift test enforces presence of all three labels on every manifest item, so a future item cannot ship without them. `docs/CATALOGUE.md` documents the convention (section 5a).

### Fixed

- **`app/detail.html`'s breadcrumb region rendered empty** (icvoss/django-brickwork#232). The example passed `items=breadcrumb_items` into `_breadcrumbs.html`, whose documented required key is `crumbs`; Django's silent-variable behaviour meant no error surfaced, so the region rendered a valid, structurally complete `<nav>` with no `<li>` children whatever context a consumer supplied. The include now passes `crumbs=breadcrumb_items`. A sweep of every other example's component include against its target's documented required keys found no other mismatch. `tests/test_examples.py` adds a check that pins, for each example, that its fixture's string values under a fixed set of documented-literal keys (`label`, `heading`, `title`, `quote`, and similar copy fields; see `_LITERAL_TEXT_KEYS`) actually reach the rendered HTML, derived from the existing `_EXAMPLE_CONTEXTS`/`_SECTION_CONTEXTS` fixtures rather than hand-listed per example. It reproduces the breadcrumb defect specifically (a fixture value silently dropped by an include-kwarg mismatch) for that key set; it is not a general claim of protection against every possible rendering defect.

- **`catalogue-manifest.json` marked `examples/base.html` as `requiresContext: true`, though it renders a complete, correct document from an empty context.** `scripts/generate_catalogue_manifest.py`'s `requiresContext` detection flagged `_toast_region.html`'s `{% include ... with placement=bw_toast_position_resolved %}` as context-sourced, but `bw_toast_position_resolved` is bound locally by the preceding `{% firstof bw_toast_position 'top-end' as bw_toast_position_resolved %}`, which always resolves (to the literal `'top-end'` default when `bw_toast_position` is absent) regardless of the render context. The detector now excludes names bound by a template's own `{% firstof ... as %}`/`{% with %}` before checking whether an include kwarg is context-sourced. Compared across all 87 manifest items, this is the only value that changes; `docs/CATALOGUE.md` section 7's "15 of 16 archetypes need context" is corrected to 14 of 16, `app/confirm.html` and `base.html` both rendering empty.

## [3.9.0] - 2026-08-25

Wave 0 of the interface-system delivery plan: the release that makes the
catalogue machine-readable and the width story single-sourced. Breakpoints
become real tokens with the 768px boundary defect fixed, every shipped item
gains a catalogue-manifest entry a consumer can read off the installed
package, the four theming axes get a supported live on-page control, and
every full-page example is now swept by an auto-discovering harness across
all supported widths and both themes in CI. Upgrade notes for existing
consumers: two exact viewport widths change behaviour (768px and 640px, see
Changed and Fixed), the shipped `brickwork.css` is reshaped throughout by
the full Tailwind compile pass (re-baseline any byte-wise diffing; rendering
changes only in browsers without `color-mix()` support), and two
accessibility defects in the shipped examples are fixed at source.

### Added

- **`{% bw_theme_switch %}`, the live root-level axis control** (icvoss/django-brickwork#117,
  owner ruling 2026-08-07/2026-08-25). Every consumer wanting to demonstrate
  brickwork's live `color-mix()` re-theming (switch theme/density/direction
  and the whole page restyles with no rebuild) previously hand-rolled the
  control and its accessibility semantics; this ships a tested one plus the
  documented recipe (docs/BRANDING.md, "A live, on-page axis switch") for
  consumers who want their own. `axes="theme density dir"` by default
  (ADR-060 grammar); `brand` is opt-in only and requires `brands=`, since
  `data-bw-brand` means nothing without an authored `[data-bw-brand=...]`
  stylesheet. The no-JS floor is deliberately "render nothing" rather than a
  working control, since the server-rendered page is already correctly
  themed. Persistence follows the SHL-003 rule already shipped for the
  sidebar collapse: localStorage is the switch's own default, itself
  overridden per-axis by a real `BRICKWORK_THEME_RESOLVER` preference
  (surfaced as the new `bw_theme_locked_axes` context variable), so a client
  default never clobbers a server-resolved one.

- **The archetype-test harness** (interface-system delivery plan, W0.3).
  `tests/test_archetype_harness.py` auto-discovers every full-page example
  (`kind == "archetype"` in the W0.2 catalogue manifest) and proves each one
  renders, in both themes, from `tests/test_examples.py`'s own
  `_EXAMPLE_CONTEXTS` (the same render-context source the existing example
  tests use, never a second, parallel context table), failing loudly by name
  if a new archetype ships with no matching context entry rather than
  skipping it. `a11y/generate_archetype_fixtures.py` renders the same
  auto-discovered set into `a11y/fixtures/archetypes/`, and the new
  `a11y/archetypes.spec.mjs` sweeps every one of them across the full W0.1
  breakpoint matrix (read live off the shipped `tokens.css`'s
  `--bw-breakpoint-sm/md/lg/xl`, per ADR-079 section 6, never hardcoded) in
  both themes, gating on render success, axe WCAG 2.2 AA, no horizontal
  overflow at the smallest supported width, visibly distinct light/dark
  computed styles, the skip-link no-JS keyboard floor, and (dormant until an
  archetype composes one) WCAG 1.4.3 composited contrast for any
  `media_placement="behind"` hero. A new archetype is enrolled in every one
  of these checks by shipping the example and its catalogue-manifest entry
  alone: no harness file is edited.

- **Catalogue information architecture and a new catalogue manifest**
  (interface-system delivery plan, W0.2, plan decision D8).
  `docs/CATALOGUE.md` documents the family/archetype matrix, the starting
  journey (choose a family, choose an archetype, apply your brand, copy or
  extend, connect Django behaviour), and the owner ruling that family is a
  catalogue taxonomy noun only, never a package API identifier (O1). A new
  `catalogue-manifest.json`, generated by
  `scripts/generate_catalogue_manifest.py`, records family, kind, usage and
  doc pointers for every shipped shell, component, section and archetype
  (5 shells, 40 components, 26 sections, 16 archetypes, including W0.4's
  `bw_theme_switch`). It ships as a
  sibling of `template-manifest.json`, never merged into it: catalogue
  taxonomy is descriptive metadata, not a BR-BW-VER-001 semver contract, and
  is free to evolve in minors. The shipped JSON is the public contract; a
  consumer reads it directly off the installed package (the same pattern
  brickworkui.com's own gallery already uses for `template-manifest.json`),
  and this repo's own in-package reader
  (`brickwork.services._catalogue_manifest`) is deliberately internal, so no
  Python identifier carries "family" as public API. Two scoping decisions
  are recorded in `docs/CATALOGUE.md`: the manifest deliberately carries no
  render-input data (most archetypes need a bound Django form or resolved
  nav tree, neither of which is honestly JSON-representable) and no
  per-family planned/wave status (that is roadmap truth read from
  `ROADMAP.md`, not package truth this manifest can regenerate and
  drift-test).

### Changed

- **A page viewed at exactly 640px now gets the wide-side styles**
  (icvoss/django-brickwork#220, ADR-079). The form grid's single-column
  collapse previously applied through 640px inclusive (`max-width: 40rem`);
  the breakpoint-token migration rewrites it as the exclusive `width < sm`,
  consistent with Tailwind's own `sm:` convention, so at that one exact
  width forms move from the stacked single-column layout to the multi-column
  layout. No other width changes behaviour; this was a convention alignment,
  not a bug fix, and pages at 639px and 641px render exactly as before.
- **`dist/brickwork.css` is recompiled through Tailwind's full pipeline**
  (icvoss/django-brickwork#220, ADR-079 section 5a). Introducing the `@theme`
  breakpoint block switches the build from near-passthrough to a full compile
  pass, so the shipped file is reshaped throughout (banner, reformatting,
  merged selectors) and every `color-mix()` value gains an `@supports`
  fallback wrapper (roughly 95 of them): a static baseline declaration sits
  before each `@supports` block, and the `color-mix()` declaration moves
  inside it. For consumers this is behaviourally invisible in any browser
  that supports `color-mix()`; in browsers without `color-mix()` support,
  the previously bare `color-mix()` declaration was invalid and ignored,
  and those browsers now apply the static baseline colour instead, which is
  a rendering change in those browsers. Anything diffing or post-processing
  the shipped CSS byte-wise must re-baseline.

### Fixed

- **`--bw-breakpoint-sm/md/lg/xl` ship as real tokens, replacing 15 hardcoded
  media queries, and fix a live boundary bug** (icvoss/django-brickwork#220,
  ADR-079). SHL-014 ratified `--bw-breakpoint-*` bridged via `@theme inline`,
  which never shipped because the mechanism cannot work: a media query
  cannot resolve `var()`. The tokens are now emitted as literal values in
  `tokens.css` and as a second, plain `@theme` block (not inline) in
  `tailwind-theme.css`, both generated from one new token source
  (`breakpoint.tokens.json`), and the 15 internal call sites across
  `shell.css`, `components.css` and `marketing.css` reference them via
  `--theme()` range syntax instead of a repeated `40rem`/`48rem`/`64rem`
  literal. This also fixes a live defect: `max-width: 48rem` and
  `min-width: 48rem` rules both matched at exactly 768px, so the shell's
  sidebar collapse and `_data_table`'s stack mode could apply at the same
  width another component's desktop layout was already active. At exactly
  768px, exactly one side of the corrected boundary now applies, verified
  by browser measurement. The honest limit:
  overriding `--bw-breakpoint-*` changes a consumer's own Tailwind build,
  not brickwork's already-compiled `brickwork.css`, which changes only on a
  package rebuild.

- **Two accessibility defects the new W0.3 archetype harness caught in the shipped examples, fixed at source.** `examples/base.html` rendered `<title></title>` (WCAG 2.2 AA `document-title`) because its `page_title` block had no default, unlike every other archetype; it now defaults to `Northwind`. `.bw-auth__panel`/`.bw-centred__panel` left plain prose links (`examples/auth/reset.html`'s "Back to sign in" and equivalents) unstyled, so they fell back to the browser's UA blue against the dark theme's surface at 1.75:1 contrast; both panels now theme their links with `--bw-color-accent`/`--bw-color-accent-hover`, matching `.bw-marketing-footer__inner`'s existing `:where(a)` pattern (BR-BW-MKT-002).

## [3.8.0] - 2026-08-25

### Changed

- **Interface-system product contract:** Brickwork now defines its intended
  coverage as the reusable interface design for public sites, product
  applications, data-heavy operations, documentation, editorial publishing and
  transactional journeys. The new `docs/INTERFACE-SYSTEM.md` makes the design
  ownership boundary explicit: consumers retain domain data, rules, permissions
  and integrations, while Brickwork owns reusable foundations, patterns,
  layouts and archetypes. This changes product direction and documentation
  only. It does not claim that every required interface family ships today.

### Added

- **`_empty_state.html` gains a `size="sm"` option** (icvoss/django-brickwork#218,
  ADR-060, STA-019), the in-panel scale for an empty state nested inside a
  card or other bounded container rather than filling a page. At `"sm"` the
  panel takes tighter block padding, the heading becomes optional and, when
  supplied, renders as a `<p class="bw-empty-state__heading">` rather than a
  heading element, no icon renders unless one is explicitly passed, and a
  supplied `action_href`/`action_label` renders as a plain link
  (`bw-empty-state__action-link`) rather than a primary button. The default
  `"md"` scale is unchanged.

### Fixed

- **Pagination accepts a flat duck-typed page_obj** (icvoss/django-brickwork#217).
  `_pagination.html` guarded on `page_obj.paginator.num_pages`, so a view-model
  presenting the same pagination attributes flat (`number`, `num_pages`,
  `has_previous`, `has_next`, `previous_page_number`, `next_page_number`, with
  no nested `paginator`) rendered no controls at all with no error, instead of
  the working navigation a consumer expected. The component now accepts
  `num_pages` either nested (a real `django.core.paginator.Page`) or flat; the
  render-nothing contract for a one-page result or an absent `page_obj` is
  unchanged.

## [3.7.0] - 2026-08-24

One new Alpine behaviour, filed as a substrate gap rather than a feature
request. Three consumers independently needed drag-reorder for a list. All
three built the server side. Exactly one built the client side; the other two
shipped a comment describing the enhancement they intended and never wired it.
That is not three teams making three product choices, it is one missing
primitive worked around twice by documentation and once by implementation.

Two things the working reference implementation did not have, and could not
simply be lifted with. Native HTML5 drag-and-drop is mouse-only, so a keyboard
path is a WCAG 2.2 AA requirement rather than a nicety; and the behaviour
enhances a no-JS floor it never provides, which matters because one consumer
has already shipped a reorder endpoint reachable by no means at all.

### Added

- **Sortable list** (the `bwSortable` Alpine component, `icvoss/django-brickwork#214`):
  drag/keyboard reordering for a consumer-owned list, then a single POST of
  the full ordered id list, matching the wire contract three independent
  consumers had already built server-side (brickworkui, Magmify, icv-cms)
  while only one had ever wired working drag. Filed as a substrate gap after
  the other two shipped a comment describing the enhancement and never wired
  it. `bwSortable` enhances rather than replaces (`BR-BW-HTMX-001`): it
  assumes every item already carries real, independently working move-up /
  move-down submit buttons before any JS runs, and stays inert on a
  JS-disabled page. Keyboard reordering (`Alt+ArrowUp` / `Alt+ArrowDown` /
  `Alt+Home` / `Alt+End` on a roving-tabindex item, an `aria-live`
  announcement of the new position) is the WCAG 2.2 AA requirement the
  native HTML5 drag-and-drop path cannot meet on its own, since drag is
  mouse-only. Persistence goes through `htmx.ajax` (never a bare `fetch`,
  matching `bwCombobox`'s own network convention), swapping the server's
  re-rendered list back in (`outerHTML`) so server truth wins over the
  client's optimistic guess. Ships with `bw-sortable-item` CSS (grab
  cursor, drag-over insertion indicator, dragging-item elevation): the issue
  argued that shipping the behaviour without the affordance just moves the
  "three consumers reinvent the same primitive" defect one layer down, and
  the affordance is generic enough not to be product-specific.

## [3.6.0] - 2026-08-24

A wave of measured accessibility work, plus the enforcement that was missing
behind three claims the package already made.

Four defects, and in every case the more consequential finding was the gate
that let them ship. The mobile sweep existed but was pointed only at marketing
fixtures, so the app shell and the auth shell, the two surfaces with the most
chrome, were never swept. The target-size check was delegated to axe, whose
`target-size` rule reports `incomplete` rather than `violation` for most of
these shapes and never fires on a plain anchor, so controls sat well under the
WCAG 2.5.8 floor with the suite green. `py.typed` promised PEP 561 compliance
to every consumer while mypy ran in no workflow at all, hiding 47 errors,
one of which was a real correctness bug on the accessibility guarantee that is
this package's headline claim.

Every one of those gates is now closed, not just the defects behind them.

**One visible change for existing consumers:** checkboxes and radios grow from
18px to 24px. See the first entry under Fixed for why they could not take the
invisible treatment the other controls did.

### Fixed

- **Three shipped components, plus the package's own documented
  marketing-header composition, rendered interactive controls under the
  WCAG 2.5.8 24x24 target-size floor** (icvoss/django-brickwork#208).
  `.bw-data-table__sort` measured 74x16 at 375px (`inline-flex` with no
  `min-block-size`, so its height was whatever the label's line-height
  gave it); `.bw-data-table__row-link` and `.bw-checkbox` sat under the
  floor too. Widening the sweep found the same missing-minimum shape on
  `.bw-breadcrumbs__link`, `.bw-nav-header__link`,
  `.bw-bulk-actions-bar__select-all`, and
  `.bw-marketing-header__actions > a:not(.bw-btn)` and
  `.bw-marketing-header__nav :where(a)`, the header's own documented "a
  plain link alongside a bw_button" composition (measured 40x21).
  `.bw-data-table__sort`, `.bw-data-table__row-link`, the breadcrumb, nav
  and header links all take a `min-block-size` only: their content already
  centres, so this changes no visual weight. `.bw-checkbox` (and its
  `.bw-radio` sibling, sharing the same rule) had no wrapping label to
  extend the hit area through in either of its two shipped uses (a bare
  input in the data table's select column, and `bw_field_widget`'s
  unwrapped form-field render), so its box grew from 18px to the 24px
  floor instead, with the tick glyph and radio dot scaled to keep the same
  proportion; this is the one visible size change in the set, verified in
  both themes.

  `.bw-toggle` and the marketing footer's link-group default share the same
  missing-minimum shape and were deliberately left unfixed: the toggle is a
  fixed-shape switch that would need its visible proportions changed to
  meet the floor in the one context (`bw_field_widget`) where it has no
  wrapping label, and the footer group's layout is documented consumer
  territory, not brickwork's to size. Both are excluded from the new gate
  with the reasoning recorded alongside each exclusion, not silently
  passed.

- **The app shell's topbar and the auth shell's panel could scroll a 320px
  viewport sideways** (icvoss/django-brickwork#209). `.bw-topbar`'s
  fixed-content children (the drawer trigger, notifications, the account
  menu) had no shrink floor and no wrap, so a long account label (a real
  name or email, not the short "Account" default) pushed the row past a
  narrow viewport with nowhere to give; it now wraps, the same shape #125
  used for the marketing header. `.bw-auth`/`.bw-centred`'s single
  implicit grid track defaulted to `auto`, sized to fit its content's
  min-content width, so unbreakable panel content grew the track past the
  viewport and `.bw-auth__panel`'s own `inline-size: min(28rem, 100%)`
  inherited the oversized `100%` along with it; `grid-template-columns:
  minmax(0, 1fr)` caps the track at the available space, the grid
  counterpart of the `min-inline-size: 0` fix flex items need for the same
  "child refuses to shrink below its content" hazard.

- **`a11y/axe.spec.mjs`'s mobile sweep now covers every fixture, not just
  the marketing ones** (icvoss/django-brickwork#209). The sideways-scroll
  check iterates the fixture directory exactly as the axe loop above it
  already does, rather than naming `sections-*.html` and
  `hero-placement-*.html`; this is why the app and auth shells shipped
  #209 unnoticed; a component named nowhere near "marketing" now gets the
  same floor.

- **`a11y/axe.spec.mjs` now measures the WCAG 2.5.8 target-size floor
  directly instead of trusting axe's `target-size` rule**
  (icvoss/django-brickwork#208). axe reports `incomplete`, never
  `violation`, for most of these shapes and does not fire on a plain
  anchor at all, so the axe gate stayed fully green through every control
  in this release. The same "`incomplete`, not `violation`" gap the
  3.4.0 entry below records for the hero scrim's composited contrast: a
  real defect sitting behind an axe rule that cannot flag it needs a
  direct measurement, not a wider tag set.

- **`SECURITY.md` no longer disclaims the shipping version (icvoss/django-brickwork#206).**
  The supported-versions table named only `1.x` while the package was at 3.5.1,
  telling a security-conscious evaluator the release they were about to install
  received no fixes. Replaced the literal table with a self-maintaining rule
  (current major supported, previous major supported for 6 months after the
  current major's first release) so it does not go stale at the next major.

- **Focus-ring narrowing no longer depends on `assert` (icvoss/django-brickwork#207).**
  `_derive_focus_ring` used a bare `assert` to narrow a `None` contrast ratio;
  `python -O` strips asserts, so under `-O` a `None` ratio reached `min()` and
  raised an unhandled `TypeError` instead of the intended `BrandValidationError`
  on the WCAG 1.4.11 focus-ring contrast path (brickwork#145). Replaced with an
  explicit check that raises the same `BrandValidationError` with and without
  `-O`. Unreachable through `render_brand_css()` today (`_validate()` already
  requires the accent and every focus-relevant surface to be concrete oklch
  before this function runs); guarded anyway so a future internal caller that
  skips that check fails loudly rather than crashing.
- **CI now runs mypy, and the package typechecks clean (icvoss/django-brickwork#207).**
  `py.typed` (PEP 561) and a `[tool.mypy]` config shipped with no CI gate behind
  them; running mypy reported 47 errors across 15 files, none caught before
  release. Added `django-stubs` to the `[dev]` extra (the pair `RELEASING.md`
  already documented but never declared), fixed the real type errors (mostly
  narrowing around Django's lazy translation `Promise` type and a `TypedDict`
  update), and added a blocking `mypy` job to `ci.yml`. Zero errors as of this
  release.

- **README positioning claims corrected against the code**
  (icvoss/django-brickwork#204). The README stated 3.2.0 and 78 accessibility
  fixtures while the package was 3.5.1 with 86 axe-scanned documents (43
  fixtures across light and dark). It also described WCAG 2.2 AA as a "tested
  guarantee": a CI gate cannot guarantee conformance, so the README now states
  the mechanism (what runs, over how many documents, and what else blocks)
  instead. The date picker entry claimed none exists and none ever will, which
  a reader disproves by opening `examples/app/date-range-picker.html`; the rule
  it was describing (BR-BW-INPUT-004) rules out a package-maintained date
  picker component, not the capability, and the entry now says so.

### Added

- **`docs/POSITIONING.md`, the canonical positioning source.** Every
  brickwork-facing surface (README, PyPI description, marketing pages) now
  derives its claims from one document that carries the evidence for each one
  inline, after four documents were found each asserting a different singular
  value for the package. It leads on beautiful defaults proved by the shipped
  examples, and carries the claim-honesty rules that govern any copy written
  from it.

### Changed

- **`PILOT-ADOPTION-BRIEF.md` is now `docs/QUICKSTART.md`.** The file was a
  task brief for a finished pilot round, pinned to 0.3.0 and the private index.
  It is now a short public quickstart that orients a newcomer and routes them
  to `docs/INTEGRATION.md` for greenfield wiring or `docs/ADOPTION.md` for
  migrating an existing UI, rather than restating either.
- **PyPI description states a verification claim, not a design claim.** It read
  "Accessible by construction", which contradicted the README's explicit
  framing of accessibility as tested rather than asserted. It now reads "WCAG
  2.2 AA tested in CI". This reaches PyPI on the next release.

## [3.5.1] - 2026-08-24

A documentation-only release. No template's rendered output changed, no option,
block, tag or token was added or removed, and no behaviour differs from 3.5.0.
There is nothing to integrate: upgrading from 3.5.0 is a version-number change.

Both entries fix the same class of defect, where the text a consumer would
actually follow disagreed with what the package shipped. One made a real
upgrade hazard invisible (a block name read from a newer checkout than your pin
is silently discarded), the other made a shipped example unfindable, which sent
a consumer to file for a component that will never exist.

### Changed

- **Named block headers now state which version introduced each block name**
  (icvoss/django-brickwork#193), for `_card.html`, `_modal.html`,
  `_slide_over.html`, `_alert.html`, `_tooltip.html` and `_empty_state.html`.
  Every concise name (`title`, `body`, `footer`, `header`, `actions`,
  `heading`, `action`, `trigger`, and `_empty_state`'s new `icon`) landed in
  3.4.0; every deprecated prefixed name (`modal_title`, `card_body`,
  `alert_body`, `tooltip_trigger`, and so on) predates it. No template's
  rendered output changed: this is a documentation-only fix.

  Upgrading is, and always was, safe: every concise name has a deprecated
  predecessor still shipped alongside it. The unsafe direction is reading a
  block name from a newer checkout (or newer docs) than the version you have
  pinned. A Django `{% block %}` override that names a block the parent
  template does not define is silently discarded: no error, no warning,
  `DEBUG=True` does not catch it, and `get_template()` only checks parse-time
  syntax, so a consumer pinned below 3.4.0 who fills a concise block name
  read from `main` gets a structurally valid, entirely empty region that
  still passes ordinary template-loading tests. Check the block's own
  version note in the template header against your pin before relying on a
  name.

### Fixed

- **`app/date-range-picker.html` is now listed in both example listings**
  (icvoss/django-brickwork#199). It shipped without ever being added to
  `src/brickwork/examples/README.md`'s file table or `README.md`'s
  enumerated list and page count (which said fifteen; it is sixteen), so a
  consumer had no way to find it short of reading the examples directory
  directly. One filed icvoss/django-brickwork#172 asking for the date-picker
  component `BR-BW-INPUT-004` deliberately never ships, having missed the
  example that answers it. `README.md`'s "Example pages" section now also
  says directly that there is no date-picker component and points at the
  example, and a new test asserts every non-section example on disk appears
  in the examples README's file table, so the next example cannot ship
  unlisted.

## [3.5.0] - 2026-08-22

A wave of composition and accessibility work, plus the ecosystem's first
copy-paste date range picker.

Two themes run through it. Components gained the arrangement and data seams
consumers were hand-building around: a topbar search form, a status-free
stepper mode, `data-*` hooks on table rows and stats, and badges on disabled
nav items. And measurement replaced assumption in the accessibility work: the
tenant focus ring is now derived and verified rather than aliased and hoped
for, and the obsolete hero scrim, whose contrast varied with where text
happened to sit, is gone along with the examples that carried it.

### Added

- `_stepper.html` now supports `mode="sequence"` for ordered, status-free
  stages, and horizontal steppers stack below 48rem rather than overflowing
  narrow viewports (icvoss/django-brickwork#114).

- `{% bw_search %}` adds a reusable, no-JavaScript topbar search form with an
  optional clearable scope chip (icvoss/django-brickwork#155).

- `_data_table` record rows now support a safe `data` mapping for consumer-owned
  `data-*` hooks (icvoss/django-brickwork#184).

- `_stat` now supports a safe `data` mapping for consumer-owned `data-*` hooks
  (icvoss/django-brickwork#186).

- **A complete, accessible date range picker**, as a copy-paste example rather
  than a shipped component (`examples/app/date-range-picker.html`).
  `BR-BW-INPUT-004` is Type Fixed and forbids brickwork shipping a JS
  date-picker widget; `the-wall.md` EXT-006 says a date picker is a SLOT the
  consuming team builds, with brickwork supplying the no-JS base. This is that
  build, written once properly, so the rule stays intact and unamended: no tag,
  no component template, no `frontend/src` JavaScript, no manifest entry.

  Native `<input type="date">` controls are the submitted form controls at all
  times, in single and range mode, so the no-JS floor is the OS date picker
  rather than a parsed text field. Above that: a two-month grid collapsing to
  one at narrow widths, the WAI-ARIA APG keyboard map, min/max bounds, disabled
  dates, a weekday mask, hover and keyboard range preview, swap on inverted
  selection, and presets. Month and day names and the week start come from
  Django's own l10n. Copy it, own it, adapt it.

### Changed

- Published wheels and sdists now include `CHANGELOG.md`, with an artefact-level
  publish check preventing it from being dropped (icvoss/django-brickwork#153).

### Fixed

- Tenant accent overrides now derive a verified focus-ring colour that clears
  3:1 against every surface it can land on, rather than aliasing the accent and
  hoping (icvoss/django-brickwork#145).

  **Breaking for some tenants.** `render_brand_css()` previously accepted a
  non-OKLCH accent (a hex value, say) and simply skipped the contrast check with
  a warning. It now raises `BrandValidationError`, because a ring whose contrast
  cannot be measured cannot be verified, and an unverifiable focus ring is the
  defect this fixes. If you override `--bw-color-accent`, that value and the
  contrast-relevant surfaces (`--bw-color-surface`, `--bw-color-surface-raised`,
  `--bw-color-surface-inverse`, `--bw-color-fg`) must be concrete `oklch()`
  literals. Converting a hex value is a one-line change.

  Overriding `--bw-color-focus-ring` directly is also rejected now: the ring is
  derived from your accent so it stays verified, and a direct override would
  silently reintroduce the unverified case.

- Disabled navigation items now render their existing `badge` value, so a
  consumer can show a visible status such as "Coming soon" without changing
  the item label (icvoss/django-brickwork#168).

- Hero examples now use the shipped `media_placement` contract instead of
  carrying duplicate markup and CSS. This removes the obsolete gradient scrim
  whose contrast varied with the position of text over media
  (icvoss/django-brickwork#170).

- An absent `data` mapping on `_data_table` rows or `_stat` no longer raises
  under Django's `string_if_invalid`. The guard accepted `None` and `""` but
  treated anything else non-mapping as an error, so a consumer running
  `string_if_invalid` had a missing `row.data` resolve to the marker *string*
  and an optional option raise `TemplateSyntaxError`, failing the whole page. A
  string can never be a valid mapping, so it now means "not supplied"; a
  genuinely wrong type still raises.

### Upgrading

Everything is additive except one case, called out in full above: if you
override `--bw-color-accent` through `render_brand_css()`, that value and the
contrast-relevant surfaces must now be concrete `oklch()` literals, and
`--bw-color-focus-ring` can no longer be overridden directly. Both exist so the
focus ring's contrast can actually be measured rather than assumed.

If you copied `examples/sections/hero/media-behind.html` or `split-media.html`,
your copy keeps working: you own that markup. The shipped stylesheet no longer
carries `.bw-hero-behind` or `.bw-hero-split`, so if you copied the markup but
relied on brickwork's CSS for it, move to `_hero.html`'s `media_placement`
option, which expresses the same arrangements as a supported contract.

## [3.4.0] - 2026-08-21

The composition wave. Brickwork's components gained the named blocks its own
specification had promised but never shipped, the block-name contract became
machine-checkable rather than merely documented, and the marketing kit lost
three arrangement gaps that had forced consumers to hand-build sections.

The through-line is ADR-077, ratified during this wave: sections are a contract
tier between components and pages, a tag's private render target never exposes
consumer-facing blocks, and a unit that exists only because a component lacks an
arrangement option is a gap to close, not a section to ship.

### Added

- **Named composition blocks on the SLOT components** (#163). `the-wall.md`
  resolved ten components as SLOT; four shipped include-only with no blocks.
  `_page_header` gains `breadcrumb`, `title`, `title_badge`, `description`,
  `actions`, `tabs`; `_empty_state` gains `icon`, `heading`, `body`, `action`;
  `_disclosure` gains `trigger_meta`; `_hero` gains `eyebrow`, `heading`, `lede`,
  `actions`, `media`. Every block wraps the pre-existing conditional as its
  default content, so a caller using only context variables renders
  byte-identically.

  Four wall bricks were deliberately NOT implemented as blocks. `_dropdown`,
  `_toast`, `_tabs` and `_combobox` are private render targets of their
  `{% bw_* %}` tags: a consumer-facing block would let a caller extend past the
  tag and skip its render-time enforcement (icon-only `aria_label`, variant and
  duration validation, duplicate-key validation, `filter_mode` validation). The
  wall specified the wrong mechanism and was corrected to ARG.

- **The template contract manifest and rename-detection gate** (#164), resolving
  README Open Question 2 and CHK-BLD-005. `BR-BW-TPL-001` made every named block
  semver-public, but nothing enforced it: `AC-BW-010` checked only that a block
  was *documented*, never that its name was *stable*, so a rename passed CI green
  and broke every consumer who had filled it. `template-manifest.json` plus
  `services/template_manifest.py` now mirror the token contract's architecture,
  generated from the compiled template tree, with a gate that fails on a removal
  or rename lacking a deprecation and names the block, its template, and the
  three legitimate ways forward.

- **`media_placement` on `_hero`** (#118, #169): `below` (default), `behind`,
  `beside`, per ADR-057 section 1a. `behind` stacks the media under the copy on
  an inverse surface with a scrim, so a headline can sit over an illustration.

- **`width` on `_cta`** (#173): `contained` (default) and `bleed`, filling in
  ADR-057 section 1a's ratified vocabulary alongside the existing `band`.

- **A `logo` block on `_testimonial`** (#173). The component accepted `logo` only
  as pre-rendered safe HTML a view had to `mark_safe`, which a plain template
  cannot build.

### Changed

- **Thirteen prefixed block names gained concise successors** (#165, #166), per
  ADR-077 section 4: the declaring template is the scope, so a prefix carries no
  information. `_card` gains `header`/`title`/`actions`/`body`/`footer`, `_modal`
  and `_slide_over` gain `title`/`body`/`footer`, `_alert` gains `body`,
  `_tooltip` gains `trigger`.

- **`_empty_state`'s `title` and `description` blocks are deprecated** in favour
  of `heading` and `body`, which match both the context variable and the CSS
  class they wrap. The old names never did.

- **Hero media radius now applies to `img` only**, not `svg` (#118). A photograph
  wants a frame; a diagram or logotype has none to round, and clipping its
  corners damaged artwork the caller drew deliberately.

### Deprecated

- All fourteen prefixed block names (`card_header`, `card_title`, `card_actions`,
  `card_body`, `card_footer`, `modal_title`, `modal_body`, `modal_footer`,
  `slide_over_title`, `slide_over_body`, `slide_over_footer`, `alert_body`,
  `tooltip_trigger`, `empty_state_action`) plus `_empty_state`'s `title` and
  `description`. **All keep rendering, and their behaviour is unchanged.** They
  are removed at 4.0.

### Fixed

- **A contrast defect in the hero `behind` scrim, found by measurement rather
  than by the accessibility gate** (#169). The first implementation used a
  gradient scrim, which makes the contrast ratio depend on where a line of text
  sits, so the guarantee changed with copy length: measured against pale media
  the lede reached only 4.25:1, under WCAG 1.4.3's 4.5:1 floor. A uniform scrim
  makes the floor unconditional; the same worst case now measures 8.32:1.

  axe reports `incomplete` rather than a violation for text over a background
  image, so the accessibility gate was green throughout. A Playwright test now
  measures composited pixels, and was validated by reinstating the gradient and
  confirming it fails.

### Upgrading

Nothing to do. Every change is additive, no existing caller's output changes,
and every deprecated block still renders with its original behaviour.

If you fill any deprecated block name, move to its successor before 4.0. The
rename-detection gate added in this release means a future rename cannot happen
silently.

## [3.3.0] - 2026-08-19

Two themes. The HTMX fragment contract becomes first-class: the data table's
rows are a semver-public partial with a stable swap target, and the 422
form-validation recipe now uses a Django 6.0 template partial instead of a
hand-authored fragment file, so a consumer re-renders shipped markup rather
than rebuilding it and letting the copy drift.

The rest is verification catching what a green suite had been hiding. The
class contract is now checked against every shipped component rather than the
example sections alone (an unstyled default button size had shipped live
behind a passing suite), brand values are validated on the emission path
rather than only their token names, and three a11y defects are fixed that
measurement found and inspection had not: a focus ring below the 3:1 WCAG
2.2 AA floor, disabled link-buttons that were still focusable, and wide
content that scrolled the page sideways.

### Added

- The class contract is now verified against every shipped component, form, nav and
  marketing template, not just the example sections. Previously a class emitted only by
  a component was never checked, which is how an unstyled default button size shipped
  live on every page behind a green suite. Adds 195 cases across 33 templates and their
  documented option vocabularies, with a non-triviality guard so a context that fails to
  populate cannot turn the check into a silent no-op (#137).

- **Django 6.1 added to the CI test matrix**, with the matching
  `Framework :: Django :: 6.1` classifier. The matrix ran 6.0 only while the
  package declares `Django>=6.0` with no upper bound, so 6.1 compatibility was
  asserted but never exercised. The 6.0 floor is unchanged (BR-BW-TPL-004)
  (#158).

- The data table's rows are now a semver-public template partial. A consumer driving
  sort, filter or pagination over HTMX can re-render just the rows from the shipped
  component with `render(request, "brickwork/components/_data_table.html#table_rows",
  ctx)`, or include them cross-file, instead of hand-rebuilding `<tbody>` markup and
  duplicating the selection contract, the `data-label` stacking behaviour and the
  row-link logic. The `<tbody>` carries a stable `id="<table_id>-tbody"` as the swap
  target. This completes the stable-id contract BR-BW-HTMX-005 already makes for rows.

### Changed

- The HTMX 422 form-validation recipe in `docs/INTEGRATION.md` now uses a Django 6.0
  template partial rather than a separate hand-authored fragment file. The form region
  and the page it lives in are one file addressed by fragment name, so the two cannot
  drift, and there is no `partials/` template to keep in sync. The package has mandated
  Django 6.0 since BR-BW-TPL-004, so the previous recipe was teaching a workaround its
  own floor had already made unnecessary.

### Fixed

- `render_brand_css` now validates brand **values**, not just token names. Values are
  interpolated into a stylesheet and CSS has no escaping mechanism for them, so a value
  containing `}` closed brickwork's block and took over the rest of the sheet. That is
  reachable from the documented multi-tenant recipe in `docs/BRANDING.md`, where tenant
  brand values travel from the database into a `<style>` block. Every value is now
  checked against the accepted colour syntaxes (`oklch()`, `oklab()`, `lab()`, `lch()`,
  hex, `rgb()`/`rgba()`, `hsl()`/`hsla()`, `var()` with an optional fallback, and bare
  keywords such as `transparent`) and anything else raises `BrandValidationError`.
  The check is deliberately **not** governed by `validate=False`: that flag skips the
  name and contrast checks only, because emitting an unvalidated value is an injection
  sink however much the caller trusts its data (#133).

- The focus ring no longer aliases `--bw-color-accent` directly. Painted against the
  surfaces it actually sits on, that alias measured 2.53:1 in light and 2.43:1 in dark
  (1.06:1 on a dark card), well below the 3:1 that WCAG 2.2 AA 1.4.11 requires of a
  focus indicator. It now derives from the accent through `color-mix()` in oklab with a
  contrast-safe lightness per theme, so a tenant's brand hue still reaches their focus
  rings while every pairing clears 3:1 (#134).

- A disabled link-button (`bw_button` with `href` and `disabled`) is no longer
  clickable or keyboard-reachable. It kept its `href` with only `aria-disabled="true"`,
  so it announced itself as disabled to assistive tech and then navigated anyway on
  click and on Enter. It now renders a non-navigable `<span>`, following the precedent
  already set for disabled pagination controls, with the visual appearance unchanged
  (#135).

- Wide content inside a card no longer drags the whole page sideways. A card is a grid
  item of the section stack, and a grid item defaults to `min-width: auto`, so a wide
  data table blew out its track and the scroll container inside it never received a
  width to scroll within: a 375px viewport rendered a 749px document. Cards and section
  stack children now carry `min-inline-size: 0`, and the table scroll wrap carries
  `contain: paint` (#136).

- Three components rendered with unstyled elements. A dismissible alert's body had no
  `flex` and its close control no `flex-shrink`, so on a flex row the text collapsed to
  its content width and the dismiss button crowded it instead of sitting at the trailing
  edge. A loading data table's skeleton had no padding while every real cell is inset by
  the row-density tokens, so the loading bars ran flush to the card border and jumped
  inward when data arrived (#137).
- `bw-data-table-wrap--stack` is no longer emitted. It duplicated `bw-data-table--stack`
  on the table under the identical condition, and every stack rule keys off the
  table-level class (#137).

- Front-door documentation now tells one consistent story. The README claimed "stable
  1.x" at version 3.2.0, `pyproject.toml` classified the package as Beta, and
  `docs/ADOPTION.md` described it as pre-1.0 and advised waiting for a 1.0 that had
  long passed. The README also claimed CI runs a "beautiful by default" gate; no such
  gate exists, and that phrase belongs to `docs/DESIGN.md` as a design principle. The
  accessibility claim is kept because it is real, but narrowed from "every component"
  to the 78 rendered fixtures the gate actually covers. Also corrects the marketing
  component count from eight to nine and removes a stale comment in `ci.yml` describing
  the accessibility and frontend jobs as stubbed when both are wired and blocking
  (#138).

## [3.2.1] - 2026-08-09

A fix-only patch. Everything here came out of auditing a consumer against
3.2.0: two shipped classes with no CSS rule behind them, a marketing header
that pushed a 320px viewport sideways, two docstrings still teaching the
pre-3.0.0 option names, and nav typing that made lazy translations
impossible to pass without breaking language switching. No option grammar,
template block, event or token moves.

### Fixed

- **Marketing header no longer overflows a 320px viewport** (icvoss/django-brickwork#125). The header's brand/nav/actions row now wraps instead of forcing the page 6px wider than a 320px viewport. Verified against the layout constraint in an automated 320px sideways-scroll check; a real-browser visual check at 320px is still recommended before relying on the wrapped layout looking right.

- **Two component docstrings documented the pre-3.0.0 option names** (icvoss/django-brickwork#129). `_account_menu.html` documented `align` where the code reads `placement`, and `_card.html` documented `padding`/`bw-card--padding-*` where the code reads `size`/`bw-card--size-*`. Both docstrings now match the shipped ADR-060 spelling.

- **Three shipped classes had no CSS rule: `bw-btn--md`, `bw-field__control`, `bw-card__body`** (icvoss/django-brickwork#130). `bw-btn--md` and `bw-field__control` now carry real rules; `bw-card__body` is documented as an intentionally positioning-only hook. Widened `test_examples.py`'s emitted-class-is-styled check to also cover the shipped component templates that named these classes, not only the copy-paste examples.

- **`NavItem.label` and `NavItem.badge` now accept lazy translations** (icvoss/django-brickwork#131). Both were typed `str`, which mypy rejects for a `gettext_lazy(...)` promise even though that is the correct way to supply user-facing nav text. Widened to `str | django.utils.functional.Promise` (the real runtime lazy-string base class), so no `django-stubs-ext` dependency is needed.

## [3.2.0] - 2026-08-07

The second and final wave of example sections. With `pricing`, `testimonial`,
`faq`, `stats` and `listing`, the catalogue is complete at **26 sections across
nine types**: every variant on the original list, none added to fill a grid and
none dropped. Additive throughout; nothing in 3.0.0's option grammar moves.

The `listing` variants existed to answer a question rather than to fill a row in
a table. A card grid is composed by four of the planned layouts and by this
section type, and the package ships one card with no grid, so the plan
deliberately deferred "should a grid be a component" until two variants had been
written. The answer is no: what the variants share is the ENTRY CONTRACT, not a
layout. A card grid is multiple columns of vertical stacks and a media list is a
single column of horizontal rows, and they have no layout declaration in common.

As in 3.1.0, the defects below were found by the gates rather than by the test
suite, which stayed green throughout. One of them is worth reading even if you
never touch this package: the a11y fixture had been supplying context to exactly
one section, so every other section that needs view data was stacking into the
fixture EMPTY and clearing both axe and the mobile gate while testing nothing at
all. A blank section violates no assertion.

### Added

- **Thirteen more example sections, completing the catalogue's nine types.**
  `pricing` (three-tier, single-plan, comparison-table), `testimonial`
  (single-quote, quote-grid, logo-and-quote), `faq` (single-column, two-column),
  `stats` (inline-band, card-row) and `listing` (card-grid, media-list,
  compact-table) join the four types that shipped in 3.1.0, for 26 sections in
  total. Every one clears the same gates as wave 1: axe WCAG 2.2 AA in both
  themes, the no-JS floor, and no horizontal scroll at 360, 375 or 414px.
- **A card grid is still not a component, now on evidence rather than
  assumption.** The plan deferred the decision until the first two `listing`
  variants existed. They now do, and what they share turned out to be the ENTRY
  CONTRACT (`title`, `summary`, `url`, `meta`), not a grid: the card grid is a
  multi-column layout of vertical stacks and the media list is a single column
  of horizontal rows, and the two share no layout declaration. Promoting a grid
  component would have abstracted the half they do not have in common, so the
  four declarations stay in each example where a consumer can change them.
- **Two sections deliberately take no context where a looping wrapper would
  have.** `pricing/single-plan` includes `_pricing_tier.html` once and `faq/*`
  include `_disclosure.html` once per question, both with flat strings, because
  a consumer copying a static pricing or FAQ band wants to edit words in the
  template rather than wire up a view. Each file documents the list-shaped route
  as the alternative for data-driven content.

### Fixed

- **The a11y fixture rendered every context-taking section empty, so the axe and
  mobile gates were measuring nothing.** `a11y/generate_fixtures.py` supplied
  context to exactly one section (`features/icon-grid`) via an inline
  `if "icon-grid" in name` test, so any other section needing view data stacked
  into the fixture as an empty wrapper and passed every gate while being wholly
  untested. The generator now imports `_SECTION_CONTEXTS` from
  `tests/test_examples.py`, the one place that list is already declared and kept
  exhaustive, and raises rather than writing a fixture if a section renders
  empty. Found by screenshotting the fixture rather than by any test: the
  suite was green throughout, because a blank section violates no assertion.
- **A wide table painted outside its own scroll container, so the PAGE scrolled
  sideways on a phone instead of the table.** `overflow-x: auto` sized and
  scrolled the container correctly (scrollWidth 687 against clientWidth 310 at
  360px) while the table still rendered to its full intrinsic width, putting the
  document 224px past the viewport. Both the pricing comparison table and the
  listing compact table now `contain: paint`, which clips the overflow to the
  container that already owns the scroll. The listing table was not yet tripping
  the mobile gate, so it was fixed as the latent case of the same defect rather
  than left until a longer title surfaced it.
- **Small print in five new sections used `--bw-color-fg-subtle` and failed AA
  contrast** at 2.36:1 against a 4.5:1 requirement. That token is for decorative
  ink whose meaning is carried by adjacent text; every one of these was
  meaningful prose, so they now use `--bw-color-fg-muted` like the rest of the
  kit's captions and notes.

## [3.1.0] - 2026-08-07

The first wave of the examples library: **sections**, the band-sized unit a
real page is actually assembled from, plus the long-form prose floor the blog
and docs layouts to come depend on. Additive throughout; nothing in 3.0.0's
option grammar moves.

The three defects fixed below were all found by a new mobile-first gate that
runs the sections at 360, 375 and 414px in both themes. Every one of them
passed axe and the full test suite beforehand, because nothing in this repo
previously measured viewport width. Two of them were in shipped 1.x code, not
in the new sections.

### Added

- **Example sections: the copy-paste unit is now a band, not a whole page.**
  Thirteen section variants ship under `examples/sections/<type>/<variant>.html`
  across four types (hero, features, cta, content). Previously every example was
  a complete page, so a consumer who wanted a pricing band had to copy a pricing
  page and delete most of it. Sections are package data off the template-loader
  path exactly as the page examples are (ADR-056), and each carries its copy
  inline, so all but one render from an empty context.
- **A long-form prose floor, `bw-prose`.** One class on a wrapper styles bare
  `h1` to `h6`, paragraphs, lists, blockquotes, inline code, code blocks,
  tables, figures and rules, at the 65ch reading measure, entirely from the
  existing text-role and colour tokens. It is the shape a rendered Markdown body
  or a CMS rich-text field actually arrives in: no classes on any child. Every
  descendant rule sits inside `:where()`, so a consumer's own class on any
  element wins without `!important`. Both themes are covered by the token layer
  rather than by theme-specific rules.

### Fixed

- **The hero no longer scrolls the page sideways on a phone.** Three separate
  causes, all found by the new mobile-first gate and all invisible to the
  existing suites. `.bw-hero__copy` sized to its content rather than its
  container, because `.bw-hero` sets `align-items` to something other than
  `stretch`; the display heading was a fixed 3.75rem, at which a single
  unbreakable word ("Documentation") measures 406px and cannot wrap, overflowing
  any viewport narrower than that; and neither had a wrap fallback. The heading
  is now fluid, capped at the display token so a brand retuning the type scale
  still governs the ceiling. A multi-word heading hid this by wrapping between
  words, which is why the shipped marketing pages never tripped it.
- **A code block no longer widens the page it sits in.** The `<pre>` scrolled
  its own overflow correctly while its `<code>` child painted straight through
  the scroll container, so the document itself scrolled horizontally.
- **`.bw-callout--note` had no CSS rule.** It is the default kind and the
  documented spelling, so it rendered unstyled: the
  icvoss/django-brickwork#120 defect class, caught this time by a test that
  asserts every class an example emits exists in the compiled stylesheet.

## [3.0.0] - 2026-08-06

One option name per concept, across every component.

An inventory of all 40 component templates and the 16 registered tags found the
package spelling one concept up to four ways: `variant`/`style`/`intent` for
treatment, six names for arrangement, three for scale, four for a link
destination. The consequence was that knowing one component taught you nothing
about the next, which is the opposite of what a substrate is for.

**Migration is mechanical and the table below is complete.** Rename the option
at each call site; no behaviour changed and no component was removed. There are
no aliases or deprecation warnings, so a missed spelling raises rather than
failing quietly, which is the intended way to find them.

Nothing outside the option names moved: every component, tag, shell, token,
Alpine name, HTMX id and the icon registry are unchanged from 2.0.1.

### Added

- **Every closed option vocabulary is now enforced** (ADR-060 rule 2).
  `{% bw_badge %}` had a documented variant set and no validation at all, so a
  typo emitted a `.bw-badge--<typo>` class that does not exist and failed
  silently; `{% bw_form %}`'s `density` reached `data-density` unvalidated while
  its two sibling arguments on the same tag validated. Both now raise on an
  unknown value.

- **`{% bw_dropdown %}` gains `placement`** (`start` default, `end`), closing
  icvoss/django-brickwork#120. `.bw-dropdown--end` had shipped in every
  consumer's stylesheet since 0.8.0 with no code path able to emit it.

- **A test asserts every documented option value resolves to a real CSS rule**
  (`tests/test_option_vocabularies.py`, ADR-060 rule 3). This is the systematic
  version of the #120 check, and it immediately found three more defects in the
  opposite direction, where a documented DEFAULT emitted a class the stylesheet
  never matched: `.bw-tabs--underline`, `.bw-slide-over--md` and
  `.bw-hero--start` now ship real rules. `.bw-hero--end` is added alongside, so
  the hero's alignment axis is complete (ADR-057 section 1a).

### Changed

- **BREAKING: one option name per concept, across every component** (ADR-060).
  The package spelled one concept up to four ways, so knowing one component
  taught you nothing about the next. Every rename below is mechanical, and there
  are no aliases or deprecation shims: brickwork has no external consumers.

  | Component | Was | Now |
  |---|---|---|
  | `bw_alert` | `variant="error"` | `variant="danger"` |
  | `bw_tabs` | `style=` | `variant=` |
  | `_disclosure.html` | `style=` | `variant=` |
  | `bw_toast` | `intent=`, `action_url=` | `variant=`, `action_href=` |
  | `bw_dropdown` items | `intent` | `variant` |
  | `_card.html` | `padding=` | `size=` |
  | `_account_menu.html` | `align=` | `placement=` |
  | `_toast_region.html` | `position=` | `placement=` |
  | `_modal.html`, `_slide_over.html` | `close_url` | `close_href` |
  | `_data_table.html` | `scroll_container` (alias) | `sticky_header` only |
  | `_cta.html` | `no_tint=True` | `band="plain"` (default `"tint"`) |
  | `_hero.html`, `_cta.html` | `primary_cta_url`, `secondary_cta_url` | `*_cta_href` |
  | `_pricing_tier.html` | `cta_url` | `cta_href` |

  `bw_alert`'s `"error"` was the sharpest case: every sibling component and the
  whole token layer use `danger`, and because both closed sets were validated,
  each spelling raised on the other component.

  CSS moved in lockstep: `.bw-alert--error` to `.bw-alert--danger`, and
  `.bw-card--padding-*` to `.bw-card--size-*`.

  Deliberately unchanged: `url` inside per-item dicts (nav, dropdown, tabs,
  crumbs, CTA dicts) is consumer data rather than an emitted attribute, and
  `trigger_variant` qualifies a named sub-element rather than the component.

## [2.0.1] - 2026-08-06

### Fixed

- **`{% bw_button %}` accepts `name` and `value`, so the documented
  bulk-actions wiring works** (icvoss/django-brickwork#119).
  `_bulk_actions_bar.html`'s own header comment documented
  `{% bw_button label="Archive" type="submit" name="bulk_action" value="archive" %}`
  as the way to fill its actions block, but the tag accepted neither keyword, so
  that exact call raised `TemplateSyntaxError`. A bulk-actions bar exists to tell
  the server which action was pressed, which is what `name`/`value` carry, so the
  component's whole purpose was unreachable through the supported API.

  Both apply to the `<button>` branch only. Passing them alongside `href` (which
  renders an `<a>`, where they are meaningless) is a render error rather than a
  silent drop, as is a `value` with no `name`, which the browser never sends.
  A button given neither renders byte-identically to before.

## [2.0.0] - 2026-08-06

brickwork's contract is components, shells, and tokens. Whole pages are
examples you own.

That is the whole of this release. The page and pattern template tiers, the
only part of the package a consumer imported and extended to get a whole
screen, are removed and re-cast as copy-paste examples shipped in the wheel
where the template loader deliberately cannot reach them. Everything else,
which is to say every component, tag, shell, token, CSS rule, Alpine name and
HTMX id, is untouched.

**If you compose brickwork components into your own pages, this release is a
no-op for you.** If you extended a shipped page or pattern, there is exactly
one migration and it is mechanical: copy the matching file out of
`brickwork/examples/` into your own templates tree. See the Removed section
for the mapping and the reasoning.

### Added

- **Copy-paste example pages, shipped in the wheel off the template loader
  path** (ADR-056). Fifteen complete, working pages built from the tokens,
  components, and shells, each carrying real content rather than placeholders:
  an annotated `base.html`, the app set (list, detail, dashboard, form, wizard,
  settings, console, confirm), the auth trio, and the marketing set (landing,
  pricing, about). They live in `brickwork/examples/` as package DATA, not
  under an app `templates/` directory, so Django's `APP_DIRS` loader
  structurally cannot resolve them: the only way to use one is to open it and
  copy it into your own tree, where you own it outright.

- **`brickwork.examples`, a small read accessor for that tree**
  (`list_examples()`, `read_example(name)`, `examples_root()`). It lets tooling
  read example source straight from the installed package, so the gallery and
  the wheel cannot drift. It reads no settings and touches no template engine,
  so it is safe to import before `django.setup()`.

- **`examples/base.html`, annotated line by line.** Every load-bearing line in
  the document skeleton is explained where it sits: the skip link and why it
  must be first, the modal and slide-over swap roots and why the empty divs
  cannot be deleted, the four `<html>` attributes carrying the theme, density,
  direction, and brand axes, and why `{% firstof %}` rather than `|default`.
  Copy it to own your skeleton, or keep extending `brickwork/shell/base.html`
  and receive improvements automatically; both remain supported.

### Changed

- **Changelog entries are now one fragment file per change**
  (icvoss/django-brickwork#113). A feature branch adds
  `changelog.d/<slug>.<type>.md` rather than editing `CHANGELOG.md`, and the
  release PR assembles the fragments with
  `python scripts/assemble_changelog.py <version>`. Parallel branches editing
  one shared `[Unreleased]` block conflicted on every merge in the 1.4.0 wave,
  and union-resolving those conflicts silently filed new capabilities under
  `Fixed`; two fragments are two files, so they merge without being compared.
  This is a contributor-workflow change only, with no effect on the installed
  package.

### Fixed

- **The dev extra now pins ruff to exactly the version CI installs**
  (icvoss/django-brickwork#110). The `[dev]` extra allowed any `ruff>=0.5.0`
  while `.github/workflows/ci.yml` installed `ruff==0.15.22`, so a local
  `ruff format` run under a newer ruff reformatted files the pinned version
  formats differently and produced phantom drift with no source change behind
  it. Both pins now move together, by construction.

- **The marketing shell now spaces its first content section**
  (icvoss/django-brickwork#111). The section rhythm was applied only BETWEEN
  children, so a page whose opening section was not a hero (a page header, a
  feature grid, a docs index) rendered flush against the header's hairline, and
  consumers were wrapping their first child in a padding div to compensate. The
  hero opts out, since it already owns its own vertical rhythm. This changes a
  visual default: a page that already compensates with its own top padding will
  gain doubled space until that workaround is removed, which is why it lands in
  a major.

- **`_alert.html` renders correctly when included directly.** The component
  derived its status icon in the `{% bw_alert %}` tag, so a plain
  `{% include "brickwork/components/_alert.html" with variant="warning"
  title="..." message="..." %}`, which is the composition shape the examples
  now document, passed an empty icon name and raised `IconNotFoundError`. The
  variant-to-icon mapping is resolved in the template as a fallback, so both
  call shapes work. The tag path still passes an explicit icon, which wins, so
  its output is byte-identical to 1.x.

### Removed

- **BREAKING: the shipped page and pattern template tiers are removed from the
  template loader path** (ADR-056). These templates no longer exist as
  loadable templates:

  - `brickwork/pages/{form_page,settings,console,confirm}.html`
  - `brickwork/pages/{auth_signin,auth_signup,auth_reset}.html`
  - `brickwork/patterns/{list,detail,dashboard,wizard,_table_card}.html`
  - `brickwork_marketing/pages/marketing/{landing,pricing,about}.html`

  Their block contracts (`BR-BW-PAGE-001` to `BR-BW-PAGE-005`, the pattern
  block sets, and the marketing page blocks within `BR-BW-MKT`) are retired
  rather than deprecated in place. All were `[v1-single-consumer]` and none
  was ever ratified by a second consumer, which is precisely the licence to
  unwind cleanly.

  **Migration, and it is the only one in this release:** if you wrote
  `{% extends "brickwork/pages/..." %}`, `{% extends "brickwork/patterns/..." %}`,
  or `{% extends "brickwork_marketing/pages/marketing/..." %}`, copy the
  equivalent file from `brickwork/examples/` in the installed package into your
  own `templates/` tree and point your `{% extends %}` at your own base or at a
  brickwork shell. The examples compose the same components, so the rendered
  page is the same; you now own the file. There is a one-to-one mapping for
  every removed template.

  **Nothing else moved.** The components, the template tags, the shells
  (`shell/base`, `shell/app`, `shell/auth`, `shell/centred`,
  `shell/marketing`), the CSS, the `--bw-*` token contract, the Alpine
  component names, the HTMX target ids, and the icon registry are all
  unchanged. A project that composed components into its own pages, which is
  most of them, needs no change at all.

  **Why a whole page could not stay an extendable contract:** a page is the
  most project-specific thing you own, and importing one hands a dependency
  the power to reshape your own landing page on a pin bump. It also forced a
  flat page-level context bag, which is why the old landing page needed
  `cta_heading`, `logo_cloud_heading`, and `features_heading` to avoid
  collisions between its own sections. Composing scoped
  `{% include ... with %}` calls has neither problem.

## [1.4.0] - 2026-08-05

The drop-in maturity wave: every silent wiring trap now fails loudly, the
marketing sections are drivable from plain templates, the NavItem tree gains
two more renderers, and the consumer-seam contracts are documented and
executable. Additive and backwards compatible throughout; no shipped contract
was renamed or removed.

### Added

- **System check for the missing theme context processor**
  (icvoss/django-brickwork#101). The top documented support trap (#22, a
  silently unstyled shell when `brickwork.context_processors.theme` is absent
  from TEMPLATES) now warns at startup: `brickwork.W001` fires when
  `brickwork` is installed but no DjangoTemplates backend lists the processor.
  A deliberate non-shell consumer (components or marketing layers only)
  silences it with `SILENCED_SYSTEM_CHECKS = ["brickwork.W001"]`.

- **A console warning when `registerBrickworkComponents(Alpine)` was never
  called** (icvoss/django-brickwork#87). Registration now stamps
  `data-bw-js-registered` on `<html>`, and with `DEBUG = True` the shell
  appends a small inline detector (gated on the new `bw_debug` context
  variable the theme context processor sets from `settings.DEBUG`): interactive
  `x-data="bw..."` markup plus a running Alpine with no stamp emits a console
  warning pointing at INTEGRATION.md, turning the silent dead-components trap
  into an actionable message. Production pages ship no script at all; a
  consumer can override the new `bw_js_registration_check` block (e.g. for a
  nonce-strict dev CSP). A new `assertBrickworkRegistered()` export offers the
  opt-in hard check.

- **`--bw-component-logo-height`: the marketing brand slot now sizes a
  dropped-in logo out of the box** (icvoss/django-brickwork#83). The marketing
  shell's `brand_logo` / `brand_wordmark` blocks were bare holes with no
  default sizing, so an unconstrained SVG rendered full-height and pushed the
  nav off-screen. The blocks are now wrapped in brickwork-owned elements
  (`.bw-marketing-header__brand-mark` / `.bw-marketing-header__brand-wordmark`,
  the app shell's #93 wrapper precedent); any `img`/`svg` inside caps at the
  new component token (default `2rem`) with width following the intrinsic
  ratio, the wrappers stay `flex: 0 0 auto` so nav and actions keep the
  remaining width, and an unfilled block leaves an `:empty` wrapper that
  collapses to nothing. The cap is applied at zero specificity (`:where`), so
  one consumer rule (or a token override) resizes it.

- **Flat CTA kwargs on the marketing section components**
  (icvoss/django-brickwork#98). Every dict-shaped CTA in the marketing kit now
  also accepts flat string kwargs, generalising `_stat.html`'s flat-string
  shape so a template-authored page (the ADR-056 compose-it-yourself model)
  can drive the sections through `{% include ... with %}`, which cannot build
  a dict inline: `_hero.html` and `_cta.html` take
  `primary_cta_label`/`primary_cta_url` and
  `secondary_cta_label`/`secondary_cta_url` alongside `primary_cta`/
  `secondary_cta`, and `_pricing_tier.html` takes `cta_label`/`cta_url`
  alongside `cta` (a tier dict passed to `_pricing_table.html` may carry the
  flat pair too). Additive and backwards compatible: a dict-shaped caller
  renders byte-identically, and when both shapes are supplied the dict wins
  outright. List-shaped context (`items`, `stats`, `tiers`, `logos`,
  `faq` items, `features`) has no flat spelling, a Django template cannot
  build a list inline, so each template header now documents the honest
  template-authored pattern instead (supply the list from context, or compose
  the per-item primitive, `_stat.html`/`_pricing_tier.html`/
  `_disclosure.html`, directly). The three shipped marketing pages forward
  the flat names per section (`cta_primary_label` et al for the CTA band),
  shadowed into each include so the hero's flat names never bleed into a
  later section's context.

- **Feature-grid items can link** (icvoss/django-brickwork#99). A
  `_feature_grid.html` item now takes an optional `url`: when present the
  whole card renders as an anchor (`bw-feature-card--link`, content ink
  preserved, no underline smear, heading moves to accent ink on hover/focus
  with the standard colour transition), so a marketing feature band's cards
  can navigate to their subjects. An optional per-item `aria_label` overrides
  the linked card's accessible name. Items without `url` render the plain
  non-interactive card byte-identically to before, mirroring `_stat.html`'s
  `href` contract.

- **The auth-aware marketing header recipe** (icvoss/django-brickwork#85).
  The supported anonymous-vs-logged-in `marketing_actions` pattern (branch on
  `request.user.is_authenticated`; log out as a POST form; bare `<a>` links
  styled by the shell, `{% bw_button %}` for CTA weight) is now documented as
  INTEGRATION.md section 8 and in `shell/marketing.html`'s own header
  comment. brickwork still never reads auth state itself: the state is
  host-injected, matching the app nav's visibility model.

- **`{% bw_nav_header %}`**, a horizontal marketing-header renderer over the
  same `NavItem` tree (icvoss/django-brickwork#102). Plain-anchor visual
  weight matching the marketing shell's own header links, plus the active
  state plain anchors lose (accent underline, full ink, `aria-current="page"`
  on the exact item, the active-ancestor treatment when a descendant is
  current). Works with the 1.3.0 `href` seam, so a CMS-menu-driven header nav
  keeps active state and visibility gating with no consumer CSS against
  renderer internals. Flat by design: section headers contribute their
  children to the row (labels not rendered) and link items' children are not
  rendered. `bw_nav` and `nav/_nav.html` are unchanged for existing callers.

- **`{% bw_nav_rail %}`**, a compact icon+label rail renderer over the same
  `NavItem` tree, tier one of the capability-rail + contextual-sidebar
  (two-tier) layout (icvoss/django-brickwork#82). Every rail entry is a real
  link (never a JS-only trigger); labels stay visible at caption size;
  children belong to the paired contextual `{% bw_nav %}` and the rail entry
  lights whenever it or any descendant is the current route. The
  `.bw-nav-two-tier` wrapper pairs the tiers inside the sidebar block,
  hairline-divided; no flyout ships (the no-JS floor stays free), and the
  mobile drawer keeps the full tree navigable through a plain `{% bw_nav %}`.
  All three renderers share one prepare pipeline, so URL resolution, the
  `BRICKWORK_NAV_FALLBACK` handling, and active state can never drift.

- **Icon family guidance and the chrome-name contract**
  (icvoss/django-brickwork#77). `docs/INTEGRATION.md` section 7 now states the
  registration timing and collision semantics (module-level registry, register
  in `AppConfig.ready()`, no race with the seed, re-register overrides, the
  directional flag survives a glyph swap), publishes the list of icon names
  brickwork's own shipped templates hard-reference (the minimum set an
  alternate-family consumer must keep registered), and adds
  Heroicons-vs-Lucide family guidance: mixing families, the whole-family swap,
  the chrome-name Heroicons map, the stroke-based-wrapper and stroke-width
  gotchas, and the licence notes. A drift-guard test asserts the documented
  chrome-name list matches the shipped templates so it cannot rot. The bulk
  `register_icons` recipe now shows inner paint markup, correcting an example
  that registered full `<svg>` wrappers the tag would have nested.

- **The coexisting-component-framework contract**
  (icvoss/django-brickwork#75). `docs/ADOPTION.md` now states explicitly that
  a second component framework (django-components as the named case) rendering
  inside `{% block content %}`, form bodies and card bodies is a supported end
  state, with the migration boundary (generic chrome to brickwork, domain
  components stay put, mounted in brickwork slots) and a do/do-not list
  covering dependency-injection ordering against the shell's assets, the
  one-Alpine rule, and CSP nonce pass-through. The consumer smoke harness
  gains a fixture simulating a second framework's component and dependency
  tags inside the shell, keeping the promise executable without depending on
  django-components.

- **The per-role accent recipe** (icvoss/django-brickwork#76).
  `docs/BRANDING.md` dynamic theming gains recipe 3: `BRICKWORK_THEME_RESOLVER`
  is now explicitly guaranteed to accept ANY request state as its key (session
  values, an active role, user, host, tenant), so a single-brand product whose
  accent flips by the user's active role mid-session is a stated supported
  path, not an off-label accident. The recipe covers the brand-slug wiring
  with per-role `[data-bw-brand]` accent blocks, per-accent fg-on-accent
  verification per theme, dark composition per role, and the emitter variant
  for data-driven accents. Tests pin the session-keyed resolver guarantee, the
  per-role emitter shape, and that the shipped stylesheet keeps the accent
  family derived live over `var(--bw-color-accent)` in every theme scope.

- **`docs/INTEGRATION.md` section 4 now documents the htmx SUCCESS contract**
  (icvoss/django-brickwork#84). The worked 422 form previously said "valid
  submissions redirect (302) as always" inside an `hx-target="this"` /
  `hx-swap="outerHTML"` example, which is exactly the full-page-into-partial
  trap: htmx follows the bare 302 and swaps the redirected full page (shell,
  nav, sidebar) into the form's slot. The section now works the success path
  end to end: `HX-Redirect` (a client-side full navigation) when success
  navigates elsewhere, a 200 region partial plus `HX-Trigger` / `HX-Push-Url`
  when success stays in place, and the plain `redirect()` kept for the
  non-htmx no-JS floor, with the trap and its symptom named.

- **File-type icons in the registry** (icvoss/django-brickwork#88): six new
  seeded names, `video`, `audio`, `document`, `image`, `archive` and
  `spreadsheet`, so media libraries, attachment lists and file managers can
  show a per-type badge instead of falling back to the generic `file` glyph
  for every non-image asset. All resolve file-badge artwork (file outline
  plus a type marker) from the pinned lucide-static v1.28.0 seed
  (`file-play`, `file-music`, `file-text`, `file-image`, `file-archive`,
  `file-spreadsheet`), so a mixed listing reads as one family beside the
  existing `file` and `folder`. `document` deliberately shares the
  text-lines artwork the generic `file` already renders. No `pdf` name is
  seeded: Lucide ships no PDF glyph, so a consumer wanting one registers
  its own via `register_icons()`.

### Changed

- **`IconNotFoundError` no longer subclasses `KeyError`**
  (icvoss/django-brickwork#74). Django's `{% partialdef %}` machinery catches
  a bare `KeyError`, so an unknown icon name raised inside a template partial
  (e.g. the nav's recursive `nav_item`) was masked as a misleading
  "Partial ... is not defined". The exception now subclasses `BrickworkError`
  and `LookupError`, so the real error surfaces naming the icon; unknown-icon
  messages also gain a did-you-mean hint for near-miss names. Code catching
  `IconNotFoundError` (or `LookupError`) is unaffected; code that caught it AS
  `KeyError` must catch `IconNotFoundError` itself.

### Fixed

- **Shipped templates no longer leak `string_if_invalid` markers**
  (icvoss/django-brickwork#80). `|default:` only substitutes for a
  defined-but-falsy value, so a genuinely undefined optional variable (the app
  shell's `layout`, the toast region's `position`, component variant/size/label
  defaults) rendered a consumer's `string_if_invalid` marker instead of the
  documented default. Every optional-by-design variable in the shipped
  templates now resolves via `{% firstof %}` (immune, failures ignored), with
  the same defaults; the consumer smoke leg now runs under `string_if_invalid`
  to keep it guarded. No contract change.

- **`bw_badge`'s documented default variant `neutral` now has a real CSS
  rule** (icvoss/django-brickwork#100). The tag's no-args default is
  `variant="neutral"`, but the shipped CSS carried rules only for
  `info`/`success`/`warning`/`danger`, so the default badge's look was left
  implicit in the `.bw-badge` base class with no `.bw-badge--neutral` rule
  behind the contract. The rule now ships explicitly (sunken surface, muted
  fg, transparent hairline border: the token-derived neutral chip treatment,
  AA in both themes), so the contract and the CSS agree.

- **A testimonial no longer zeroes the marketing section gap above itself**
  (icvoss/django-brickwork#86). `.bw-testimonial`'s blanket `margin: 0` reset
  tied on specificity with the marketing shell's
  `.bw-marketing__content > * + *` section-gap rule and, sitting later in
  source order, won the tie, collapsing the rhythm above any composed
  testimonial (the stat-band/testimonial collision). The blanket reset is
  gone: the UA `<figure>` block margins are neutralised at zero specificity
  (`:where(.bw-testimonial)`) instead, so the shell's section rhythm always
  applies when a testimonial is composed as a marketing section.

## [1.3.1] - 2026-08-05

### Fixed

- **The collapsed app sidebar now hides the brand wordmark and keeps the brand
  mark** (icvoss/django-brickwork#93). The collapsed rail narrows and hides its
  text labels, but the brand wordmark was left visible, so a consumer that
  filled the `brand_wordmark` block got a full-width wordmark overflowing the
  narrowed rail and clipping against the viewport edge. `shell/app.html` now
  wraps `brand_logo` in `.bw-sidebar__brand-mark` and `brand_wordmark` in
  `.bw-sidebar__brand-wordmark` (brickwork-owned wrappers, so the behaviour is
  independent of the consumer's own inner markup or classes); the collapsed CSS
  visually-hides the wordmark wrapper alongside the nav labels and keeps the
  mark, the standard icon-only-rail affordance. The expanded header layout is
  unchanged, and an unfilled block leaves an `:empty` wrapper that collapses to
  nothing.

## [1.3.0] - 2026-08-05

### Added

- **`NavItem.href`** (NAV-019): a raw, already-resolved internal path as a third
  URL source alongside `url_name` and `external_url`. Unlike `external_url` it
  renders as an ordinary on-site anchor (no external-link icon, same tab by
  default) and participates in active state by matching the current
  `request.path`. This is the seam for a CMS-managed menu whose items only expose
  `page.get_absolute_url()` paths, never Django route names.
- **`NavItem.opens_in_new_tab`** (NAV-020): a tri-state (`None`/`True`/`False`)
  new-tab flag, now an axis INDEPENDENT of whether a link is external. `None`
  (default) keeps the historical behaviour byte-for-byte (external links open a
  new tab, internal links do not); an explicit bool forces either way, so an
  internal link can open a new tab and an external link can stay in the same one.
  Mirrors a CMS menu item's own `open_in_new_window` flag. The external-link
  ICON stays tied to genuine externality (`external_url`), decoupled from the
  new-tab decision.
- `validate_nav_config` now rejects an item that sets more than one of
  `url_name` / `external_url` / `href` (previously the "mutually exclusive"
  contract was documented but unenforced).

### Fixed

- **`{% bw_nav %}` now validates a `NavItem.icon` at prepare time** and raises a
  clear `IconNotFoundError` naming the offending icon, instead of letting an
  unregistered name reach `{% bw_icon %}` inside `nav/_nav.html`'s recursive
  `{% partialdef %}` (icvoss/django-brickwork#89). Django's template-partials
  machinery swallowed the `IconNotFoundError` raised mid-partialdef and
  re-surfaced it as a misleading `Partial 'nav_item' is not defined in the
  current template.`, pointing consumers at the wrong cause entirely. A
  registered icon is unaffected; only a bad name changes behaviour (from a
  misleading error to an accurate one). Adds `brickwork.icons.has_icon(name)`, a
  non-raising companion to `get_icon`.

## [1.2.0] - 2026-08-03

The marketing kit: an opt-in `brickwork.marketing` sub-app (ADR-055) that brings
marketing pages onto the same `--bw-*` token, brand, and accessibility contract
as the console. Additive and backwards compatible: a bare `brickwork` install
(the sub-app not in `INSTALLED_APPS`) renders byte-identical output to 1.1.0. The
marketing surface exists only when a consumer opts in. This is the first shipping
slice of the wider templates-catalogue direction (layout variants, then themed
starter kits, both demand-gated; see the direction doc in the umbrella).

### Added

- **Marketing kit** as the opt-in sub-app `brickwork.marketing`, governed by the
  new `BR-BW-MKT-001..005` rule group (spec section 9) and documented in
  04-interfaces section 4d. Add `"brickwork.marketing"` to `INSTALLED_APPS`
  alongside `"brickwork"`. The sub-app ships no models, migrations, views, or
  URLs (BR-BW-MKT-001): templates, components, and static only.
- **Marketing shell** `brickwork_marketing/shell/marketing.html`: a public-site
  shell (header + primary nav + footer) extending `brickwork/shell/base.html`,
  the marketing counterpart of the app shell, with a wider content measure and
  the full no-JS floor.
- **Eight marketing components** (all `{% include %}`-consumed, clean-room on
  `--bw-*`, empty-graceful): `_hero`, `_feature_grid`, `_pricing_tier`,
  `_pricing_table`, `_cta`, `_testimonial`, `_logo_cloud`, `_stat_band`, `_faq`.
  The FAQ composes the existing `_disclosure.html` (native `<details>`, no-JS
  floor free) and the stat band composes `_stat.html` (BR-BW-MKT-004): marketing
  components reuse existing primitives rather than reimplementing them.
- **Three marketing pages** (`brickwork_marketing/pages/marketing/`):
  `landing.html`, `pricing.html`, `about.html`, each extending
  `shell/marketing.html`, composing the marketing components, empty-graceful, and
  passing axe WCAG 2.2 AA in both themes plus the no-JS render floor
  (BR-BW-MKT-002).
- **Marketing tokens** (MINOR, brand-overridable): a `heading-display` type role,
  `--bw-component-content-max-width-marketing` (80rem), a marketing section-rhythm
  token, and `--bw-color-surface-marketing-tint` (the tinted section-band surface,
  authored per theme, contrast-checked in light and dark).

### Notes

- `_cta.html` uses a `no_tint` opt-out flag (default `False`, tint on) rather than
  a `tint=True` opt-in: Django's `{% include ... with tint=page_var %}` forwards an
  absent page-level context variable as an empty string, so a default-`True` flag
  could never be turned off from a page block; a default-`False` opt-out has no such
  ambiguity.
- All new marketing block, component, and token contracts ship
  `[v1-single-consumer]` (BR-BW-VER-002) until a second consumer ratifies them,
  matching how the page kit shipped.

## [1.1.0] - 2026-08-03

The page-templates kit: a new tier one storey above the page patterns. Where a
pattern is an index or detail scaffold, a page is a whole, opinionated screen a
consuming project extends and fills, composed of the existing components and one
of the shipped shells. Additive and backwards compatible: no existing template,
block, token, or component changed behaviour.

### Added

- **Page-templates kit** (`brickwork/pages/`), governed by the new
  `BR-BW-PAGE-001..005` rule group (spec section 8) and documented in
  04-interfaces section 4c. Each page `{% extends %}` a shell, exposes a minimal
  set of semver-public named blocks (BR-BW-TPL-001), and renders a complete,
  valid document with every optional region left empty (BR-BW-PAGE-002):
  - `pages/form_page.html` (extends `shell/app.html`): a single-object
    create/edit page. One block, `form_body`; the consumer's own `<form>` wraps
    `{% bw_form form %}` and the submit button inside it. Deliberately no
    `form_actions` block, since a base template cannot wrap the consumer's
    `<form>` (BR-BW-PAGE-004).
  - `pages/settings.html` (extends `shell/app.html`): a tabbed settings area.
    Blocks `settings_nav` (a `{% bw_tabs %}` tablist, the page's reason to exist
    so not empty-graceful) and `settings_body`. The tabs contract is
    `[v1-single-consumer]`, so the page's stability is inherited-provisional
    (BR-BW-VER-002).
  - `pages/console.html` (extends `shell/app.html`): a blank-slate console. One
    block, `console_body`, defaulting to the empty-state component.
  - `pages/confirm.html` (extends `shell/centred.html`): a destructive-action
    confirmation. Blocks `confirm_body` and `confirm_actions`; a POST form plus a
    cancel link, zero JS.
  - `pages/auth_signin.html`, `pages/auth_signup.html`, `pages/auth_reset.html`
    (extend `shell/auth.html`): backend-agnostic auth pages (BR-BW-PAGE-003).
    Three separate files for discoverability, identical block shape
    (`auth_heading`, `auth_body`, `auth_secondary`). brickwork ships no
    authentication view, form, model, or URL, references no `{% url %}` that
    could 500, and names no form field, so the same page serves `allauth`,
    `django.contrib.auth`, or a custom backend identically; the consumer wraps
    its own `<form>` and drops `{% bw_form form %}` inside.

### Changed

- **Account-menu CSRF-safe sign-out** (closes
  [#73](https://github.com/icvoss/django-brickwork/issues/73)): an
  `_account_menu.html` item may now opt into a POST via a `method: "post"` key in
  its item dict (`{label, url, icon, danger, method}`). A `post` item renders a
  `<form method="post" action="...">` with `{% csrf_token %}` and a `<button>`
  styled identically to the `<a>` items (including the `danger` treatment), so a
  correct sign-out against Django's POST-only `LogoutView` (POST-only since 5.0)
  lives inside the accessible disclosure panel alongside the link items. Items
  without `method` (or `method: "get"`) render as `<a>` exactly as before: the
  change is purely additive and no existing item dict needs updating.

## [1.0.0rc1] - 2026-08-02

The first public release candidate, and the first release on public PyPI
(`pip install django-brickwork`), graduating from the private index. This is the
parity floor: the complete, spec-governed component surface built across 0.1.0 to
0.16.0, published under the five semver-governed public-API contracts. No API
change from 0.16.0; rc1 marks the surface as complete and stable-candidate.

### Ratification (BR-BW-VER-002)

- The **token, template, and navigation** contracts are exercised by both v1
  pilots and are declared **stable** at 1.0.
- The **interaction contracts** (modal, toast, dropdown, combobox, tabs,
  tooltip, slide-over) remain **`[v1-single-consumer]`**: ratified by consentics
  only, they are not yet declared stable per BR-BW-VER-002 (which requires both
  pilots). The 0.16.0 consumer smoke harness exercises them in-repo, but a
  fixture is not a second independent consumer. These stabilise in a later minor
  once a second real JS consumer (agentpm's JS layer, or vendably_v3) adopts
  them; until then they may change with a documented deprecation window even
  within the 1.x line.

### Changed

- **Public graduation**: the publish pipeline now targets public PyPI via OIDC
  trusted publishing (`.github/workflows/publish.yml`), replacing the
  private-index workflow (`publish-private.yml`, removed). `Development Status`
  is `4 - Beta` (the release-candidate tier); the README status reflects the
  complete surface. Release infrastructure and metadata only, no API change.

## [0.16.0] - 2026-08-02

Test infrastructure only: no source changes (brickwork#61).

### Added

- **Consumer smoke harness** (`tests/consumer/`, `tests/settings_consumer.py`,
  `tests/test_consumer_smoke.py`, brickwork#61): a SECOND, V3-shaped
  integration fixture alongside the existing `brickwork_testapp`/
  `settings_seams` harness, run as its own CI leg (`settings_consumer`).
  Exercises the seams every brownfield adopter hits: multi-host shell
  branding (a simulated django-hosts-style middleware resolving a tenant from
  the request host), a `BRICKWORK_THEME_RESOLVER` tenant resolver proving the
  `brickwork.context_processors.theme` mapping onto the shell's `bw_*`
  attributes per host, a waffle-style `feature_checker` gating a nav item
  (hidden when its flag is off, visible when on, reachable directly either
  way per BR-BW-NAV-005), and the full 422 HTMX form-swap loop
  (BR-BW-HTMX-003) through the `{% bw_form %}` whole-form renderer (0.15.0).
  A further page composes the wider shipped interaction/component set (a
  modal trigger, a slide-over trigger, a selectable data table, a stepper,
  and a toast trigger) so the leg catches a cross-component integration
  break, not just the four named seams.

## [0.15.0] - 2026-08-02

The two highest-cost V3 adoption gaps (#47 section 2/3): table bulk-selection
and the whole-form renderer. All additive; both are opt-in modes over the
existing structure-only primitives, so every pre-0.15.0 render is unchanged.

### Added

- **Data table bulk selection** (`_data_table.html` `selectable=True` +
  `components/_bulk_actions_bar.html` + the `bwTableSelection` Alpine
  component, brickwork#54): the row-selection contract that "must live in
  brickwork or every consumer reinvents it" (#47). Every row checkbox is a
  native `<input type="checkbox" name="selected" value="{{ row.id }}">`
  inside the consumer's own `<form>`; the no-JS floor is a plain multi-value
  POST, read server-side via `request.POST.getlist("selected")`, zero JS
  required. The bulk-actions bar is extend-consumed like `_card.html` (fill
  `bulk_actions_buttons`), always rendered, and reads the checkboxes as the
  sole source of truth when enhanced (`x-data="bwTableSelection()"` on the
  shared form): live "N selected" count (`aria-live="polite"`, translated
  server-side), header select-all with `.indeterminate` wiring. Every
  checkbox carries a visually-hidden accessible label.
- **Sticky header / scroll container** (`_data_table.html`
  `sticky_header=True` or `scroll_container=True`, brickwork#54): CSS-only,
  pins the `<thead>` while the wrap scrolls, reusing the existing
  `--bw-z-sticky` token (no new token needed).
- **Responsive stack mode** (`_data_table.html` `responsive="stack"`,
  brickwork#54): below a 48rem viewport each row renders as a labelled card
  (`data-label` per cell, stamped from the `columns` list by position); the
  `scroll` default (existing horizontal overflow) is unchanged. Backed by a
  new `list_item` template filter (`brickwork_components.py`), the only way
  to index a list by a loop counter in a Django template.
- **Whole-form renderer** (`{% bw_form %}` / `forms/_form.html`, brickwork#53,
  FRM-002/003/019): renders every visible field of a Django form through the
  same `forms/_field.html` chrome a hand-picked per-field include uses, one
  call instead of a per-field `{% include %}` loop written by hand on every
  form (V3's single largest adoption cost after the shell, per #47). Renders
  the FIELDS REGION ONLY, never a `<form>` element, matching the existing
  per-field worked example (docs/INTEGRATION.md section 4): the consumer's
  own `<form>` wraps the include and owns method/action/hx-post/hx-target/
  hx-swap/csrf_token, so the BR-BW-HTMX-003 422 swap contract (each field's
  `{{ field.auto_id }}_errors` container, `_form_errors.html` for non-field
  errors) is identical whether the form region was hand-built or rendered via
  `{% bw_form %}`. `layout="stacked"` (default, one field per row) or
  `"grid"` (an N-column CSS grid via `grid_columns=`, DOM order unchanged so
  tab order still follows source order). `rows=[["first_name", "last_name"],
  ["email"]]` (FRM-019) groups named fields side by side on one row,
  composing with either layout; a field not named in `rows` falls back to
  its own row at its original form-order position, never silently dropped.
  Hidden fields render unwrapped. `density=` sets a scoped form-only density
  override (FRM-018).

## [0.14.0] - 2026-08-02

Overlay and flow primitives, the third post-1.0 component release (#47
inventory). All additive.

### Added

- **Slide-over / side panel** (`components/_slide_over.html` + the `bwSlideOver`
  Alpine component, brickwork#55): an edge-anchored overlay panel, extend-consumed
  like `_modal.html` (fill `slide_over_title` / `slide_over_body` /
  `slide_over_footer`). Dual consumption identical to the modal: the htmx path
  swaps the consumer partial into a dedicated `#bw-slide-over-root` (new in
  `shell/base.html`, so a modal can layer over an open slide-over, the V3
  split-shell case); the no-JS floor is the same partial rendered in-flow on a
  full page. `role="dialog"` `aria-modal="true"`, `aria-labelledby` the title,
  focus-trapped and focus-returned to the invoker, Escape and scrim dismiss, the
  `HX-Trigger: bw:slide-over:close` server dismissal. `placement`
  (inline-end default / start, logical for RTL). Events `bw:slide-over:open` /
  `bw:slide-over:close`.
- **Stepper** (`components/_stepper.html`, brickwork#59): a step progress
  indicator, include-consumed, zero JS. Each step's status (complete / current /
  upcoming) is conveyed by a state glyph, colour, AND visually-hidden text
  ("(completed)" / "(current step)" / "(not started)"), never colour alone; the
  current step carries `aria-current="step"`; the connectors are `aria-hidden`.
  `orientation` (horizontal default / vertical).
- **Wizard pattern** (`patterns/wizard.html`, brickwork#59): a thin multi-step
  flow scaffold extending `shell/app.html`, with blocks for the stepper, the step
  body, and the step navigation. Server-driven: each step is its own URL
  rendering the stepper at the current position plus that step's form; a normal
  POST redirects to the next step on success or re-renders the step with inline
  errors, and Back is an ordinary link. brickwork ships the two rendering pieces
  only and tracks no wizard state (the consumer owns the forms, routing, and
  step persistence).

### Changed

- **Overlay JS shares a helper** (`frontend/src/js/overlay_shared.js`): the
  trap-engage race guard and invoker capture / restore, previously inline in
  `bwModal`, are factored out and shared by `bwModal` and `bwSlideOver`.
  `bwModal`'s public component name, config, events, and behaviour are unchanged
  (regression-verified against the existing modal suite).

## [0.13.0] - 2026-08-02

Input-chrome primitives and the sidebar collapse, the second post-1.0 component
release (#47 inventory). All additive; progressive enhancement over native form
controls (a working native control is always the no-JS floor).

### Added

- **Toggle switch** (`{% bw_toggle %}` / `components/_toggle.html`, brickwork#57,
  BR-BW-INPUT-001): a native `<input type="checkbox" role="switch">` with an
  enforced non-empty `label` (a switch with no label is a WCAG 4.1.2 failure).
  Also a `bw_field_widget` opt-in for form fields (a `CheckboxInput` carrying the
  `bw-toggle` class gets `role="switch"` stamped). `aria-checked` follows the
  checked state natively, so the switch works with zero JS.
- **Tag / chips input** (`components/_tag_input.html` + the `bwTagInput` Alpine
  component, brickwork#57, BR-BW-INPUT-002): the no-JS floor is a real submittable
  text control (a delimited tag list the server splits); Alpine enhances it into
  removable chips (reusing the combobox chip markup), Enter/comma commits,
  Backspace-on-empty removes the last chip. Events `bw:taginput:add` /
  `bw:taginput:remove`.
- **File dropzone** (`components/_dropzone.html` + the `bwDropzone` Alpine
  component, brickwork#57, BR-BW-INPUT-003): a native `<input type="file">` kept
  in the tab order (visually hidden, focusable) inside a labelled `<label>` that
  is the click target, never replaced. Alpine adds the drag-over state and a
  selected-file list; clicking to browse works with zero JS.
- **Styled native date/time inputs** (brickwork#57, BR-BW-INPUT-004): CSS chrome
  so `<input type="date|time|datetime-local">` match the other `bw-input` fields
  (border, height, focus ring, the picker indicator where the engine allows). No
  JS date-picker; the native picker and keyboard entry are the accessible
  baseline.
- **Sidebar collapse** (the `sidebar_toggle` block + the `bwSidebarCollapse`
  Alpine component, brickwork#58, BR-BW-INPUT-005): the shell ships a labelled
  toggle `<button>` (`aria-expanded`, `aria-controls="bw-sidebar"`, translated
  collapse/expand labels) that narrows the sidebar to `--bw-density-sidebar-width-collapsed`
  and hides the nav-item text labels *visually* (the clip technique), keeping
  every item and its accessible name in the a11y tree. The expanded state is the
  no-JS floor; the collapsed preference persists in `localStorage`. The width
  transition is reduced-motion gated.
- **Four toggle tokens**: `--bw-component-toggle-{track-width,track-height,thumb-size,thumb-inset}`
  (canonical grammar with courtesy aliases).

## [0.12.0] - 2026-08-02

Feedback and dashboard primitives, the first of the post-1.0 component releases
burning down the #47 inventory (all additive; the substrate contract is unchanged).

### Added

- **Skeleton** (`{% bw_skeleton %}` / `components/_skeleton.html`, brickwork#56):
  a consumer-facing skeleton placeholder wrapping the existing `.bw-skeleton` CSS.
  `variant` ("text" default | "title" | "row" | "block"), `count` (positive int),
  optional `width` / `height`. The group carries `aria-busy="true"` plus a
  visually-hidden "Loading" text; each shape is `aria-hidden="true"`; the shimmer
  stays reduced-motion gated (STA-004/005). Invalid `variant` or non-positive
  `count` raise `TemplateSyntaxError`.
- **Tooltip** (`components/_tooltip.html` + the `bwTooltip` Alpine component,
  brickwork#56): a rich accessible tooltip, extend-consumed (fill
  `{% block tooltip_trigger %}`). No-JS floor: the trigger keeps a native `title`.
  Enhanced: the bubble (`role="tooltip"`, wired via `aria-describedby`) shows on
  hover AND focus, hides on mouseleave / blur / Escape, and never traps focus
  (WAI-ARIA APG Tooltip). `placement` (top default / bottom / start / end,
  logical for RTL); events `bw:tooltip:show` / `bw:tooltip:hide`. Supersedes the
  title-only baseline (spec STA-015).
- **Progress** (`components/_progress.html`, brickwork#56): a determinate or
  indeterminate progress bar. Determinate (`value` 0-100): `role="progressbar"`
  with `aria-valuenow` / `-valuemin="0"` / `-valuemax="100"` and an accessible
  name from `label`; the fill width rides the `--bw-progress-value` custom
  property via `calc(... * 1%)`, never a hand-built percentage string.
  Indeterminate (no `value`): an animated sweep gated behind
  `prefers-reduced-motion: no-preference`, with a static partial-fill fallback so
  reduced motion still reads as in-progress. Colour is never the only signal
  (spec STA-018 revisited; this is a progress DISPLAY, not the optimistic-update
  pattern STA-007 still declines).
- **Stat sparkline slot** (`_stat.html`, brickwork#60): an optional `sparkline`
  context var (a pre-rendered safe SVG / canvas string) rendered in a
  `bw-stat__sparkline` row below the value. The `trend` arg already shipped in
  0.5.0; this adds only the sparkline extension point. Charts stay
  consumer-mounted (a declared non-goal).
- **Three component tokens**: `--bw-component-tooltip-max-width`,
  `--bw-component-progress-track-height`,
  `--bw-component-stat-tile-sparkline-height` (canonical grammar with courtesy
  aliases, per the 0.11.0 tier re-grammar).

## [0.11.1] - 2026-08-02

Docs-only patch. Documents the `brickwork.css` app-facing-utility-layer change
that 0.10.0 shipped without a migration signal (brickwork#64).

### Added

- **`docs/INTEGRATION.md` section 1: what `brickwork.css` does and does not
  provide** (brickwork#64). Makes explicit that `brickwork.css` styles the
  `bw-*` substrate only, not a general Tailwind utility layer, and that a
  consumer's own page-content utilities must come from the consumer's Tailwind
  build (importing `dist/tailwind-theme.css` to inherit the brand) or their own
  bundle. Closes the discoverability gap behind the 0.10.0 console breakage.

### Fixed

- **The 0.10.0 CHANGELOG now carries the missing migration note** (brickwork#64):
  a retroactive BREAKING entry recording that `brickwork.css` stopped emitting an
  app-facing Tailwind utility layer in 0.10.0, with the two supported migration
  paths. No code change; the behaviour shipped in 0.10.0, the *signal* was
  missing.

## [0.11.0] - 2026-08-02

The token tier re-grammar (ADR-054 Phase b): the authored token surface is
tidied to its canonical grammar before 1.0 freezes the names, and the token
contract gains a machine-readable manifest and a brand-CSS emitter. This release
also lands the issue-wave docs (integration cookbook, adoption guide, branding
recipes, the htmx floor) and the list-pattern querystring-split fix. Names are
the semver-public surface, so every rename ships a courtesy alias; no resolved
default value changes.

### Added

- **Machine-readable load-bearing manifest** (brickwork#39):
  `dist/token-manifest.json`, generated from the DTCG source, enumerates the
  load-bearing brand set (7 core plus the conditional `surface-inverse` / `info`
  and the authored-per-theme `fg-on-accent`) with its constraints (contrast pair
  and minimum ratio, conditional / collapses-to flags), and the full overridable
  `--bw-*` vocabulary. The source now carries explicit
  `$extensions.bw.loadBearing` and constraint metadata rather than the set being
  implicit in the absence of a `derived` expression. `services/token_manifest.py`
  exposes `load_bearing()`, `overridable_names()`, `is_overridable()`.
- **`render_brand_css` emitter** (brickwork#40, `services/brand_css.py`,
  re-exported from `services/tokens`): `render_brand_css(light, dark=None, *,
  validate=True) -> str` takes brand override values keyed by token name (the
  full `--bw-color-accent` or short `color-accent` form), rejects unknown names
  against the manifest vocabulary, enforces the `fg-on-accent` 4.5:1 contrast
  constraint (correct OKLab -> linear-sRGB -> WCAG relative-luminance), warns
  when a status hue collapses onto the accent, and emits the documented
  `:root { }` / `[data-theme="dark"] { }` override blocks. This is the supported
  primitive behind BRANDING.md's per-tenant runtime-branding recipe; every
  consumer doing per-request theming stops hand-rolling CSS generation against
  the token names.
- **Integration cookbook** (`docs/INTEGRATION.md`): a seam-by-seam greenfield
  guide covering settings and static (with the static include-linter allowlist
  heads-up, brickwork#34), the nav config (including `kwarg_name` and the
  resolver-match hook, brickwork#19), the context processor (the theme-var
  mapping sharp edge, brickwork#22), a worked HTMX 422 form end to end
  (brickwork#24), the chrome/body boundary and asset-pipeline coexistence for
  JS-bearing pages (brickwork#33), the htmx floor, and bulk icon registration
  (brickwork#49). Closes brickwork#24, brickwork#33.
- **Adoption / strangle guide** (`docs/ADOPTION.md`): migrating an existing app
  onto brickwork cluster by cluster, with the multi-host and legacy-shell
  asset-coexistence wrinkles a real brownfield cutover hits (brickwork#37,
  brickwork#49). Closes brickwork#37.
- **BRANDING.md: the fg-on-accent contrast trap** (brickwork#35): a worked
  light+dark example where the dark accent is light-toned and therefore needs
  dark `fg-on-accent`, with the ratios `render_brand_css` reports and the "do
  not assume white" warning. Closes brickwork#35.
- **BRANDING.md: a dynamic-theming section** (brickwork#36) with two recipes,
  per-user density/theme/direction via a `theme_resolver`, and per-tenant
  runtime brand-token injection via the `render_brand_css` emitter. Closes
  brickwork#36.

### Changed

- **Primitives are no longer emitted to the browser** (ADR-054 section 2):
  `--bw-primitive-*` (the 43 raw colour ramps) are build-time input only now.
  They leaked onto `:root` through 0.10.0, inviting `var(--bw-primitive-*)` which
  the contract forbids (BR-BW-TOK-001). Style Dictionary resolves every semantic
  reference to a literal at build time, so no resolved value changes.
- **Scales promoted to the canonical semantic grammar** (the scale IS the role
  vocabulary): `--bw-size-space-*` -> `--bw-space-*`, `--bw-size-radius-*` ->
  `--bw-radius-*`. The Tailwind projection's `--spacing` / `--radius-*` follow.
- **Icon-size duplication resolved**: `--bw-icon-size-*` and `--bw-size-icon-*`
  (two names, identical values) collapse to one `--bw-component-icon-size-*`. The
  `{% bw_icon %}` size arg and the `.bw-icon` sizing reference the canonical name;
  the inline `--bw-icon-size` instance property is unchanged.
- **Component tier gains the canonical `--bw-component-*` grammar**: the
  un-infixed component tokens (`button-radius`, `icon-stroke-width`,
  `content-max-width`, `topbar-position`, `disabled-opacity`, `menu-min-width`,
  `select-indicator`, `checkbox-glyph`, `stat-tile-value-size`, `drawer-width`,
  `toast-max-width`, `htmx-indicator-opacity`) are re-infixed under
  `--bw-component-*`.
- **Nav / skeleton / breadcrumb per-component roles re-tiered** from the semantic
  colour family into `--bw-component-*` (`--bw-color-nav-item-active-*`,
  `--bw-color-nav-section-text`, `--bw-color-breadcrumb-*`,
  `--bw-color-skeleton-*` -> `--bw-component-*`). They stay theme-variant; only
  the name moves.
- **Courtesy aliases** ship for every renamed name (`--old: var(--new);` on
  `:root`), so a 0.10.0 consumer does not break on this minor. Aliases are a
  documented, time-boxed 0.x courtesy (ADR-054 section 7); prefer the canonical
  names.
- **README: the htmx floor is now stated explicitly** as `htmx >= 2.0`
  (brickwork#48); htmx 1.9 is out of contract. Documentation index links the new
  integration and adoption guides.

### Fixed

- **The list pattern now owns the sort/pagination querystring split**
  (brickwork#41). Previously `patterns/list.html` fed a single `querystring`
  context var to both the sortable table headers and the pagination links, so a
  consumer could satisfy only one: page links duplicated the sort param or sort
  links dropped the page. Now, when `request` is in context (the view / pattern
  path, via the shipped context processor), each link builds its own href from
  the live GET params with Django's built-in `{% querystring %}` tag: a sort
  click overrides `sort` and drops `page` (a re-sort resets to page one), a page
  click overrides `page` and preserves `sort` and filters. Consumers no longer
  hand-split `querystring` / `pagination_querystring`. Backwards compatible: the
  `querystring` context var remains the documented fallback for components
  rendered standalone with no request, and that path is byte-identical to 0.10.0.
  Django 6.0 floor already guarantees the tag. Touches `_data_table.html`,
  `_pagination.html`, and the `patterns/list.html` docstring.

## [0.10.0] - 2026-08-01

The structural close of the interaction-set programme: consumer Tailwind
utilities now inherit the brand, and the brand attribute is first-class
shell configuration rather than a template override.

### Added

- **Real Tailwind projection** (`dist/tailwind-theme.css`): an `@theme
  inline` block mapping the semantic `--bw-*` contract into Tailwind 4's
  utility namespaces, so consumer utilities (`bg-accent`, `rounded-md`,
  `shadow-3`, `text-heading-lg`, `font-display`, `p-4`) inherit
  brickwork's defaults and any active brand, in both themes, with no
  rebuild (every mapped value is a `var(--bw-*)` reference). Coverage:
  all 51 semantic colours, the 7 radius steps, the 6-level elevation
  ladder as `--shadow-*`, the 12 type roles with line heights, the 3
  font stacks, the preflight font defaults, and the dynamic `--spacing`
  base wired to `--bw-size-space-1` (the space scale was authored as
  Tailwind `--spacing` multiples from the start, so one declaration
  wires the whole numeric scale). Additive to Tailwind's own palette
  (`bg-blue-500` survives); component-tier, state-overlay, z-index,
  opacity, motion, and focus-geometry tokens are deliberately not
  projected. Consumption: import the fragment after the `tailwindcss`
  import. Reference: `docs/DESIGN.md` section 12.
- **Shell brand hook**: `resolve_theme_attributes` gains a `brand` axis.
  A `theme_resolver` that returns a `brand` key wins; otherwise the new
  `BRICKWORK_DEFAULT_BRAND` setting applies (default `""` emits nothing
  and renders byte-identically to 0.9.0). A non-empty brand renders
  `data-bw-brand="<slug>"` on `<html>`, where brand stylesheets scope
  and the derived `color-mix` tokens compute. Slugs are validated
  (`[A-Za-z][A-Za-z0-9_-]*`) at resolve time. This makes the site-level
  `shell/base.html` override that consuming sites carried for the brand
  attribute unnecessary.

### Fixed

- The previous `tailwind-theme.css` was a self-referential `--bw-*`
  identity map: `--bw-*` is not a Tailwind utility namespace, so the
  fragment generated no utilities and no inheritance. It had shipped
  that way since the fragment first appeared.

### Migration (documented retroactively in 0.11.1, brickwork#64)

- **BREAKING for consumers who relied on `brickwork.css` for app-facing
  Tailwind utilities.** Moving consumer-utility generation out to the
  `tailwind-theme.css` projection (above) means `brickwork.css` no longer
  ships a general Tailwind utility layer: it contains the `bw-*` component
  and shell classes only, not `.grid`, `.gap-4`, `.px-3`, `.sm:grid-cols-2`
  and the like. A consumer whose *page content* (inside `{% block content %}`)
  was authored in plain Tailwind utilities and was implicitly getting them
  from `brickwork.css` loses them on upgrade, so content collapses to
  unstyled document flow while the shell chrome still styles correctly.
  This was not called out at the time (0.10.0 framed the projection purely
  as Added), which broke a consumer's console. **The fix:** import
  `dist/tailwind-theme.css` after your `tailwindcss` import and build your
  own utilities from it (so your utilities also inherit the brand), OR
  ensure your own Tailwind / CSS bundle is linked on every brickwork-shell
  page. `brickwork.css` styles the substrate (`bw-*`); your content's
  utilities are yours to build. See `docs/INTEGRATION.md` section 1 (what
  `brickwork.css` does and does not provide).

## [0.9.0] - 2026-08-01

Interactions II: the second tranche of the interaction set (spec
04-interfaces section 4b as amended by umbrella PR #119). Server-driven
throughout: toasts have no client-side creation path, the combobox keeps
a native select as its form-state carrier, and dismiss controls only
exist under JS.

### Added

- **Toast** (`{% bw_toast %}` + `components/_toast_region.html`): the
  shell base now includes the toast region once (`#bw-toast-region`,
  `aria-live="polite"`, four logical positions, default top-end), so
  every shell page has a working toast target. The tag validates intent
  (`success|warning|danger|info`; `neutral` raises) and duration
  (`short|normal|long|persistent`), always renders a close control, and
  gives danger toasts `role="alert"`. Delivery is server-rendered only:
  an htmx response appends via
  `hx-swap-oob="afterbegin:#bw-toast-region"`;
  the no-JS floor is a `django.contrib.messages` alert banner. Alpine:
  `bwToastRegion` (at most 3 visible, older collapse behind "+N more")
  and `bwToast` (auto-dismiss from the duration tokens, timer pauses on
  hover and focus-within, never steals focus); events `bw:toast:show`
  and `bw:toast:dismiss`.
- **Combobox** (`{% bw_combobox %}`): a form-field widget rendered
  inside the field chrome (label, help, errors, `aria-describedby`).
  The base markup is a fully working native `<select>` that remains the
  submitted control at all times; `bwCombobox` progressively enhances
  it with the hand-rolled APG combobox pattern
  (`aria-activedescendant`, typeahead filtering, chips with Backspace
  removal in `multiple` mode, `allow_create` affordance emitting
  `bw:combobox:create`). Server filtering (`filter_mode="server"`, the
  default) debounces at `--bw-debounce-search` and swaps the option
  list into the stable `bw-listbox-<id>` target; 422 re-renders
  rehydrate selection from the DOM.
- **Dismissible alert and badge**: `{% bw_alert %}`/`{% bw_badge %}`
  gain `dismissible` (default off, output unchanged). The close control
  renders hidden and is revealed at JS init; `bwDismissible` removes
  the element and emits `bw:dismiss`. Persistence stays host-owned.
- **Tokens**: `--bw-duration-toast-{short,normal,long}` (4s/6s/10s),
  `--bw-debounce-search` (300ms), `--bw-toast-max-width` (24rem), and
  `--bw-htmx-indicator-opacity` (0.6; the STA-006 in-flight dim
  treatment, implemented for the first time with the combobox listbox
  as its first consumer).

### Fixed

- htmx settle classes (`htmx-added`/`htmx-settling`/`htmx-swapping`)
  knocked classless prose out of the content-typography floor
  (`:where(p:not([class]))` and family) for the settle window, causing
  a visible layout bounce on any swap targeting classless content.
  Latent since the floor shipped in 0.5.0; the `:where()` lists now
  match elements carrying only htmx lifecycle classes.
- A `[class^="bw-"][hidden]` display floor: author `display` rules on
  brickwork components no longer silently defeat the `hidden`
  attribute (the combobox floor/enhanced split and toast collapse rely
  on it).

## [0.8.0] - 2026-08-01

Interactions I: the first tranche of the interactive component library on
the token substrate (spec 04-interfaces section 4b). Progressive
enhancement throughout: the no-JS floor IS the base markup and Alpine
upgrades ARIA at init. Alpine.js, @alpinejs/focus and htmx are host-owned
peers this package never bundles; they appear only as devDependencies for
the test harness.

### Added

- **JS bootstrap**: `brickwork/dist/brickwork.js` ships as an ES module
  exporting `registerBrickworkComponents(Alpine)`, which registers the
  semver-public Alpine components `bwDropdown`, `bwTabs` and `bwModal` on
  a host-owned Alpine instance (never calls `Alpine.start()`). Components
  dispatch namespaced events: `bw:dropdown:open/close`, `bw:tabs:change`,
  `bw:modal:open/close`.
- **Disclosure** (`components/_disclosure.html`): grouped exclusive
  disclosure on native `details name=`, zero JavaScript.
- **Dropdown** (`{% bw_dropdown %}`, `brickwork_interactions` tag
  library): APG menu-button keyboard map (arrows, Home/End, typeahead,
  Escape), ARIA upgraded at init; the no-JS floor is a plain link list.
- **Tabs** (`{% bw_tabs %}`): roving tabindex with MANUAL activation,
  optional `url_sync` via `history.replaceState`, optional `lazy_load`
  panels (`hx-get` + `hx-trigger="intersect once"` with skeleton content
  reserving the swap space); the no-JS floor is real links with the
  server-selected panel rendered.
- **Modal** (`components/_modal.html`, extend-consumed with
  `modal_title`/`modal_body`/`modal_footer` blocks): focus trap via
  wrapped `x-trap.inert.noscroll`, focus returned to the invoker on every
  dismissal route, `[data-bw-autofocus]` initial-focus hook, scrim and
  Escape dismissal. Server-rendered fragments swapped into the new
  `#bw-modal-root` (shell base, `display: contents`, zero footprint)
  auto-open, and a server `HX-Trigger: bw:modal:close` header dismisses
  from the response side.
- **CSS**: dropdown, tabs, modal and disclosure component sections in the
  shipped stylesheet, drawn entirely from existing tokens (elevation,
  z-index ladder, motion, focus, state overlays).
- **Test harness**: Playwright interactions suite (keyboard maps, focus
  routes, htmx swap paths, layout-shift guard) alongside the axe runs.

### Fixed

- `bwModal` captures its component root once at init; previously a
  dismissal invoked from an inline Alpine expression on a descendant
  (the `close_url` anchor) mutated `data-bw-open` on that descendant
  instead of the root, leaving the modal visually stuck open.
- `bwTabs` strips the server-rendered `bw-tabs__tab--active` class at
  init alongside `aria-current`; previously the server-selected tab kept
  its active underline permanently because the stylesheet keys the
  active visual on either that class (the no-JS floor) or
  `data-bw-active` (the JS-owned marker), and only the marker was being
  toggled.

## [0.7.0] - 2026-08-01

The craft round. Owner bar: next to Radix, the components still read as
mechanically generated; token identity alone does not fix control-level
drawing. Additive; nothing renamed. One class-stamping change recorded
below.

### Added

- **Drawn form controls**: `select.bw-input` gets `appearance: none`, an
  embedded chevron (`--bw-select-indicator` component token) and
  hover/focus physics matching text inputs; new `.bw-checkbox` and
  `.bw-radio` custom-drawn controls (checkbox tick is an alpha mask,
  `--bw-checkbox-glyph`, painted with `fg-on-accent` so it stays AA in
  both themes; radio uses the border-width dot). The global focus ring
  covers both natively.
- **Control physics**: inputs gain an inner top hairline and a soft
  accent halo beneath the accessibility outline on focus; solid primary
  and danger buttons gain a border in their own hue and exact icon-only
  squares; secondary buttons gain surface + hairline + elevation.
- **Surface finesse**: light-theme top-light on cards, table wrap and
  menu panels (dark keeps its elevation inset highlights); `::selection`
  accent wash; thin tokenised scrollbars on the table wrap and sidebar
  nav; empty-state icons sit on a tinted accent disc.

### Changed

- `bw_field_widget` class stamping: `CheckboxInput` and
  `CheckboxSelectMultiple` now stamp `bw-checkbox`, `RadioSelect` stamps
  `bw-radio` (per-option, `option_inherits_attrs` verified); `Select`
  keeps `bw-input`. Checkbox widgets no longer carry `bw-input`; a
  consumer targeting `.bw-input` for checkboxes re-targets the new class.

## [0.6.0] - 2026-08-01

The topbar layout release: CSS for the shell's existing `layout` ARG
(the-wall SHL-001, CORE). Additive and CSS-only; nothing renamed or removed,
no template restructuring: both layouts share one DOM.

### Added

- **Topbar-primary layout styling** for `shell/app.html`'s existing
  `layout="topbar"` ARG (previously the attribute rendered with no styling
  behind it). Under `[data-layout="topbar"]` the app becomes a single column:
  the sidebar restyles into a full-width horizontal nav band directly under
  the sticky topbar (hairline below instead of at the inline end, background
  unchanged), the top-level nav list flows as a wrapping inline row, links
  keep their radius/hover/active treatment with the 3px active marker moved
  from the leading edge to the bottom edge (same token), section labels
  render inline as overline separators, and the switcher slot sits inline at
  the row start with its hairline rotated to the trailing edge. Nested nav
  lists stay vertically stacked inside their parent item (no dropdown JS on
  the no-JS floor; a documented limitation). Below the `md` breakpoint the
  band hides exactly as the sidebar column does and the mobile drawer takes
  over, unchanged, in either shape. Every new rule is scoped under the
  attribute, so the sidebar layout's defaults are untouched.
- a11y gate: `list-topbar-light`/`list-topbar-dark` fixtures render the real
  list page in the topbar layout, so the axe (WCAG 2.2 AA) suite covers the
  band, the bottom active marker, the inline section labels, and the inline
  switcher slot in both themes.
- testapp: a `?layout=` context passthrough (validated to
  `sidebar`/`topbar`) so every harness page can render either shell shape.

## [0.5.0] - 2026-07-31

The pages release: the blocks include the rooms, not just the bricks
(spec: umbrella docs/specs/django-brickwork, merged as PR #115). Additive;
nothing renamed or removed.

### Added

- **Card** (`components/_card.html`): five semver-public regions
  (`card_header`/`card_title`/`card_actions`/`card_body`/`card_footer`),
  elevation-1 resting, `interactive`/`href` variant raising to elevation-2 on
  the raised surface (no transform), `bordered` flat variant, density-aware
  padding with `padding="sm|md|lg"` modifiers. An unfilled region emits no
  markup.
- **Stat tile** (`components/_stat.html`): label (overline voice), value on
  the new `--bw-stat-tile-value-size` token with tabular numerals, optional
  `trend`/`trend_label`/`icon`/`href`/`loading`/`size`. A trend ALWAYS
  renders a directional glyph plus a visually-hidden text fallback, so
  direction never rides on colour alone, even past a direction-less
  `trend_label` (BR-BW-TPL-007).
- **Page patterns** (`patterns/list.html`, `detail.html`, `dashboard.html`):
  extend-only compositions of the existing components with minimal
  semver-public block contracts; each renders a complete page with only its
  required context (BR-BW-TPL-006). Internal `patterns/_table_card.html`
  glue provides the card-wrapped table defaults.
- **Nav slot** (#21): `sidebar_switcher` and `mobile_nav_switcher` blocks in
  `shell/app.html`, empty by default, seated in a styled
  `bw-sidebar__switcher` container; brickwork ships the slot, never the
  switcher (BR-BW-NAV-007).
- Pattern scaffolding CSS: `bw-stat-grid` (responsive stat row),
  `bw-section-stack`, and a `bw-visually-hidden` utility.
- A scoped test suite for AC-BW-070..078; the seams testapp list page now
  extends the list pattern, a new dashboard page extends the dashboard
  pattern, and the axe gate covers both composed pattern pages in light and
  dark.

## [0.4.0] - 2026-07-31

The polish round. Owner directive on 0.3.0: "a lot tighter, but I am sure we
can go much further." Four design lenses (chrome, typography, components,
gestalt) critiqued the real rendered screenshots; the synthesis ships as
value-only retunes: no token, class, or block renamed or removed, every
changed text/border pair numerically re-verified for WCAG 2.2 AA in both
themes, all 77 derivation baselines recomputed and green.

### Changed

- **Chrome**: the light shell is now a white frame on a perceptible sunken
  canvas (light `surface-sunken` deepens to the gray-100 step, light
  `fg-muted` rises to hold AA on it); the dark theme moves from a black void
  to a graphite ladder (`surface` anchor lifts to oklch(0.18), `fg` softens
  to 0.93, every dark derived baseline re-anchored, `border-control`
  re-verified at 3.38:1); dark intent tints and `accent-subtle` calm down;
  dark elevation 1 and 2 gain the inset top highlight; empty sidebar
  header/footer regions are suppressed and the first nav row shares the
  topbar centreline.
- **Typography**: nav links and the account menu drop to the body-sm chrome
  scale; `heading-xl` moves to semibold (heading-2xl stays bold); table
  headers take the uppercase, tracked overline voice (definition-table keys
  deliberately keep sentence case); a **content-typography floor** styles
  unclassed h1-h6, p, ul and ol inside `.bw-content` onto the type roles via
  zero-specificity `:where()` rules, so consumer-authored markup lands on
  the hierarchy out of the box (any consumer CSS still wins).
- **Components**: a scoped `box-sizing: border-box` reset for all `bw-`
  classes (fixes the clipped full-width input; the library is now correct
  without a consumer preflight); forms, fields and the error summary cap at
  the 32rem measure with a proper actions row; field errors and the
  required marker move to the text-duty `danger-fg` tier; the error summary
  joins the tinted-border family with a styled list; primary and danger
  buttons gain resting elevation and a pressed inset; ghost buttons recede
  to muted ink; the nav badge becomes a quiet bordered chip; tables gain
  tabular numerals, last-row border cleanup, hover-revealed sort carets and
  a prose-capped definition card; alerts and menu panels join the radius-lg
  card family; `--bw-content-max-width` defaults to 72rem with a centred
  content column.

### Deliberately declined

- Topbar backdrop blur (the `--bw-backdrop-blur` name stays reserved) and an
  accent-coloured nav badge; both recorded in the critique synthesis.

## [0.3.0] - 2026-07-31

Beautiful by default (ADR-054 Phase a). The founding statement made real: a
developer who installs brickwork and writes no theme gets a genuinely designed
dashboard, in light and dark. Additive and non-breaking: 168 tokens added,
zero renamed or removed; every 0.2.4 name, class, block, and context variable
keeps working. Default LOOK values change throughout (a MINOR under the
value-change rule, gated by the axe WCAG 2.2 AA run in both themes).

### Added

- **The complete token vocabulary** (`docs/DESIGN.md` is the canonical
  reference): a six-level elevation scale (`--bw-elevation-0..5`, light plus
  authored dark with inset ambient highlights), state overlays
  (`--bw-state-hover-overlay` / `-active-overlay` / `-selected-bg`), surface
  additions (`surface-overlay` scrim, `fg-subtle`), six-tier intents
  (`-border`, `-strong`, `-fg`, `-on-fg` join base and `-subtle` for
  danger/success/warning/info), `border-control` (WCAG 1.4.11-compliant input
  boundary), focus geometry (`--bw-focus-ring-width/-offset/-style`), a named
  z-index scale (`--bw-z-*`), motion (`--bw-duration-*`, `--bw-ease-*`,
  composite `--bw-transition-*`), twelve type roles
  (`--bw-text-<role>-{family,size,line-height,weight,tracking}`), font-scale
  extensions (2xs/3xs and 3xl/4xl/5xl, new line-heights and tracking), spacing
  infill (px, 0-5, 1-5, 7, 9, 11, 16, 20, 24), radius none/xl/2xl, border
  widths, control heights, touch-target minimum, max-widths, four density
  tokens (topbar-height, section-gap, card-padding, page-gutter-inline), nav
  and breadcrumb roles, and `--bw-menu-min-width`.
- **Live derivation**: derived colour tokens are emitted as `color-mix(in
  oklab, ...)` expressions over the load-bearing set, so a brand that authors
  ~7 tokens (surface, fg, border, accent, danger, success, warning) gets the
  whole family recoloured in-browser with no rebuild. Every derived token
  remains individually overridable; a derivation-verification test recomputes
  each expression against its `$value` baseline (L, C, alpha, and hue).
  Mixes run in oklab deliberately: browsers give `oklch(1 0 0)` an explicit
  hue of 0, so oklch-space mixing rotates tint hues toward 0.
- **Breadcrumbs** (#25): `components/_breadcrumbs.html` fills the reserved
  `breadcrumbs` block; last crumb always unlinked with `aria-current="page"`,
  separators carry empty accessible text, renders nothing without crumbs.
- **Account menu** (#25): `components/_account_menu.html` fills
  `topbar_account_menu`; a native details/summary disclosure (no JS, no ARIA
  menu roles by design), elevation-3 raised panel, fade-in-up entrance,
  optional `menu_open` initial-open flag, danger item at AA on the raised
  surface in both themes.
- **Multi-view active state** (#20): `NavItem.active_url_names` widens active
  matching to secondary view names (the link target stays `url_name`;
  placed last in the field list so 0.2.4 positional construction is safe).
  `validate_nav_config` rejects `active_url_names` without `url_name`.
- **Selected rows**: `rows[].selected` adds `bw-data-table__row--selected`
  consuming `--bw-state-selected-bg` (stacking: zebra, then selected, then
  hover overlay).

### Changed

- **Every component consumes the vocabulary**: tables become elevation-1
  cards with a sunken header band, zebra striping (even rows, records variant
  only) and hover overlays; buttons gain pressed states, per-variant hovers,
  and label-role typography; inputs gain the compliant boundary, hover/focus
  border treatment, and disabled styling; alerts and badges use the intent
  tier tokens (tinted borders, `-fg` text at AA on the tints); empty states,
  page headers, form errors, pagination, skeletons, the filter bar, the auth
  panels, the drawer, and the nav all adopt elevation, type roles, motion
  tokens, and state overlays. Every hardcoded 1px/2px/3px, z-index,
  box-shadow, duration, easing, font-size and weight literal is now a token.
- **z-index values renumbered** onto the named scale: topbar 10 to 20
  (sticky), drawer 20 to 30, skip link 100 to 60. A consumer who layered
  custom chrome against the old literals should re-check stacking against
  `--bw-z-*`.
- **Focus ring** reaches `summary` elements (account-menu and drawer
  triggers) and is fully tokenised; geometry is an accessibility floor, only
  its colour is brand-tunable (at 3:1 minimum).
- Font stacks completed additively (Noto Sans plus emoji fallbacks in sans,
  Courier New in mono).

### Fixed

- Nav specificity defect: hovering the active item no longer replaces the
  active tint (overlays now layer on top of it).
- Disabled nav rows align with enabled rows (transparent marker border) and
  no longer stack colour dimming with opacity.
- Skeleton visibility on the sunken workspace background.
- Reduced motion: the spinner freezes to `animation: none` and the
  account-menu caret stops transitioning under `prefers-reduced-motion`.

### Documentation

- `docs/DESIGN.md`: the complete token reference (values, derivations,
  component maps, semver rules). Records one deliberate correction to
  ADR-054 section 3: custom-property fallback emission does not work as
  described, so 0.3.0 ships color-mix only, no relative-colour syntax.
- README status, BRANDING.md (the seven-token brand contract with a worked
  light+dark example), frontend/README.md, tokens source README,
  CONTRIBUTING.md and SECURITY.md placeholder fills, pilot adoption brief.

## [0.2.4] - 2026-07-31

Pilot-driven ergonomics, correctness fixes, and a docs sweep, from the agentpm
and consentics breadth rounds plus the icvlocal demo. No breaking changes; all
additions are optional and the sort-key change is back-compatible.

### Fixed

- **Theme wiring: the shell is no longer silently unstyled** (#22). The shell
  reads `bw_theme` / `bw_density` / `bw_dir` / `bw_lang`, but
  `resolve_theme_attributes` returns `theme` / `density` / `dir` and no language,
  so a consumer dropping the service output straight into context got an
  unstyled shell with no error. Ships a ready-made context processor
  `brickwork.context_processors.theme` that maps the service output onto the
  `bw_*` names and adds `bw_lang` (from the active language); add it to
  `TEMPLATES[...]["OPTIONS"]["context_processors"]` and the shell is wired with
  no hand mapping. An optional `BRICKWORK_THEME_RESOLVER` setting (dotted path)
  supplies per-user/per-tenant theming.
- **`_data_table.html` sortable columns need only `sort_key` now** (#23). Sorting
  previously required the undocumented `sort_key_desc` and `next_sort` column
  keys; without them a header rendered but did not sort, silently. The template
  now derives the descending key (`-<sort_key>`) and the next-click toggle from
  `sort_key` plus the shared `current_sort`, so a consumer supplies only those
  two. Passing an explicit `sort_key_desc` / `next_sort` still overrides the
  convention (back-compatible).
- **`tokens/__init__.py` docstring named the Tailwind bridge `theme.css`** (#26);
  the shipped file is `tailwind-theme.css`. A consumer copying the path got a
  404. One-line docstring correction.

### Added

- **`_filter_bar.html` component** (#15). A structure-only inline bar of
  consumer-supplied filter fields above a list/table: each field renders
  through `forms/_field.html`, with a documented `hx-get`/`hx-target` swap
  contract for progressive enhancement and a no-JS `<form method="get">` floor.
  No new JavaScript.
- **`_data_table.html` definition-list mode** (#18). `variant="definition"`
  renders a key/value fact table for one entity (a detail screen's "facts about
  this thing", the `<dl>`-shaped case) from `rows=[{label, value}]`, with the
  label as a proper `<th scope="row">` and the same token styling as the
  columnar table. The default `variant="records"` is unchanged.
- **`_data_table.html` clickable rows** (#10). A record row with a `url` now
  renders its first cell as a link to that URL (the documented `rows[].url` key
  previously did nothing). A linked row gets the `bw-data-table__row--linked`
  class.
- **`NavItem.kwarg_name`** (#19). The declarative common case of
  `url_kwargs_from_request`: copy one route parameter from the active route into
  an item's reverse kwargs. `kwarg_name="slug"` copies same-named;
  `kwarg_name=("project_slug", "slug")` reads the source name the route uses and
  reverses under the target name the item's URL expects, so an app that names
  the same parameter differently across routes no longer hand-writes a fallback
  callable. `url_kwargs_from_request` stays for genuinely complex cases and wins
  when both are set.

### Documentation

- README gains a **Usage** section documenting the tag-vs-`{% include %}`
  distinction (which components are `{% bw_* %}` tags vs structural includes) and
  the `{% bw_icon %}` decorative/label requirement (#11).

## [0.2.2] - 2026-07-31

### Fixed
- `{% bw_icon %}` and the loading spinner are now actually sized by their size
  token (#16). Both put the `--bw-icon-size-*` token into the SVG's `width` and
  `height` **attributes**, but SVG geometry attributes do not accept CSS
  `var()`, so the value was invalid and dropped: every icon fell back to the
  300x150 SVG default and `size="sm|md|lg|xl"` (ICO-004) had no visible effect.
  The size is now applied as the `--bw-icon-size` CSS custom property (set inline
  on the SVG), which `.bw-icon` / `.bw-spinner` read for their `inline-size` /
  `block-size`. The size stays token-driven (density and brand aware) and RTL
  correct via logical properties. Tests assert the token is applied as the custom
  property and that no `width="var("` / `height="var("` attribute is emitted.

## [0.2.1] - 2026-07-31

### Fixed
- `--bw-color-info*` no longer resolves to the same value as `--bw-color-accent*`
  (#13). Both semantic roles mapped to the same blue primitive, so `info` (a
  status/notice role) and `accent` (brand action) were byte-identical and
  indistinguishable in any UI that used both. `info` now maps to its own cyan
  primitive, giving it an independent hue. A regression test asserts the two roles
  differ. Found by the icvlocal demo Wall, which colour-codes by role.

## [0.2.0] - 2026-07-30

Adoption round: four findings from the agentpm pilot (the second, no-JS,
object-scope-authorised consumer) resolved. All additive and backward-compatible.

### Added
- **Route-parameter-dependent nav URLs** (#5). `NavItem` gains
  `url_kwargs_from_request(resolver_match) -> dict`, an optional callable that
  derives reverse kwargs from the current request's route at render time and
  merges them over the static `url_kwargs`. This lets a project-scoped item
  (`projects/<slug>/documents/`) live in the sidebar even though `<slug>` is only
  known per request. `{% bw_nav %}` is now `takes_context=True` and reads
  `request.resolver_match` automatically. If the kwargs are not yet available, the
  item follows `BRICKWORK_NAV_FALLBACK` like any unresolvable URL, never a 500.
- **Typography tokens** (#7). New `--bw-font-family-{sans,display,mono}` plus a
  `--bw-font-size-*` / `--bw-font-weight-*` / `--bw-font-line-height-*` scale. The
  shell and page-header consume them, so an app rebrands its typeface token-first
  (override `--bw-font-family-sans`) instead of reaching into brickwork's classes.
  Default is a neutral system-font stack.
- **`docs/BRANDING.md`** (#8): a token-first branding guide covering colour
  bridging from a lean palette (which tokens are safe to collapse), the
  typography tokens, and the four axes, including how to bridge a
  `prefers-color-scheme` / Tailwind `dark:` app onto brickwork's `data-theme`
  contract (which stays required so dark stays authored-not-derived,
  BR-BW-TOK-002).

### Changed
- **`NavContext.permission_checker` is now optional** (#6), defaulting to
  permissive (everything visible). An app that authorises per object/scope in the
  view (RBAC, membership) no longer has to pass a stub `lambda _p: True`; it
  relies on its own mandatory view-level enforcement (BR-BW-NAV-005: nav
  visibility is display, never authorisation). Supplying a checker still works
  exactly as before. `feature_checker` was already optional.

### Fixed
- Template comments no longer render as visible text. Three shipped templates
  (`shell/base.html`, `forms/_field.html` x2) used a multi-line `{# ... #}` inline
  comment; Django's `{# #}` inline comment is single-line only, so a comment
  spanning a newline is not stripped and renders literally to the page (the
  skip-link note and the form-field aria/error notes appeared as visible text
  above every field). Converted to `{% comment %}` blocks. Two regression tests
  added: a render assertion that no comment text/markers leak, and a source-level
  guard that scans every shipped template for the multi-line-`{# #}` anti-pattern
  so the whole bug class cannot recur. Found live on the first deployed consumer
  (demo.vendablyconnect.com).

### Fixed
- `collectstatic` no longer fails for consumers using a `ManifestStaticFilesStorage`
  (the standard production static storage, incl. WhiteNoise's compressed-manifest
  variant). The generated `tailwind-theme.css` header comment contained an example
  `@import "tailwindcss"`; Django/WhiteNoise rewrite `@import`/`url()` targets by
  regex WITHOUT skipping comments, so it was treated as a real reference to a
  non-existent `brickwork/dist/tailwindcss` and raised `MissingFileError`,
  breaking every consumer's `collectstatic`. The comment is reworded to describe
  the import in prose, and a regression test asserts no shipped CSS carries an
  `@import "..."` or resolvable `url(...)`. Found by the first external consumer
  (icvlocal.com) adopting 0.1.0.

First release: the Phase-0 vertical slice. Within the `0.x` grace window per the
spec's versioning discipline, the contracts stay stable-in-intent but are not yet
1.0-guaranteed (1.0 signals both v1 pilots have cut over).

### Added

Phase 0: the v1 vertical slice. Proves the substrate end-to-end (115 Python
tests + 9 axe/no-JS checks green, coverage 99.67%).

- **Icon registry + `{% bw_icon %}`** (contract: token/template): a name -> SVG
  registry (the public contract) seeded from a curated Lucide subset (ISC +
  MIT-for-Feather, both in `NOTICE`). Injection-safe (name-referenced, never raw
  `|safe`), a11y-enforced (decorative XOR label, ICO-007; icon-only button
  requires an accessible name, ICO-008), loud on an unknown name (ICO-013),
  RTL-flip for directional icons (ICO-014), size tokens (ICO-004).
- **Token layer** (contract: token): DTCG source -> Style Dictionary ->
  stable-named `tokens.css` (`--bw-*` on `:root` + `[data-theme="dark"]` +
  `[data-density=*]`), a Tailwind `@theme inline` bridge, and a JS re-export.
  oklch, dark authored not derived (BR-BW-TOK-002/003), four composable axes.
- **App shell** (`shell/app.html`, `auth.html`, `centred.html`) with named
  blocks and a working no-JS floor (BR-BW-HTMX-001): no `<script>` in the bare
  shell, native `<details>` sidebar toggle + mobile drawer, a skip link, logical
  CSS properties throughout for RTL.
- **Navigation** (contract: navigation): `NavItem`/`NavContext` dataclasses (with
  `badge`, `external_url`, and a section-header variant), a `resolver_match`-based
  active-route resolver (never `path.startswith`), duplicate-key validation at
  import, host-injected permission/feature/policy visibility, and a `safe_reverse`
  that never 500s. Recursive `nav/_nav.html` via Django 6.0 `{% partialdef %}`.
- **Components**: button (icon-only a11y, loading spinner), badge, alert, page
  header, empty state (no-data/no-results), pagination, and a structure-only
  `data_table` (server-side sort, stable per-row swap ids; not virtualisation).
- **Forms + the 422 HTMX contract** (contract: interaction): an accessible field
  renderer (`aria-invalid`/`aria-describedby` on the input), and the
  `hx-target="this" hx-swap="outerHTML"` 422 validation swap, with a full-page
  no-JS fallback that is itself a working page.
- **Theme axes**: `resolve_theme_attributes` (settings defaults + a host
  `theme_resolver`, optional per-tenant logo), exercised for dark mode + density.
- **CI**: the load-bearing accessibility gate is now real (axe-core WCAG 2.2 AA
  against the rendered pages in light AND dark, plus a no-JS floor suite and a
  keyboard check), and the frontend build gate rebuilds + verifies the artefacts.

### Notes
- Flat `BRICKWORK_DEFAULT_*` settings (theme/density/dir + `NAV_FALLBACK`),
  default theme `light`.
- Interaction primitives (modal, toast, dropdown, combobox) are intentionally
  NOT in this slice; they are consentics-only and land later, tagged
  `[v1-single-consumer]`.

### Changed
- Scaffold reconciliation: `saas_ui` -> `brickwork` throughout (app config, template
  and static paths), and the settings shape moved from a nested `BRICKWORK` dict
  to the flat `BRICKWORK_DEFAULT_*` documented in the spec.

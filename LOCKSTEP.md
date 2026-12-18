# Lockstep with icvoss/brickwork (Wave D)

Tracks [django-brickwork#718](https://github.com/icvoss/django-brickwork/issues/718)
and umbrella ADR-119.

## Rule

Once a unit is **migrated**, its editorial home is `icvoss/brickwork`. This
repository keeps a **release mirror** of source that still lives here, and
**vendors published npm dist** for the token and CSS substrate. Do not edit
mirrored files here and treat that as source: change the monorepo, then
sync and, for tokens/CSS, publish `@bwui/*` and bump the pins below.

## Shipped token and CSS artefacts (npm, 0.12.0, django-brickwork 4.16.0)

The wheel's `static/brickwork/dist/{tokens.css,tailwind-theme.css,tokens.js,token-manifest.json,brickwork.css}`
are produced from published packages during `npm run build`. django-brickwork
4.7.4 pinned `@bwui` at 0.1.16 (forge chrome, nav section-fold styles, the OQ-SZ-3 display icon
ramp and wave-b density geometry). The 0.1.17 pin added the nav flyout disclosure pattern
(icvoss/brickwork#289), the CSS defect fixes (icvoss/brickwork#290, including
`--bw-color-danger-on-fg`) and the component options (icvoss/brickwork#288). The 0.1.18 pin
removes component outer margins (icvoss/brickwork#317), makes dark treatments token-driven
(#315), unifies focus rings on the focus tokens (#318), drops `.bw-demo-barchart` (#319) and
validates closed options inside the templates (#320). The 0.1.19 pin adds the free commerce
components (`.bw-price`, `.bw-product-card`, `.bw-product-grid`, `.bw-cart-summary`) and the
media picker and media field (icvoss/brickwork#357). The 0.2.0 pin carries foundation v2
(icvoss/brickwork#360: 14px comfortable body text, 36px comfortable controls, `--bw-control-radius`,
a sevenths type scale and a sans display face) and styles the product gallery, choice cards and
compare components (icvoss/brickwork#359). The 0.2.1 pin keeps the CTA bleed link at the 24px
target floor (icvoss/brickwork#362). The 0.2.2 pin raises the navigation family
(icvoss/brickwork#363): 32px sidebar and menu rows, a neutral active row without the
inline-start marker, control-height tabs and pagination, and restyled menubar, context
menu and command palette. The 0.3.0 pin draws checkboxes and radios at a 16px box inside a
24px target (icvoss/brickwork#365), retunes the light accent and danger hues, rounds cards
and alerts to `--bw-radius-xl` with a single elevation, and quietens tone badges
(icvoss/brickwork#366). The 0.4.0 pin adds states for tags, one-time code, kbd, window
control, form errors and file tree, and lets a page header take the free track of
`.bw-page-header-region` (icvoss/brickwork#367). The 0.5.0 pin carries the full component quality pass
(icvoss/brickwork#368): balanced hero padding and layouts, pressed button states, one tone
family for feedback, date picker fixes, data table states, avatar presence and chart card
legends. The 0.6.0 pin adds the CSS for twenty-six new
components and patterns and fixes dark danger buttons, dark disabled controls, the dark
switch, inline SVG icon sizing and theme-region radius (icvoss/brickwork#369). The 0.7.0 pin
adds the `.bw-site` column and the overlay clearance for the ADR-130 layouts, sets page
titles in the sans family (icvoss/brickwork#310) and pairs the notification count with the
solid danger tokens (icvoss/brickwork#291). The 0.8.0 pin adds the motion layer (`motion.css`:
scroll reveals, stagger, scroll sections, carousel, marquee, pointer effects, overlay motion),
the visual layer (`visual.css`: squircle, glass, grain, auto contrast, tint) and the native
overlay CSS (icvoss/brickwork#377 to #383). The 0.8.1 pin makes parallax and scroll zoom
follow the page scroll (`overflow: clip` frames, the new `.bw-parallax-frame`; icvoss/brickwork#384). The 0.9.0 pin adds
the page layout grid for `brickwork/layout/page.html` (inset or full-height start and end sidebars,
sticky sidebars, centred main; icvoss/brickwork#386). The 0.10.0 pin adds the contained page
width and the phone navigation drawer for navigation sidebars (icvoss/brickwork#389). The 0.10.1 pin
stacks the open mobile header menu, adds the app shell drawer scrim and sizes the labelled rail track
(icvoss/brickwork#392). The 0.11.0 pin adds the marketing footer with a brand column and tightens the
footer link groups (icvoss/brickwork#407). The 0.11.1 pin sets three footer groups across on
phones (icvoss/brickwork#409). The 0.12.0 pin carries the accessibility sweep
(icvoss/brickwork#411): the site header marks the current page again and a button inside
`.bw-prose` keeps its own ink.

| Package | Pin | Dist files in the wheel |
|---|---|---|
| `@bwui/tokens` | `0.12.0` | `tokens.css`, `tailwind-theme.css`, `tokens.js`, `token-manifest.json` (copied) |
| `@bwui/css` | `0.12.0` | `brickwork.css` (minified with lightningcss; includes index extras and document a11y from [icvoss/brickwork#11](https://github.com/icvoss/brickwork/issues/11), disclosure exit from 0.1.14, plus density / display-icon work from 0.1.15, forge chrome and `.bw-nav__section-fold` from 0.1.16, flyout disclosure, CSS defects and component options from 0.1.17, margin removal, token-driven dark treatments and one focus-ring spelling from 0.1.18, commerce and media picker from 0.1.19, foundation v2 and the gallery gap components from 0.2.0, the navigation raise from 0.2.2, the choice-box contract and colour retune from 0.3.0, thin-component states from 0.4.0, the full component quality pass from 0.5.0, the new components and fixes from 0.6.0, the site-chrome column and sans page titles from 0.7.0, the motion and visual layers from 0.8.0, the parallax and scroll zoom fix from 0.8.1, the page layout grid from 0.9.0, the contained width and navigation drawer from 0.10.0, the navigation fixes from 0.10.1, the marketing footer from 0.11.0, footer groups on phones from 0.11.1, the accessibility sweep from 0.12.0) |

Integrity: `src/brickwork/static/brickwork/dist/bwui-pin.json` records the
installed versions. CI's frontend-build job runs `npm ci` then `npm run build`
and fails if those artefacts differ from the committed copies.

Pip consumers never run npm. They still `{% static %}` the same filenames.

## Migrated source units (tokens and CSS 2026-09-28; templates and frontend JS 2026-09-29)

DTCG JSON and CSS layer files remain a **source mirror** so Python contract
tests can read them without Node. They are not compiled in this repo any more
for the shipped CSS/token files.

| Unit | Monorepo canon | Mirror here | Manifest key |
|---|---|---|---|
| Tokens (DTCG) | `packages/tokens/src/dtcg` | `src/brickwork/tokens/source/*.tokens.json` | `units.tokens` |
| CSS product layers | `packages/css/src/layers` | `frontend/src/{shell,nav,components,marketing}.css` | `units.css` |
| Templates | `django/templates/{brickwork,brickwork_marketing}` | `src/brickwork/templates/brickwork`, `src/brickwork/marketing/templates/brickwork_marketing` | `units.templates` |
| Frontend JS and Vite entry | `django/frontend/src/{js/,index.js,index.css}` | `frontend/src/{js/,index.js,index.css}` | `units.frontend-js` |

Integrity for the source mirrors: `lockstep-manifest.json` (sha256 of each
mirrored file). CI asserts local files match the manifest, and that no
mirrored file exists outside it.

Alpine registration JS (`brickwork.js`) is still compiled here with Vite
from the frontend-js mirror. That unit is not an npm package.

## Sync

From a local oss checkout that includes both repos:

```bash
# Preferred: push from monorepo
cd ~/Projects/oss/private/brickwork
node scripts/sync-to-django.mjs --django ~/Projects/oss/public/django-brickwork

# Or pull into Django
cd ~/Projects/oss/public/django-brickwork
node scripts/sync-from-monorepo.mjs
```

Then, when `@bwui/tokens` or `@bwui/css` has a new published version, bump
the pins in `package.json`, run `npm install` and `npm run build`, and
commit the lockfile plus regenerated `static/brickwork/dist` artefacts.

A source-only sync without an npm publish does not change the wheel's CSS.

## Not yet migrated

Explicitly residual; these stay editorial here until a later packaging cutover:

- Python templatetags and inclusion tags (`src/brickwork/templatetags`)
- Python package layout and the PyPI publish pipeline
- Gallery HTML in monorepo vs Django examples (parallel artefacts OK until
  gallery unit is marked migrated)

## Fleet pins

Consumers keep pinning `django-brickwork` from PyPI by name. No silent dual
canon for migrated units: a change that only lands in one repo is a defect.
Token and CSS values that reach the browser come from the `@bwui/*` version
recorded in `bwui-pin.json`, not from a second compile of the source mirror.

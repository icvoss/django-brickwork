Accessibility sweep (WCAG 2.2 AA plus axe best practice) across the shipped templates and examples, synced from icvoss/brickwork:

- `_pricing_tier.html` takes `heading_level` ("2", "3" default, "4"), registered in `appearance.COMPONENT_OPTIONS`; `_pricing_table.html` picks the level so tier names never skip one (brickworkui.com live audit #24). `examples/marketing/pricing.html` passes "2" under its hero.
- `_preview_frame.html` takes an optional `label`; a caption or label names the viewport region, and `_proof_collage.html` names each tile's frame, so frames are distinct landmarks.
- `{% bw_chart_data_table %}` in `hidden` mode renders no `role="region"`, name or tab stop on its wrapper.
- An empty `_data_table.html` with no empty-state copy shows default copy instead of an empty `<h2>`.
- Examples: `app/confirm.html` and `app/error-maintenance.html` have an `<h1>`; the comparison table's button row has a row header; the compact listing table's scroll region has its own name.
- The axe gate (`a11y/axe.spec.mjs`, `a11y/archetypes.spec.mjs`) now runs axe's `best-practice` rules on every whole page as well as WCAG 2.2 AA.

The CSS halves of these fixes (the site header current-page marker, live audit #3, and buttons inside `.bw-prose`, live audit #5) reach the wheel with the next `@bwui` pin.

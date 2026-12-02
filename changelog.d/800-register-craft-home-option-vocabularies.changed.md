- **Every closed option the Brickwork templates validate is now registered, so
  vendoring the next template release does not break renders**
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
  naming the allowed set instead of rendering a class with no CSS. The chip
  `size` set stays `sm`, `md` until icvoss/brickwork's `xs` to `xl` is adopted.

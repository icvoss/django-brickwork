- **`bw_page_option` filter** for the page layout (icvoss/brickwork#386):
  `brickwork/layout/page.html` sets each option from a block a child template
  overrides, wrapped in `{% filter bw_page_option:'<option>' %}`. The filter
  raises `TemplateSyntaxError` for a value outside the closed set
  (`start_sidebar_style` and `end_sidebar_style`: `inset` or `full`;
  `sticky_sidebars`: `on` or `off`; `main_width`: `page` or `centred`). The
  layout template itself arrives with the next `@bwui` lockstep sync.

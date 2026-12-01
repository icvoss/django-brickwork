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

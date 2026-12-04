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
- Templates and CSS are mirrored from icvoss/brickwork. The CSS ships in the
  wheel with the next `@bwui/css` pin; until then the new classes are listed
  in the class contract's `PENDING_BWUI_CSS_PIN`.

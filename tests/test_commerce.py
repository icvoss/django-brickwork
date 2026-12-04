"""Commerce components: price, product card, product grid, cart summary.

The template half lives in icvoss/brickwork (docs/components/commerce.md).
These tests pin the tag argument validation, the accessibility semantics the
templates promise, and the closed options an ``{% include %}`` validates.
Checkout progress is the Stepper (``_stepper.html``), covered by its own tests.
"""

from __future__ import annotations

from decimal import Decimal

import pytest
from django.middleware.csrf import get_token
from django.template import Context, Template
from django.template.exceptions import TemplateSyntaxError
from django.template.loader import render_to_string
from django.test import RequestFactory


def _render(src: str, **ctx: object) -> str:
    return Template("{% load brickwork_components %}" + src).render(Context(ctx))


# --- bw_price ----------------------------------------------------------------


def test_price_renders_the_preformatted_amount() -> None:
    out = _render('{% bw_price "£24.00" %}')
    assert 'class="bw-price bw-price--size-md"' in out
    assert '<span class="bw-price__amount">£24.00</span>' in out
    assert "bw-price__compare" not in out
    assert "Sale price" not in out


def test_price_sale_is_announced_not_only_struck_through() -> None:
    out = _render('{% bw_price "£24.00" compare_at="£30.00" %}')
    assert "bw-price--sale" in out
    assert '<span class="bw-visually-hidden">Sale price </span>' in out
    assert '<s class="bw-price__compare"><span class="bw-visually-hidden">Original price </span>£30.00</s>' in out


def test_price_note_and_size() -> None:
    out = _render('{% bw_price "£9" note="/ month" size="lg" %}')
    assert "bw-price--size-lg" in out
    assert '<span class="bw-price__note">/ month</span>' in out


@pytest.mark.parametrize("value", [24, 24.0, Decimal("24.00")])
def test_price_rejects_a_bare_number(value: object) -> None:
    with pytest.raises(TemplateSyntaxError, match="pre-formatted display string"):
        _render("{% bw_price amount %}", amount=value)


def test_price_requires_an_amount() -> None:
    with pytest.raises(TemplateSyntaxError, match="non-empty amount"):
        _render('{% bw_price "" %}')


def test_price_rejects_an_unknown_size() -> None:
    with pytest.raises(TemplateSyntaxError, match="size must be one of"):
        _render('{% bw_price "£1" size="xl" %}')


def test_price_include_validates_size() -> None:
    with pytest.raises(TemplateSyntaxError, match="size"):
        render_to_string("brickwork/components/_price.html", {"amount": "£1", "size": "huge"})


# --- bw_product_card -----------------------------------------------------------


def test_product_card_title_is_the_stretched_link_and_image_is_decorative() -> None:
    out = _render('{% bw_product_card "Linen shirt" "/p/1/" image_url="/m/1.jpg" %}')
    assert out.strip().startswith('<article class="bw-product-card">')
    assert (
        '<h3 class="bw-product-card__title"><a class="bw-product-card__link" href="/p/1/">Linen shirt</a></h3>' in out
    )
    assert 'alt=""' in out


def test_product_card_image_alt_when_supplied() -> None:
    out = _render('{% bw_product_card "Shirt" "/p/1/" image_url="/m/1.jpg" image_alt="Navy, front view" %}')
    assert 'alt="Navy, front view"' in out


def test_product_card_featured_layout_and_heading_level() -> None:
    out = _render('{% bw_product_card "Shirt" "/p/1/" layout="featured" heading_level=2 %}')
    assert 'class="bw-product-card bw-product-card--featured"' in out
    assert '<h2 class="bw-product-card__title">' in out


def test_product_card_renders_price_through_the_price_unit() -> None:
    out = _render(
        '{% bw_product_card "Shirt" "/p/1/" price="£45.00" compare_at_price="£60.00" price_note="inc. VAT" %}'
    )
    assert "bw-price bw-price--sale" in out
    assert "£60.00" in out
    assert "inc. VAT" in out


def test_product_card_cart_form_posts_hidden_fields_with_csrf() -> None:
    request = RequestFactory().get("/")
    token = get_token(request)
    template = Template(
        '{% load brickwork_components %}{% bw_product_card "Shirt" "/p/1/" cart_action="/cart/add/" cart_fields=f %}'
    )
    from django.template import RequestContext

    out = template.render(RequestContext(request, {"f": {"product": 7, "quantity": 1}}))
    assert '<form class="bw-product-card__form" method="post" action="/cart/add/">' in out
    assert 'name="csrfmiddlewaretoken"' in out
    assert token  # a real token was minted for the request
    assert '<input type="hidden" name="product" value="7">' in out
    assert '<input type="hidden" name="quantity" value="1">' in out
    assert 'type="submit"' in out
    assert "Add to cart" in out


def test_product_card_unavailable_disables_the_button_with_text() -> None:
    out = _render('{% bw_product_card "Shirt" "/p/1/" cart_action="/cart/add/" unavailable=True %}')
    assert "bw-product-card--unavailable" in out
    assert "disabled" in out
    assert "Sold out" in out
    assert "Add to cart" not in out


def test_product_card_without_cart_action_renders_no_form() -> None:
    out = _render('{% bw_product_card "Shirt" "/p/1/" %}')
    assert "<form" not in out


@pytest.mark.parametrize(
    ("src", "message"),
    [
        ('{% bw_product_card "" "/p/1/" %}', "non-empty title"),
        ('{% bw_product_card "Shirt" "" %}', "href"),
        ('{% bw_product_card "Shirt" "/p/1/" layout="grid" %}', "layout must be one of"),
        ('{% bw_product_card "Shirt" "/p/1/" heading_level=5 %}', "heading_level must be one of"),
        ('{% bw_product_card "Shirt" "/p/1/" badge="New" badge_variant="hot" %}', "badge_variant must be one of"),
        ('{% bw_product_card "Shirt" "/p/1/" compare_at_price="£9" %}', "needs price="),
        ('{% bw_product_card "Shirt" "/p/1/" cart_fields=f %}', "needs cart_action="),
        ('{% bw_product_card "Shirt" "/p/1/" cart_action="/c/" cart_fields="x" %}', "must be a mapping"),
    ],
)
def test_product_card_validation(src: str, message: str) -> None:
    with pytest.raises(TemplateSyntaxError, match=message):
        _render(src, f={"product": 1})


def test_product_card_include_validates_layout() -> None:
    with pytest.raises(TemplateSyntaxError, match="layout"):
        render_to_string("brickwork/components/_product_card.html", {"title": "A", "href": "/a/", "layout": "grid"})


# --- bw_product_grid -----------------------------------------------------------

_PRODUCTS = [
    {"title": "Shirt", "href": "/p/1/", "price": "£45.00"},
    {"title": "Socks", "href": "/p/2/", "price": "£8.00"},
]


def test_product_grid_is_a_named_list_of_cards() -> None:
    out = _render('{% bw_product_grid products heading="New in" columns=3 %}', products=_PRODUCTS)
    assert (
        '<section class="bw-product-grid bw-product-grid--cols-3" id="bw-product-grid" '
        'aria-labelledby="bw-product-grid-heading">'
    ) in out
    assert '<h2 class="bw-product-grid__heading" id="bw-product-grid-heading">New in</h2>' in out
    assert '<ul class="bw-product-grid__items" role="list">' in out
    assert out.count('<li class="bw-product-grid__item">') == 2
    # cards sit one heading level below the grid heading
    assert out.count('<h3 class="bw-product-card__title">') == 2


def test_product_grid_auto_columns_emit_no_modifier() -> None:
    out = _render("{% bw_product_grid products %}", products=_PRODUCTS)
    assert 'class="bw-product-grid"' in out
    assert "<div" in out and "<section" not in out


def test_product_grid_label_names_a_headingless_grid() -> None:
    out = _render('{% bw_product_grid products label="Related products" id="related" %}', products=_PRODUCTS)
    assert 'id="related" aria-label="Related products"' in out


def test_product_grid_heading_level_three_gives_level_four_cards() -> None:
    out = _render('{% bw_product_grid products heading="Related" heading_level=3 %}', products=_PRODUCTS)
    assert '<h3 class="bw-product-grid__heading"' in out
    assert '<h4 class="bw-product-card__title">' in out


def test_product_grid_empty_message() -> None:
    out = _render('{% bw_product_grid products empty_message="Nothing in this collection yet." %}', products=[])
    assert '<p class="bw-product-grid__empty">Nothing in this collection yet.</p>' in out
    assert _render("{% bw_product_grid products %}", products=[]).count("No products to show yet.") == 1


@pytest.mark.parametrize(
    ("products", "kwargs", "message"),
    [
        ("not a list", "", "must be a list or tuple"),
        ([{"title": "A"}], "", 'require "title" and "href"'),
        ([{"title": "A", "href": "/a/", "image": "/x.jpg"}], "", "unknown keys"),
        ([{"title": "A", "href": "/a/", "price": 4}], "", "pre-formatted display string"),
        (_PRODUCTS, 'columns="5"', "columns must be one of"),
    ],
)
def test_product_grid_validation(products: object, kwargs: str, message: str) -> None:
    with pytest.raises(TemplateSyntaxError, match=message):
        _render("{% bw_product_grid products " + kwargs + " %}", products=products)


# --- bw_cart_summary -----------------------------------------------------------

_LINES = [
    {"name": "Shirt", "price": "£45.00", "quantity": 1, "href": "/p/1/", "image_url": "/m/1.jpg"},
    {"name": "Socks", "price": "£16.00", "quantity": 2},
]


def test_cart_summary_section_heading_count_lines_totals_actions() -> None:
    out = _render(
        '{% bw_cart_summary lines count=3 subtotal="£61.00" adjustments=adj total="£65.00" '
        'checkout_href="/checkout/" cart_href="/cart/" %}',
        lines=_LINES,
        adj=[{"label": "Shipping", "value": "£4.00"}],
    )
    assert '<section class="bw-cart-summary" id="bw-cart-summary" aria-labelledby="bw-cart-summary-heading">' in out
    assert '<span class="bw-cart-summary__count">3 items</span>' in out
    assert out.count('<li class="bw-cart-summary__line">') == 2
    assert '<a class="bw-cart-summary__name" href="/p/1/">Shirt</a>' in out
    assert '<span class="bw-cart-summary__name">Socks</span>' in out
    assert "Qty 2" in out
    assert 'alt=""' in out
    assert "<dt>Subtotal</dt><dd>£61.00</dd>" in out
    assert "<dt>Shipping</dt><dd>£4.00</dd>" in out
    assert '<div class="bw-cart-summary__row bw-cart-summary__row--total"><dt>Total</dt><dd>£65.00</dd></div>' in out
    assert 'href="/checkout/"' in out and "Checkout" in out
    assert 'href="/cart/"' in out and "View cart" in out


def test_cart_summary_count_defaults_to_the_number_of_lines() -> None:
    out = _render("{% bw_cart_summary lines %}", lines=_LINES[:1])
    assert "1 item<" in out


def test_cart_summary_empty() -> None:
    out = _render("{% bw_cart_summary %}")
    assert '<p class="bw-cart-summary__empty">Your cart is empty.</p>' in out
    assert "bw-cart-summary__lines" not in out
    assert "bw-cart-summary__count" not in out


@pytest.mark.parametrize(
    ("lines", "kwargs", "message"),
    [
        ([{"price": "£1"}], "", 'non-empty "name"'),
        ([{"name": "A"}], "", 'require a "price"'),
        ([{"name": "A", "price": "£1", "quantity": "two"}], "", "whole number"),
        ([], "count=-1", "whole number"),
        ([], "subtotal=9", "pre-formatted display string"),
        ([], "adjustments=bad", "adjustments rows need a label and a value"),
        ([], "heading_level=1", "heading_level must be one of"),
    ],
)
def test_cart_summary_validation(lines: object, kwargs: str, message: str) -> None:
    with pytest.raises(TemplateSyntaxError, match=message):
        _render("{% bw_cart_summary lines " + kwargs + " %}", lines=lines, bad=[{"label": "Tax"}])

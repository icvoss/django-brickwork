"""The copy-paste example pages (2.0.0, ADR-056).

Two things are under test, and they pull in opposite directions on purpose:

1. **The loader CANNOT resolve an example.** This is the structural mechanism
   that makes "you cannot extend a brickwork page" true rather than merely
   requested. If a refactor ever moved the examples under an app ``templates/``
   directory, ADR-056's core decision would silently revert, and these tests
   are what catches that.

2. **Every example still renders.** The examples compose real components, so a
   component change can break one. Rendering each on every CI run turns that
   from "a consumer discovers it after copying" into a failing build. Because
   of (1) this needs a standalone Engine pointed at the examples directory,
   which is also exactly how the gallery renders them.
"""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import quote

import pytest
from django import forms
from django.template import Context, Engine, Template, TemplateDoesNotExist
from django.template.backends.django import get_installed_libraries as get_default_libraries
from django.template.loader import get_template, render_to_string
from django.utils import dates as django_dates
from django.utils.formats import get_format
from django.utils.html import escape as django_escape
from django.utils.safestring import mark_safe

from brickwork import examples
from brickwork.models import NavItem
from tests._class_contract import unstyled_classes

# The COMPILED stylesheet, not the frontend source: the source is the build's
# input, and it is the built artefact that reaches a consumer's page. A rule
# present in frontend/src but absent here (a build not re-run before commit) is
# exactly the drift these tests exist to catch.
_COMPILED_CSS = (
    Path(__file__).resolve().parent.parent / "src" / "brickwork" / "static" / "brickwork" / "dist" / "brickwork.css"
).read_text(encoding="utf-8")

# Every example, with the context its own header comment says the view must
# supply. The examples deliberately carry their copy inline (that is the whole
# point of ADR-056), so this is only the list-shaped data a Django template
# cannot build for itself.
#
# App/ops nav is populated (icvoss/django-brickwork#509): an empty sidebar is
# structurally present and visually absent, which blocks VISUAL-BAR scoring of
# navigation chrome and makes archetype stills look unfinished. href= rather
# than url_name= deliberately: the CMS/flat-path seam (NAV-019), so this tree
# needs no URLconf entry and stays valid however the test project's routes
# change.
_APP_NAV_ITEMS = (
    NavItem(key="app-invoices", label="Invoices", href="/invoices/", icon="file"),
    NavItem(key="app-accounts", label="Accounts", href="/accounts/", icon="users"),
    NavItem(key="app-overview", label="Overview", href="/", icon="home"),
    NavItem(key="app-settings", label="Settings", href="/settings/", icon="settings"),
)
_NAV_CONTEXT: dict[str, object] = {
    "nav_items": _APP_NAV_ITEMS,
    "nav_active": _APP_NAV_ITEMS[0],
}

_MARKETING_FOOTER_GROUPS = [
    {
        "heading": "Product",
        "links": [
            {"label": "Features", "href": "/features/"},
            {"label": "Pricing", "href": "/pricing/"},
            {"label": "Changelog", "href": "/changelog/"},
        ],
    },
    {
        "heading": "Company",
        "links": [
            {"label": "About", "href": "/about/"},
            {"label": "Careers", "href": "/careers/"},
            {"label": "Contact", "href": "/contact/"},
        ],
    },
]

_MARKETING_FOOTER_GROUPS_COMPARE = [
    {
        "heading": "Product",
        "links": [
            {"label": "Features", "href": "/features/"},
            {"label": "Pricing", "href": "/pricing/"},
            {"label": "Compare", "href": "/compare/"},
            {"label": "Changelog", "href": "/changelog/"},
        ],
    },
    {
        "heading": "Company",
        "links": [
            {"label": "About", "href": "/about/"},
            {"label": "Careers", "href": "/careers/"},
            {"label": "Contact", "href": "/contact/"},
        ],
    },
]

# The docs archetypes' rail, populated rather than empty for the same reason
# as _APP_NAV_ITEMS above: the rail IS the docs shell's defining feature.
_DOCS_NAV_ITEMS = (
    NavItem(key="docs-start", label="Getting started", href="/docs/getting-started/"),
    NavItem(key="docs-guides", label="Guides", href="/docs/guides/"),
    NavItem(key="docs-reference", label="API reference", href="/docs/api-reference/"),
)
_DOCS_NAV_CONTEXT: dict[str, object] = {
    "nav_items": _DOCS_NAV_ITEMS,
    "nav_active": _DOCS_NAV_ITEMS[0],
}


class _ExampleForm(forms.Form):
    """Stands in for the consumer's own form on auth/settings-shaped pages.

    Brickwork ships no auth or model form, so a hard-coded domain field name
    would break whichever backend does not use it. Any form renders through
    {% bw_form %}, so a plain two-field form is a faithful stand-in there.
    The invoice create example uses _InvoiceForm instead (scorecard S3).
    """

    name = forms.CharField(label="Name")
    email = forms.EmailField(label="Email address")


class _InvoiceFilterForm(forms.Form):
    """List-page filter fields for the invoice scorecard example (S1)."""

    q = forms.CharField(required=False, label="Search")
    status = forms.ChoiceField(
        required=False,
        label="Status",
        choices=[
            ("", "All statuses"),
            ("draft", "Draft"),
            ("sent", "Sent"),
            ("paid", "Paid"),
            ("overdue", "Overdue"),
        ],
    )


class _InvoiceForm(forms.Form):
    """Invoice create/edit stand-in for examples/app/form.html (scorecard S3)."""

    account = forms.CharField(label="Account", help_text="The account this invoice is raised against.")
    amount = forms.DecimalField(label="Amount", max_digits=10, decimal_places=2)
    due_date = forms.DateField(label="Due date", required=False)
    memo = forms.CharField(
        label="Memo",
        required=False,
        help_text="Shown on the invoice PDF under the line items.",
        widget=forms.Textarea(attrs={"rows": 3}),
    )


def _bound_invoice_form() -> _InvoiceForm:
    """Bound invalid form so S3 exercises help text and an inline error (#521)."""
    form = _InvoiceForm(
        data={
            "account": "",
            "amount": "not-a-number",
            "due_date": "",
            "memo": "Rush order for the Glasgow depot.",
        }
    )
    form.is_valid()
    return form


_TABLE_COLUMNS = [
    {"label": "Number", "sortable": True, "sort_key": "number"},
    {"label": "Account", "sortable": False},
    {"label": "Amount", "sortable": True, "sort_key": "amount", "align": "end"},
]
_TABLE_ROWS = [
    {"id": 1, "cells": ["INV-2417", "Acme Corp", "£1,240.00"]},
    {"id": 2, "cells": ["INV-2418", "Halden Group", "£880.00"]},
    {"id": 3, "cells": ["INV-2419", "Dunmore Retail", "£3,150.00"]},
    {"id": 4, "cells": ["INV-2420", "Prestwick Logistics", "£640.00"]},
    {"id": 5, "cells": ["INV-2421", "Carrick & Sons", "£2,090.00"]},
    {"id": 6, "cells": ["INV-2422", "North Quay Ltd", "£1,475.00"]},
]

# Invoice line items for app/detail.html (Beat F.2 S2): not the list columns.
_LINE_COLUMNS = [
    {"label": "Description", "sortable": False},
    {"label": "Qty", "sortable": False, "align": "end"},
    {"label": "Unit", "sortable": False, "align": "end"},
    {"label": "Amount", "sortable": False, "align": "end"},
]
_LINE_ROWS = [
    {"id": 1, "cells": ["Platform subscription (annual)", "1", "£960.00", "£960.00"]},
    {"id": 2, "cells": ["Seat add-on (4 seats)", "4", "£45.00", "£180.00"]},
    {"id": 3, "cells": ["Priority support", "1", "£100.00", "£100.00"]},
]


def _dashboard_trend_mount() -> object:
    """Clean-room SVG area chart for the Overview chart card (no JS engine).

    Look and idea only relative to Plus dashboards: a filled trend with a
    visible caption. Not kit markup.
    """
    # Path in a 640x200 viewBox; y grows downward.
    points = [42, 55, 48, 62, 58, 71, 66, 78, 74, 88, 82, 95]
    n = len(points) - 1
    coords = [(i * (640 / n), 200 - (p / 100) * 180 - 10) for i, p in enumerate(points)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in coords)
    area = f"M {coords[0][0]:.1f},200 L " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in coords) + " L 640,200 Z"
    svg = (
        '<svg class="bw-dashboard-trend" viewBox="0 0 640 200" width="100%" '
        'height="200" role="img" aria-label="Revenue by week for the last 12 weeks, '
        'rising from about forty-two to ninety-five thousand pounds.">'
        '<defs><linearGradient id="bw-dash-trend-fill" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0%" stop-color="var(--bw-color-chart-1)" stop-opacity="0.35"/>'
        '<stop offset="100%" stop-color="var(--bw-color-chart-1)" stop-opacity="0"/>'
        "</linearGradient></defs>"
        f'<path d="{area}" fill="url(#bw-dash-trend-fill)"/>'
        f'<polyline fill="none" stroke="var(--bw-color-chart-1)" stroke-width="2.5" '
        f'points="{line}"/>'
        "</svg>"
    )
    return mark_safe(svg)  # noqa: S308 (example-authored trusted markup)


def _invoice_stage_svg(*, view_box: str = "0 0 480 300") -> str:
    """Decorative invoice-list stage for product chrome (tokens only)."""
    return (
        f'<svg viewBox="{view_box}" aria-hidden="true" focusable="false">'
        # Sidebar rail
        '<rect x="0" y="0" width="112" height="300" fill="var(--bw-color-surface-sunken)"/>'
        '<rect x="16" y="20" width="80" height="10" rx="3" fill="var(--bw-color-accent)" opacity="0.9"/>'
        '<rect x="16" y="48" width="64" height="8" rx="2" fill="currentColor" opacity="0.18"/>'
        '<rect x="16" y="68" width="72" height="8" rx="2" fill="currentColor" opacity="0.12"/>'
        '<rect x="16" y="88" width="56" height="8" rx="2" fill="currentColor" opacity="0.12"/>'
        '<rect x="16" y="108" width="68" height="8" rx="2" fill="currentColor" opacity="0.12"/>'
        # Main panel header + rows
        '<rect x="128" y="20" width="160" height="14" rx="3" fill="currentColor" opacity="0.22"/>'
        '<rect x="128" y="48" width="336" height="56" rx="8" fill="var(--bw-color-surface)" '
        'stroke="var(--bw-color-border)" stroke-width="1"/>'
        '<rect x="140" y="60" width="120" height="8" rx="2" fill="currentColor" opacity="0.2"/>'
        '<rect x="140" y="76" width="200" height="8" rx="2" fill="currentColor" opacity="0.1"/>'
        '<rect x="400" y="64" width="48" height="20" rx="4" fill="var(--bw-color-accent)" opacity="0.25"/>'
        '<rect x="128" y="116" width="336" height="56" rx="8" fill="var(--bw-color-surface)" '
        'stroke="var(--bw-color-border)" stroke-width="1"/>'
        '<rect x="140" y="128" width="100" height="8" rx="2" fill="currentColor" opacity="0.2"/>'
        '<rect x="140" y="144" width="180" height="8" rx="2" fill="currentColor" opacity="0.1"/>'
        '<rect x="400" y="132" width="48" height="20" rx="4" fill="currentColor" opacity="0.08"/>'
        '<rect x="128" y="184" width="336" height="56" rx="8" fill="var(--bw-color-surface)" '
        'stroke="var(--bw-color-border)" stroke-width="1"/>'
        '<rect x="140" y="196" width="140" height="8" rx="2" fill="currentColor" opacity="0.2"/>'
        '<rect x="140" y="212" width="160" height="8" rx="2" fill="currentColor" opacity="0.1"/>'
        '<rect x="400" y="200" width="48" height="20" rx="4" fill="currentColor" opacity="0.08"/>'
        '<rect x="128" y="252" width="96" height="28" rx="6" fill="var(--bw-color-accent)" opacity="0.85"/>'
        "</svg>"
    )


def _reminder_stage_svg() -> str:
    """Decorative reminder schedule stage for a feature-row media slot."""
    return (
        '<svg viewBox="0 0 400 240" aria-hidden="true" focusable="false">'
        '<rect x="0" y="0" width="400" height="240" fill="var(--bw-color-surface)"/>'
        '<rect x="24" y="24" width="140" height="12" rx="3" fill="currentColor" opacity="0.2"/>'
        '<rect x="24" y="56" width="352" height="48" rx="8" fill="var(--bw-color-surface-sunken)"/>'
        '<rect x="40" y="70" width="24" height="24" rx="12" fill="var(--bw-color-accent)" opacity="0.85"/>'
        '<rect x="76" y="72" width="160" height="8" rx="2" fill="currentColor" opacity="0.22"/>'
        '<rect x="76" y="88" width="220" height="8" rx="2" fill="currentColor" opacity="0.1"/>'
        '<rect x="24" y="120" width="352" height="48" rx="8" fill="var(--bw-color-surface-sunken)"/>'
        '<rect x="40" y="134" width="24" height="24" rx="12" fill="currentColor" opacity="0.16"/>'
        '<rect x="76" y="136" width="140" height="8" rx="2" fill="currentColor" opacity="0.22"/>'
        '<rect x="76" y="152" width="200" height="8" rx="2" fill="currentColor" opacity="0.1"/>'
        '<rect x="24" y="184" width="352" height="36" rx="8" fill="var(--bw-color-accent)" opacity="0.12"/>'
        '<rect x="40" y="196" width="180" height="10" rx="2" fill="var(--bw-color-accent)" opacity="0.7"/>'
        "</svg>"
    )


def _prediction_stage_svg() -> str:
    """Decorative late-payment prediction stage for a feature-row media slot."""
    return (
        '<svg viewBox="0 0 400 240" aria-hidden="true" focusable="false">'
        '<rect x="0" y="0" width="400" height="240" fill="var(--bw-color-surface)"/>'
        '<rect x="24" y="20" width="180" height="12" rx="3" fill="currentColor" opacity="0.2"/>'
        # Three account cards with risk bars
        '<rect x="24" y="52" width="170" height="160" rx="10" fill="var(--bw-color-surface-sunken)" '
        'stroke="var(--bw-color-border)" stroke-width="1"/>'
        '<rect x="40" y="68" width="100" height="8" rx="2" fill="currentColor" opacity="0.22"/>'
        '<rect x="40" y="88" width="138" height="8" rx="2" fill="currentColor" opacity="0.1"/>'
        '<rect x="40" y="120" width="138" height="10" rx="5" fill="currentColor" opacity="0.08"/>'
        '<rect x="40" y="120" width="96" height="10" rx="5" fill="var(--bw-color-accent)" opacity="0.75"/>'
        '<rect x="206" y="52" width="170" height="160" rx="10" fill="var(--bw-color-surface-sunken)" '
        'stroke="var(--bw-color-border)" stroke-width="1"/>'
        '<rect x="222" y="68" width="88" height="8" rx="2" fill="currentColor" opacity="0.22"/>'
        '<rect x="222" y="88" width="130" height="8" rx="2" fill="currentColor" opacity="0.1"/>'
        '<rect x="222" y="120" width="138" height="10" rx="5" fill="currentColor" opacity="0.08"/>'
        '<rect x="222" y="120" width="52" height="10" rx="5" fill="currentColor" opacity="0.28"/>'
        '<rect x="40" y="152" width="60" height="28" rx="6" fill="var(--bw-color-accent)" opacity="0.2"/>'
        '<rect x="222" y="152" width="60" height="28" rx="6" fill="currentColor" opacity="0.1"/>'
        "</svg>"
    )


def _product_chrome(*, title: str, stage_svg: str, stacked: bool = False) -> object:
    """Package product-chrome frame for marketing media (Beat S5).

    Clean-room look/idea only relative to Plus stills: a framed product surface
    with optional rear layer for depth. Not kit markup or class names.
    """
    chrome = (
        f'<div class="bw-product-chrome">'
        f'<div class="bw-product-chrome__bar">'
        f'<p class="bw-product-chrome__title">{title}</p>'
        f"</div>"
        f'<div class="bw-product-chrome__stage">{stage_svg}</div>'
        f"</div>"
    )
    if stacked:
        html = (
            '<div class="bw-product-chrome-stack" aria-hidden="true">'
            '<div class="bw-product-chrome bw-product-chrome--rear"></div>'
            f"{chrome}"
            "</div>"
        )
    else:
        html = chrome.replace(
            '<div class="bw-product-chrome">',
            '<div class="bw-product-chrome" aria-hidden="true">',
            1,
        )
    return mark_safe(html)  # noqa: S308 (example-authored trusted markup)


def _logo_data_uri(label: str, fill: str) -> str:
    """Inline SVG data URI so the logo cloud never depends on a missing static file."""
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="120" height="32" viewBox="0 0 120 32">'
        f'<rect width="120" height="32" rx="4" fill="{fill}"/>'
        f'<text x="60" y="21" text-anchor="middle" fill="#ffffff" '
        f'font-family="system-ui,sans-serif" font-size="12">{label}</text>'
        f"</svg>"
    )
    return "data:image/svg+xml," + quote(svg)


_MARKETING_LOGOS = [
    {"src": _logo_data_uri("Acme", "#4b5563"), "alt": "Acme Corp"},
    {"src": _logo_data_uri("Globex", "#374151"), "alt": "Globex"},
    {"src": _logo_data_uri("Initech", "#1f2937"), "alt": "Initech"},
    {"src": _logo_data_uri("Umbrella", "#111827"), "alt": "Umbrella"},
]

# app/date-range-picker.html's own header comment documents this exact
# computation as what a consumer's view supplies: django.utils.dates'
# lazily-translated calendar names, resolved against the active language,
# never a hand-written English list.
_DRP_CONTEXT: dict[str, object] = {
    "bw_drp_weekday_labels": [str(django_dates.WEEKDAYS_ABBR[i]) for i in range(7)],
    "bw_drp_month_labels": [str(django_dates.MONTHS[i]) for i in range(1, 13)],
    "bw_drp_first_day": get_format("FIRST_DAY_OF_WEEK"),
}


class _ContactForm(forms.Form):
    """Enquiry stand-in for examples/marketing/contact.html (#402)."""

    name = forms.CharField(label="Name")
    email = forms.EmailField(label="Email address")
    company = forms.CharField(label="Company", required=False)
    message = forms.CharField(
        label="How can we help?",
        widget=forms.Textarea(attrs={"rows": 4}),
    )


class _LeadForm(forms.Form):
    """Lead-capture stand-in for examples/marketing/conversion.html (#403)."""

    company = forms.CharField(label="Company name")
    team_size = forms.ChoiceField(
        label="Finance team size",
        choices=[
            ("1", "Just me"),
            ("2-10", "Two to ten"),
            ("11+", "Eleven or more"),
        ],
    )
    invoices_a_month = forms.ChoiceField(
        label="Invoices a month",
        choices=[
            ("under-50", "Under 50"),
            ("50-500", "50 to 500"),
            ("500-plus", "More than 500"),
        ],
    )


def _bound_contact_form() -> _ContactForm:
    """Bound invalid contact form so #402 exercises field errors."""
    form = _ContactForm(
        data={
            "name": "",
            "email": "not-an-email",
            "company": "Halden Group",
            "message": "",
        }
    )
    form.is_valid()
    return form


def _bound_lead_form() -> _LeadForm:
    """Bound invalid lead form so #403 exercises field errors."""
    form = _LeadForm(
        data={
            "company": "",
            "team_size": "1",
            "invoices_a_month": "under-50",
        }
    )
    form.is_valid()
    return form


_CONVERSION_STEPS = [
    {"label": "Your details", "status": "complete"},
    {"label": "Company", "status": "current"},
    {"label": "Confirm", "status": "upcoming"},
]

_CONVERSION_STEPS_DONE = [
    {"label": "Your details", "status": "complete"},
    {"label": "Company", "status": "complete"},
    {"label": "Confirm", "status": "complete"},
]

_CONTACT_FAQ = [
    {
        "question": "How fast do you reply?",
        "answer": "Within one working day, usually the same morning.",
    },
    {
        "question": "Can I book a demo from here?",
        "answer": "Yes. Say you want a demo in the message, or use the demo request flow.",
    },
]

_EXAMPLE_CONTEXTS: dict[str, dict[str, object]] = {
    "base.html": {},
    "app/list.html": {
        **_NAV_CONTEXT,
        "filter_form": _InvoiceFilterForm(),
        "invoice_columns": _TABLE_COLUMNS,
        "invoice_rows": _TABLE_ROWS,
        "current_sort": "number",
        "invoices": None,
    },
    "app/detail.html": {
        **_NAV_CONTEXT,
        "breadcrumb_items": [
            {"label": "Invoices", "url": "/invoices/"},
            {"label": "INV-2417"},
        ],
        "invoice_facts": [
            {"label": "Account", "value": "Acme Corp"},
            {"label": "Raised", "value": "14 July 2026"},
            {"label": "Due", "value": "28 July 2026"},
            {"label": "Status", "value": "Open"},
            {"label": "Currency", "value": "GBP"},
            {"label": "Purchase order", "value": "PO-8841"},
        ],
        "line_columns": _LINE_COLUMNS,
        "line_rows": _LINE_ROWS,
    },
    "app/dashboard.html": {
        **_NAV_CONTEXT,
        "nav_active": _APP_NAV_ITEMS[2],
        "activity_columns": [
            {"label": "When", "sortable": False},
            {"label": "Event", "sortable": False},
            {"label": "Amount", "sortable": False, "align": "end"},
        ],
        "activity_rows": [
            {"id": 1, "cells": ["Today, 09:14", "Invoice INV-2422 paid", "£1,475.00"]},
            {"id": 2, "cells": ["Yesterday", "Invoice INV-2419 sent", "£3,150.00"]},
            {"id": 3, "cells": ["2 days ago", "Credit note CN-118", "−£220.00"]},
            {"id": 4, "cells": ["4 days ago", "Invoice INV-2417 viewed", "£1,240.00"]},
            {"id": 5, "cells": ["Last week", "Invoice INV-2418 overdue", "£880.00"]},
        ],
        "top_accounts_rows": [
            {"label": "Dunmore Retail", "amount": 3150, "value": "£3,150"},
            {"label": "Carrick & Sons", "amount": 2090, "value": "£2,090"},
            {"label": "North Quay Ltd", "amount": 1475, "value": "£1,475"},
            {"label": "Acme Corp", "amount": 1240, "value": "£1,240"},
            {"label": "Halden Group", "amount": 880, "value": "£880"},
        ],
        "trend_mount": _dashboard_trend_mount(),
        "trend_data_table": Template(
            "{% load brickwork_components %}"
            "{% bw_chart_data_table caption=caption columns=columns rows=rows "
            'data_table_mode="toggle" toggle_label="Show revenue by week" %}'
        ).render(
            Context(
                {
                    "caption": "Revenue by week (last 12 weeks)",
                    "columns": ("Week", "Revenue"),
                    "rows": [
                        (f"W{i + 1}", f"£{v},000")
                        for i, v in enumerate([42, 55, 48, 62, 58, 71, 66, 78, 74, 88, 82, 95])
                    ],
                }
            )
        ),
        # Weighted scorecard (icvoss/django-brickwork#512): revenue is the
        # argument; supporting tiles take one column each. The trend chart
        # below carries the shape-over-time reading (no tile sparklines).
        "headline_tiles": [
            {
                "content": mark_safe(  # noqa: S308 (example-authored trusted markup)
                    render_to_string(
                        "brickwork/components/_stat_comparison.html",
                        {
                            "label": "Revenue",
                            "current": "£48,290",
                            "previous": "£43,120",
                            "period_label": "prior 30 days",
                            "trend": "up",
                            "trend_label": "12% up on last month",
                            "size": "lg",
                        },
                    )
                ),
                "span": 2,
            },
            {
                "content": mark_safe(  # noqa: S308 (example-authored trusted markup)
                    render_to_string(
                        "brickwork/components/_stat.html",
                        {
                            "label": "Invoices raised",
                            "value": "317",
                            "trend": "up",
                            "trend_label": "24 more than last month",
                        },
                    )
                )
            },
            {
                "content": mark_safe(  # noqa: S308 (example-authored trusted markup)
                    render_to_string(
                        "brickwork/components/_stat.html",
                        {
                            "label": "Overdue",
                            "value": "£3,140",
                            "trend": "down",
                            "trend_label": "8% down on last month",
                        },
                    )
                )
            },
        ],
    },
    "app/date-range-picker.html": {**_NAV_CONTEXT, **_DRP_CONTEXT},
    "app/form.html": {**_NAV_CONTEXT, "form": _bound_invoice_form()},
    "app/toast.html": {**_NAV_CONTEXT, "messages": ()},
    # The five examples added alongside the 3.18.0 line (#503 follow-up).
    # Each composes shipped components with literal `with` arguments, so the
    # context is only what the page itself reads (plus shared _NAV_CONTEXT).
    # request.path and request.user are deliberately absent, matching every
    # other example here, because Django resolves a missing variable to the
    # empty string and the examples are copy-paste source a consumer wires to
    # its own request.
    "app/error-maintenance.html": {**_NAV_CONTEXT},
    # onboarding renders {% bw_form form %}, the same as app/wizard.html.
    "app/onboarding.html": {**_NAV_CONTEXT, "form": _ExampleForm()},
    # The view-supplied data the page documents: without it the archetype
    # fixture scanned an empty table (and its empty <h2>), not the page.
    "app/status-tracker.html": {
        **_NAV_CONTEXT,
        "steps": [
            {"label": "Scheduled", "status": "complete"},
            {"label": "Travelling", "status": "complete"},
            {"label": "On site", "status": "current"},
            {"label": "Report filed", "status": "upcoming"},
        ],
        "visit_facts": [
            {"label": "Visitor", "value": "Priya Raman"},
            {"label": "Host", "value": "Jamie Cole"},
            {"label": "Checked in", "value": "09:42"},
        ],
    },
    # Product search (#404): app-shell equivalent of docs/search-results.html.
    # results_state distinguishes empty_query from empty_results from error
    # from loading; conflating the empties is the defect #261 closed for docs.
    "app/search.html": {
        **_NAV_CONTEXT,
        "search_action": "/search/",
        "query": "acme",
        "results": [
            {
                "title": "Invoice INV-2417",
                "href": "/invoices/INV-2417/",
                "snippet": "Acme Corp · £1,240.00 · Open · raised 14 July 2026.",
                "kind": "Invoice",
            },
            {
                "title": "Acme Corp",
                "href": "/accounts/acme-corp/",
                "snippet": "Billing contact Priya Raman · 4 open invoices.",
                "kind": "Account",
            },
            {
                "title": "Priya Raman",
                "href": "/contacts/priya-raman/",
                "snippet": "Finance at Acme Corp · priya@acme.example.",
                "kind": "Contact",
            },
        ],
        "results_state": "ready",
    },
    # Product activity (#405): feed of product events, not ops audit-trail.
    "app/activity.html": {
        **_NAV_CONTEXT,
        "events": [
            {
                "title": "Invoice INV-2422 paid",
                "href": "/invoices/INV-2422/",
                "summary": "Dunmore Retail paid £1,475.00 by bank transfer.",
                "when": "Today, 09:14",
                "kind": "Paid",
                "kind_variant": "success",
            },
            {
                "title": "Invoice INV-2419 sent",
                "href": "/invoices/INV-2419/",
                "summary": "Sent to finance@carrick.example with a 14-day due date.",
                "when": "Yesterday, 16:02",
                "kind": "Sent",
                "kind_variant": "info",
            },
            {
                "title": "Reminder for INV-2418",
                "href": "/invoices/INV-2418/",
                "summary": "First reminder emailed to Halden Group.",
                "when": "2 days ago",
                "kind": "Reminder",
                "kind_variant": "warning",
            },
            {
                "title": "Contact added on Acme Corp",
                "href": "/accounts/acme-corp/",
                "summary": "Jamie Cole added as warehouse manager.",
                "when": "4 days ago",
                "kind": "Account",
                "kind_variant": "neutral",
            },
        ],
        "activity_state": "ready",
    },
    "ops/data-empty-error.html": {
        **_NAV_CONTEXT,
        "data_state": "ready",
        "filter_form": _InvoiceFilterForm(),
        "export_columns": [
            {"label": "Job", "sortable": True, "sort_key": "name"},
            {"label": "Warehouse", "sortable": False},
            {"label": "Scheduled", "sortable": True, "sort_key": "scheduled_at"},
            {"label": "Status", "sortable": False},
        ],
        "export_rows": [
            {
                "id": 1,
                "cells": ["Nightly stock", "Leeds DC", "16 Sep 2026, 02:00", "Completed"],
            },
            {
                "id": 2,
                "cells": ["Price book", "Bristol DC", "16 Sep 2026, 02:15", "Running"],
            },
            {
                "id": 3,
                "cells": ["Returns ledger", "Leeds DC", "16 Sep 2026, 03:00", "Waiting"],
            },
            {
                "id": 4,
                "cells": ["Supplier ASN", "Felixstowe", "15 Sep 2026, 23:30", "Failed"],
            },
        ],
    },
    "ops/dense-list.html": {
        **_NAV_CONTEXT,
        "filter_form": _InvoiceFilterForm(),
        "po_columns": [
            {"label": "PO", "sortable": True, "sort_key": "number"},
            {"label": "Supplier", "sortable": False},
            {"label": "Promised", "sortable": True, "sort_key": "promised_date"},
            {"label": "Value", "sortable": True, "sort_key": "amount", "align": "end"},
            {"label": "Status", "sortable": False},
        ],
        "po_rows": [
            {
                "id": 1,
                "cells": ["PO-1842", "Acme Corp", "18 Sep 2026", "£4,200.00", "Awaiting stock"],
            },
            {
                "id": 2,
                "cells": ["PO-1843", "Halden Group", "19 Sep 2026", "£1,180.00", "In transit"],
            },
            {
                "id": 3,
                "cells": ["PO-1844", "Dunmore Retail", "20 Sep 2026", "£8,650.00", "Awaiting stock"],
            },
            {
                "id": 4,
                "cells": ["PO-1845", "Prestwick Logistics", "21 Sep 2026", "£920.00", "Cleared"],
            },
            {
                "id": 5,
                "cells": ["PO-1846", "Carrick & Sons", "22 Sep 2026", "£3,410.00", "On hold"],
            },
            {
                "id": 6,
                "cells": ["PO-1847", "North Quay Ltd", "23 Sep 2026", "£2,075.00", "In transit"],
            },
            {
                "id": 7,
                "cells": ["PO-1848", "Umbrella Foods", "24 Sep 2026", "£6,880.00", "Awaiting stock"],
            },
            {
                "id": 8,
                "cells": ["PO-1849", "Globex Parts", "25 Sep 2026", "£1,540.00", "In transit"],
            },
        ],
        "po_page": None,
    },
    "marketing/comparison.html": {"footer_groups": _MARKETING_FOOTER_GROUPS_COMPARE},
    "app/wizard.html": {
        **_NAV_CONTEXT,
        "form": _ExampleForm(),
        "steps": [
            {"label": "Company", "status": "complete"},
            {"label": "Team", "status": "current"},
            {"label": "Billing", "status": "upcoming"},
        ],
    },
    "app/settings.html": {
        **_NAV_CONTEXT,
        "form": _ExampleForm(),
        "settings_tabs": [
            {"key": "organisation", "label": "Organisation"},
            {"key": "billing", "label": "Billing"},
        ],
        "active_tab": "organisation",
    },
    "app/console.html": _NAV_CONTEXT,
    "app/confirm.html": {},
    "ops/queue.html": {
        **_NAV_CONTEXT,
        "filter_form": (),
        "queue_tabs": [
            {"key": "mine", "label": "Waiting on you", "badge": 18},
            {"key": "blocked", "label": "Blocked", "badge": 4},
        ],
        "queue_active": "mine",
        "queue_columns": _TABLE_COLUMNS,
        "queue_rows": _TABLE_ROWS,
        "queue_page": None,
    },
    "ops/audit-trail.html": {
        **_NAV_CONTEXT,
        "filter_form": (),
        "audit_columns": _TABLE_COLUMNS,
        "audit_rows": _TABLE_ROWS,
        "audit_page": None,
        # Pre-rendered markup, exactly as _disclosure.html's content
        # parameter documents: the caller marks it safe at the call site.
        "entry_detail": mark_safe("<p>Plan changed from Team to Scale by Priya Raman.</p>"),
        "top_actors": [
            {"label": "Priya Raman", "amount": 412, "value": "412 actions"},
            {"label": "Tom Ashworth", "amount": 198, "value": "198 actions"},
        ],
    },
    "ops/report.html": {
        **_NAV_CONTEXT,
        "top_accounts_rows": [
            {"label": "Dunmore Retail Ltd", "amount": 18400, "value": "£18,400"},
            {"label": "Prestwick Logistics", "amount": 11200, "value": "£11,200"},
            {"label": "Carrick & Sons", "amount": 4300, "value": "£4,300"},
        ],
    },
    "ops/comparison.html": _NAV_CONTEXT,
    "ops/analysis-dashboard.html": {
        **_NAV_CONTEXT,
        # _scorecard.html takes {content, span} dicts whose content is
        # already-rendered safe markup: a Django template can build neither the
        # list nor the rendered content, so this one grid comes from the view.
        # Mirrors a11y/generate_fixtures.py's own render_scorecard() shape.
        #
        # Chart: the example defaults to the designed empty state
        # (icvoss/django-brickwork#509). A blank data-bw-chart mount is not a
        # visual proof; consumers swap empty= for mount= when an engine is
        # wired (see the example's own header).
        "headline_tiles": [
            {
                "content": mark_safe(  # noqa: S308 (example-authored trusted markup)
                    render_to_string(
                        "brickwork/components/_stat_comparison.html",
                        {
                            "label": "Net revenue",
                            "current": "GBP 1.24m",
                            "previous": "GBP 1.08m",
                            "period_label": "same quarter last year",
                            "trend": "up",
                            "trend_label": "15% higher",
                            "size": "lg",
                        },
                    )
                ),
                "span": 2,
            },
            {
                "content": mark_safe(  # noqa: S308 (example-authored trusted markup)
                    render_to_string(
                        "brickwork/components/_stat.html",
                        {"label": "New accounts", "value": "412", "trend": "up", "trend_label": "38 more than Q2"},
                    )
                )
            },
            {
                "content": mark_safe(  # noqa: S308 (example-authored trusted markup)
                    render_to_string(
                        "brickwork/components/_stat.html",
                        # A falling cost moved DOWN, so trend="down"; the
                        # judgement that this is good news lives in the label.
                        {
                            "label": "Cost per account",
                            "value": "GBP 38.10",
                            "trend": "down",
                            "trend_label": "18% lower, which is the target",
                        },
                    )
                )
            },
        ],
        "channel_rows": [
            {"label": "Direct sales", "amount": 612000, "value": "GBP 612k"},
            {"label": "Partner referrals", "amount": 398000, "value": "GBP 398k"},
            {"label": "Self-serve", "amount": 230000, "value": "GBP 230k"},
        ],
        "region_rows": [
            {"label": "United Kingdom", "amount": 704000, "value": "GBP 704k"},
            {"label": "Ireland", "amount": 341000, "value": "GBP 341k"},
            {"label": "Netherlands", "amount": 195000, "value": "GBP 195k"},
        ],
        "target_bands": [
            {"max": 50, "token": "danger"},
            {"max": 75, "token": "warning"},
            {"max": 100, "token": "success"},
        ],
    },
    "auth/signin.html": {"form": _ExampleForm()},
    "auth/signup.html": {"form": _ExampleForm()},
    "auth/reset.html": {"form": _ExampleForm()},
    "auth/checkout.html": {
        "form": _ExampleForm(),
        "steps": [
            {"label": "Basket", "status": "complete"},
            {"label": "Delivery", "status": "current"},
            {"label": "Pay", "status": "upcoming"},
        ],
        "order_summary": [
            {"label": "Plan", "value": "Professional, annual"},
            {"label": "Seats", "value": "5"},
            {"label": "Subtotal", "value": "£290.00"},
            {"label": "VAT (20%)", "value": "£58.00"},
            {"label": "Total due", "value": "£348.00"},
        ],
        "checkout_state": "ready",
    },
    "auth/confirmation.html": {
        "confirmation_facts": [
            {"label": "Reference", "value": "ORD-1042"},
            {"label": "Submitted", "value": "16 September 2026, 14:02 BST"},
            {"label": "Confirmation email", "value": "priya@acme.example"},
            {"label": "Next step", "value": "Fulfilment starts within one working day"},
        ],
        "confirmation_state": "ready",
    },
    "auth/enrolment.html": {
        "form": _ExampleForm(),
        "steps": [
            {"label": "Organisation", "status": "current"},
            {"label": "Contact", "status": "upcoming"},
            {"label": "Preferences", "status": "upcoming"},
        ],
        "enrolment_state": "ready",
    },
    "auth/receipt.html": {
        "receipt_facts": [
            {"label": "Receipt", "value": "ORD-1042"},
            {"label": "Paid on", "value": "16 September 2026"},
            {"label": "Bill to", "value": "Acme Corp, Manchester"},
            {"label": "Plan", "value": "Professional, annual (5 seats)"},
            {"label": "Subtotal", "value": "£290.00"},
            {"label": "VAT (20%)", "value": "£58.00"},
            {"label": "Total paid", "value": "£348.00"},
            {"label": "Payment method", "value": "Card ending 4242"},
        ],
        "receipt_state": "ready",
    },
    "auth/review.html": {
        "review_facts": [
            {"label": "Order", "value": "ORD-1042"},
            {"label": "Plan", "value": "Professional, annual"},
            {"label": "Bill to", "value": "Acme Corp, Manchester"},
            {"label": "Deliver invoice to", "value": "priya@acme.example"},
            {"label": "Card", "value": "Ending 4242"},
            {"label": "Total", "value": "£348.00"},
        ],
        "review_state": "ready",
    },
    "auth/status-tracking.html": {
        "steps": [
            {"label": "Placed", "status": "complete"},
            {"label": "Paid", "status": "complete"},
            {"label": "Fulfilment", "status": "current"},
            {"label": "Ready", "status": "upcoming"},
        ],
        "status_facts": [
            {"label": "Order", "value": "ORD-1042"},
            {"label": "Workspace", "value": "Acme Corp"},
            {"label": "Owner", "value": "priya@acme.example"},
            {"label": "Expected ready", "value": "17 September 2026"},
        ],
        "tracking_state": "ready",
    },
    "docs/home.html": {
        **_DOCS_NAV_CONTEXT,
        "docs_search_action": "/docs/search/",
        # The normal case, and the state the a11y fixture renders. The False
        # branch (a docs site deployed before its content) is covered by
        # test_the_docs_home_empty_state_replaces_the_start_here_cards below.
        "has_published_docs": True,
    },
    "docs/article.html": {
        "crumbs": [
            {"label": "Documentation", "url": "/docs/"},
            {"label": "Billing", "url": "/docs/billing/"},
            {"label": "Reminder schedules"},
        ],
        "docs_nav_items": _DOCS_NAV_ITEMS,
        "docs_nav_active": _DOCS_NAV_ITEMS[1],
        "docs_search_action": "/docs/search/",
        # Multi-line source cannot be an {% include %} argument (Django's tag
        # tokenizer splits on whitespace before it parses quoting), so a real
        # code panel takes its source from the view. The article's own header
        # says so; these two stand in for that. Shaped to match the page's
        # documented stage function and boundary test, not one-liners.
        "reminder_schedule_code": (
            "def next_reminder(invoice):\n"
            "    if invoice.days_overdue >= 14:\n"
            "        return Stage.FINAL_NOTICE\n"
            "    if invoice.days_overdue >= 3:\n"
            "        return Stage.OVERDUE\n"
            "    return Stage.DUE\n"
        ),
        "reminder_test_code": (
            "def test_overdue_boundary_is_day_three():\n"
            "    invoice = make_invoice(days_overdue=3)\n"
            "    assert next_reminder(invoice) is Stage.OVERDUE\n"
            "\n"
            "def test_day_before_overdue_stays_due():\n"
            "    invoice = make_invoice(days_overdue=2)\n"
            "    assert next_reminder(invoice) is Stage.DUE\n"
        ),
        "toc_items": [
            {
                "label": "Escalation order",
                "href": "#escalation-order",
                "children": [
                    {"label": "Changing the thresholds", "href": "#changing-the-thresholds"},
                ],
            },
            {"label": "Testing a schedule change", "href": "#testing-a-schedule"},
            {"label": "Recovery by stage", "href": "#recovery-by-stage"},
        ],
    },
    "docs/api-reference.html": {
        "crumbs": [
            {"label": "Documentation", "url": "/docs/"},
            {"label": "API reference", "url": "/docs/api-reference/"},
            {"label": "Invoices", "url": "/docs/api-reference/invoices/"},
            {"label": "Retrieve"},
        ],
        "docs_nav_items": _DOCS_NAV_ITEMS,
        "docs_nav_active": _DOCS_NAV_ITEMS[2],
        "docs_search_action": "/docs/search/",
        # The normal case, and the state the a11y fixture renders. empty and
        # error branches are covered by dedicated tests below.
        "reference_state": "ready",
        "request_curl_code": (
            "curl https://api.northwind.example/v3/invoices/inv_a1b2c3d4e5f678901234abcd \\\n"
            "  -H 'Authorization: Bearer sk_live_...' \\\n"
            "  -G --data-urlencode 'expand=line_items'\n"
        ),
        "request_python_code": (
            "import northwind\n"
            "\n"
            "client = northwind.Client(api_key='sk_live_...')\n"
            "invoice = client.invoices.retrieve(\n"
            "    'inv_a1b2c3d4e5f678901234abcd',\n"
            "    expand=['line_items'],\n"
            ")\n"
        ),
        "response_success_code": (
            "{\n"
            '  "id": "inv_a1b2c3d4e5f678901234abcd",\n'
            '  "object": "invoice",\n'
            '  "currency": "gbp",\n'
            '  "balance_due": 12500,\n'
            '  "collection_stage": "overdue",\n'
            '  "line_items": [\n'
            '    {"description": "Monthly plan", "amount": 12500}\n'
            "  ]\n"
            "}\n"
        ),
        "toc_items": [
            {"label": "Signature", "href": "#signature"},
            {"label": "Parameters", "href": "#parameters"},
            {"label": "Request", "href": "#request"},
            {"label": "Response", "href": "#response"},
            {"label": "Status codes", "href": "#status-codes"},
        ],
    },
    "docs/toc.html": {
        "crumbs": [
            {"label": "Documentation", "url": "/docs/"},
            {"label": "Billing"},
        ],
        "docs_nav_items": _DOCS_NAV_ITEMS,
        "docs_nav_active": _DOCS_NAV_ITEMS[1],
        "docs_search_action": "/docs/search/",
        # Normal case / a11y fixture. empty and error covered below.
        "toc_state": "ready",
    },
    "docs/navigation.html": {
        "crumbs": [
            {"label": "Documentation", "url": "/docs/"},
            {"label": "Browse"},
        ],
        "docs_section_items": (
            NavItem(key="sec-guides", label="Guides", href="/docs/guides/"),
            NavItem(key="sec-api", label="API reference", href="/docs/api-reference/"),
            NavItem(key="sec-changelog", label="Changelog", href="/docs/changelog/"),
        ),
        "docs_section_active": NavItem(key="sec-guides", label="Guides", href="/docs/guides/"),
        "docs_nav_items": (
            NavItem(
                key="guides-auth",
                label="Authentication",
                section_header=True,
                children=(
                    NavItem(key="guides-api-key", label="API keys", href="/docs/guides/authentication/"),
                    NavItem(key="guides-oauth", label="OAuth", href="/docs/guides/oauth/"),
                ),
            ),
            NavItem(
                key="guides-webhooks",
                label="Webhooks",
                href="/docs/guides/webhooks/",
            ),
            NavItem(
                key="guides-limits",
                label="Rate limits",
                href="/docs/guides/rate-limits/",
            ),
        ),
        "docs_nav_active": NavItem(key="guides-webhooks", label="Webhooks", href="/docs/guides/webhooks/"),
        "docs_search_action": "/docs/search/",
        "navigation_state": "ready",
    },
    "docs/search-results.html": {
        "crumbs": [
            {"label": "Documentation", "url": "/docs/"},
            {"label": "Search"},
        ],
        "docs_nav_items": _DOCS_NAV_ITEMS,
        "docs_nav_active": _DOCS_NAV_ITEMS[0],
        "docs_search_action": "/docs/search/",
        "query": "webhook",
        "results": [
            {
                "title": "Setting up and verifying webhooks",
                "href": "/docs/guides/webhooks/",
                "snippet": "Receive signed events when an invoice is paid, disputed or written off.",
                "section": "Guides",
            },
            {
                "title": "Webhook endpoints",
                "href": "/docs/api-reference/webhooks/",
                "snippet": "List, create and rotate webhook endpoint secrets.",
                "section": "API reference",
            },
        ],
        "results_state": "ready",
    },
    "docs/versioned-content.html": {
        "crumbs": [
            {"label": "Documentation", "url": "/docs/"},
            {"label": "Guides", "url": "/docs/guides/"},
            {"label": "Configuring reminder escalation"},
        ],
        "docs_nav_items": _DOCS_NAV_ITEMS,
        "docs_nav_active": _DOCS_NAV_ITEMS[1],
        "docs_search_action": "/docs/search/",
        "versions": [
            {"label": "3.31.0", "href": "/docs/3.31.0/guides/reminders/", "status": "latest"},
            {"label": "3.30.0", "href": "/docs/3.30.0/guides/reminders/"},
            {"label": "3.28.0", "href": "/docs/3.28.0/guides/reminders/", "status": "deprecated"},
        ],
        "current_version": "3.31.0",
        "latest_version_href": "/docs/3.31.0/guides/reminders/",
        "version_state": "ready",
    },
    "editorial/article.html": {
        "crumbs": [
            {"label": "Journal", "url": "/journal/"},
            {"label": "Operations", "url": "/journal/operations/"},
            {"label": "Why we moved reminder thresholds"},
        ],
        "docs_nav_label": "In this article",
        "docs_search_action": "/journal/search/",
        "author_name": "Amira Okonkwo",
        "author_href": "/journal/authors/amira-okonkwo/",
        "author_initials": "AO",
        "published_on": "12 August 2026",
        "published_iso": "2026-08-12",
        "reading_time": "8 min read",
        "category_label": "Operations",
        "category_href": "/journal/operations/",
        "article_state": "ready",
        "toc_items": [
            {"label": "What changed", "href": "#what-changed"},
            {"label": "The evidence", "href": "#the-evidence"},
            {"label": "What we kept", "href": "#what-we-kept"},
        ],
    },
    "editorial/author.html": {
        "crumbs": [
            {"label": "Journal", "url": "/journal/"},
            {"label": "Authors", "url": "/journal/authors/"},
            {"label": "Amira Okonkwo"},
        ],
        "docs_nav_label": "Also writing",
        "docs_search_action": "/journal/search/",
        "author_name": "Amira Okonkwo",
        "author_initials": "AO",
        "author_role": "Staff writer, Operations",
        "author_bio": (
            "Amira covers how finance teams actually run reminders, disputes "
            "and collections. She previously led customer ops at a mid-market "
            "ERP vendor."
        ),
        "articles": [
            {
                "title": "Why we moved reminder thresholds",
                "href": "/journal/operations/reminder-thresholds/",
                "snippet": ("Three days beats seven when the goal is a conversation, not a chase."),
                "category_label": "Operations",
                "category_href": "/journal/operations/",
                "published_on": "12 August 2026",
                "published_iso": "2026-08-12",
                "reading_time": "8 min read",
            },
            {
                "title": "How a dispute flag pauses escalation",
                "href": "/journal/operations/dispute-flags/",
                "snippet": ("A genuine dispute should stop the clock, not just change the wording on the next nudge."),
                "category_label": "Operations",
                "category_href": "/journal/operations/",
                "published_on": "28 July 2026",
                "published_iso": "2026-07-28",
                "reading_time": "6 min read",
            },
            {
                "title": "When collections handoff fires",
                "href": "/journal/operations/collections-handoff/",
                "snippet": (
                    "The handoff is a product event with an owner, not a spreadsheet row that someone might notice."
                ),
                "category_label": "Operations",
                "category_href": "/journal/operations/",
                "published_on": "4 July 2026",
                "published_iso": "2026-07-04",
                "reading_time": "5 min read",
            },
        ],
        "author_state": "ready",
    },
    "editorial/category.html": {
        "crumbs": [
            {"label": "Journal", "url": "/journal/"},
            {"label": "Operations"},
        ],
        "docs_nav_label": "Other categories",
        "docs_search_action": "/journal/search/",
        "category_label": "Operations",
        "category_description": (
            "How finance teams run reminders, disputes and collections: "
            "thresholds, flags, handoffs and the evidence behind each change."
        ),
        "articles": [
            {
                "title": "Why we moved reminder thresholds",
                "href": "/journal/operations/reminder-thresholds/",
                "snippet": ("Three days beats seven when the goal is a conversation, not a chase."),
                "author_name": "Amira Okonkwo",
                "author_href": "/journal/authors/amira-okonkwo/",
                "published_on": "12 August 2026",
                "published_iso": "2026-08-12",
                "reading_time": "8 min read",
            },
            {
                "title": "How a dispute flag pauses escalation",
                "href": "/journal/operations/dispute-flags/",
                "snippet": ("A genuine dispute should stop the clock, not just change the wording on the next nudge."),
                "author_name": "Amira Okonkwo",
                "author_href": "/journal/authors/amira-okonkwo/",
                "published_on": "28 July 2026",
                "published_iso": "2026-07-28",
                "reading_time": "6 min read",
            },
            {
                "title": "When collections handoff fires",
                "href": "/journal/operations/collections-handoff/",
                "snippet": (
                    "The handoff is a product event with an owner, not a spreadsheet row that someone might notice."
                ),
                "author_name": "Jordan Ellis",
                "author_href": "/journal/authors/jordan-ellis/",
                "published_on": "4 July 2026",
                "published_iso": "2026-07-04",
                "reading_time": "5 min read",
            },
        ],
        "category_state": "ready",
    },
    "editorial/archive.html": {
        "crumbs": [
            {"label": "Journal", "url": "/journal/"},
            {"label": "Archive"},
        ],
        "docs_nav_label": "Jump by year",
        "docs_search_action": "/journal/search/",
        "months": [
            {
                "label": "August 2026",
                "id": "archive-2026-08",
                "articles": [
                    {
                        "title": "Why we moved reminder thresholds",
                        "href": "/journal/operations/reminder-thresholds/",
                        "snippet": ("Three days beats seven when the goal is a conversation, not a chase."),
                        "category_label": "Operations",
                        "author_name": "Amira Okonkwo",
                        "published_on": "12 August 2026",
                        "published_iso": "2026-08-12",
                        "reading_time": "8 min read",
                    },
                ],
            },
            {
                "label": "July 2026",
                "id": "archive-2026-07",
                "articles": [
                    {
                        "title": "How a dispute flag pauses escalation",
                        "href": "/journal/operations/dispute-flags/",
                        "snippet": (
                            "A genuine dispute should stop the clock, not just change the wording on the next nudge."
                        ),
                        "category_label": "Operations",
                        "author_name": "Amira Okonkwo",
                        "published_on": "28 July 2026",
                        "published_iso": "2026-07-28",
                        "reading_time": "6 min read",
                    },
                    {
                        "title": "When collections handoff fires",
                        "href": "/journal/operations/collections-handoff/",
                        "snippet": (
                            "The handoff is a product event with an owner, "
                            "not a spreadsheet row that someone might notice."
                        ),
                        "category_label": "Operations",
                        "author_name": "Jordan Ellis",
                        "published_on": "4 July 2026",
                        "published_iso": "2026-07-04",
                        "reading_time": "5 min read",
                    },
                ],
            },
            {
                "label": "November 2025",
                "id": "archive-2025-11",
                "articles": [
                    {
                        "title": "Late-payment prediction, explained",
                        "href": "/journal/product/late-payment-prediction/",
                        "snippet": (
                            "What the model sees, what it does not, and how a finance team should read the score."
                        ),
                        "category_label": "Product",
                        "author_name": "Sam Rivera",
                        "published_on": "18 November 2025",
                        "published_iso": "2025-11-18",
                        "reading_time": "7 min read",
                    },
                ],
            },
        ],
        "archive_state": "ready",
    },
    "editorial/series.html": {
        "crumbs": [
            {"label": "Journal", "url": "/journal/"},
            {"label": "Series", "url": "/journal/series/"},
            {"label": "Reminder thresholds"},
        ],
        "docs_nav_label": "In this series",
        "docs_search_action": "/journal/search/",
        "series_title": "Reminder thresholds",
        "series_description": (
            "Four parts on why Northwind moved overdue from day seven to day "
            "three, what the evidence showed, and what stayed put."
        ),
        "parts": [
            {
                "number": 1,
                "title": "Why we moved reminder thresholds",
                "href": "/journal/series/reminder-thresholds/1/",
                "snippet": ("Three days beats seven when the goal is a conversation, not a chase."),
                "status": "ready",
                "published_on": "12 August 2026",
                "published_iso": "2026-08-12",
                "reading_time": "8 min read",
            },
            {
                "number": 2,
                "title": "The evidence from six hundred accounts",
                "href": "/journal/series/reminder-thresholds/2/",
                "snippet": ("Median recovery by stage, and why earlier contact reduced the share that needed a call."),
                "status": "ready",
                "published_on": "19 August 2026",
                "published_iso": "2026-08-19",
                "reading_time": "7 min read",
            },
            {
                "number": 3,
                "title": "What we kept unchanged",
                "href": "/journal/series/reminder-thresholds/3/",
                "snippet": (
                    "Dispute flags, prediction ranking and the day-fourteen final notice stayed where they were."
                ),
                "status": "ready",
                "published_on": "26 August 2026",
                "published_iso": "2026-08-26",
                "reading_time": "5 min read",
            },
            {
                "number": 4,
                "title": "How to adopt the calendar in your ledger",
                "href": "/journal/series/reminder-thresholds/4/",
                "snippet": ("A consumer-owned schedule, not a Northwind policy dressed as product."),
                "status": "upcoming",
            },
        ],
        "series_state": "ready",
    },
    "editorial/related.html": {
        "crumbs": [
            {"label": "Journal", "url": "/journal/"},
            {"label": "Operations", "url": "/journal/operations/"},
            {
                "label": "Why we moved reminder thresholds",
                "url": "/journal/operations/reminder-thresholds/",
            },
            {"label": "Related"},
        ],
        "docs_nav_label": "Related groups",
        "docs_search_action": "/journal/search/",
        "source_title": "Why we moved reminder thresholds",
        "source_href": "/journal/operations/reminder-thresholds/",
        "groups": [
            {
                "id": "related-same-category",
                "heading": "More in Operations",
                "items": [
                    {
                        "title": "How a dispute flag pauses escalation",
                        "href": "/journal/operations/dispute-flags/",
                        "snippet": (
                            "A genuine dispute should stop the clock, not just change the wording on the next nudge."
                        ),
                        "meta": "Amira Okonkwo · 6 min read",
                    },
                    {
                        "title": "When collections handoff fires",
                        "href": "/journal/operations/collections-handoff/",
                        "snippet": (
                            "The handoff is a product event with an owner, "
                            "not a spreadsheet row that someone might notice."
                        ),
                        "meta": "Jordan Ellis · 5 min read",
                    },
                ],
            },
            {
                "id": "related-same-author",
                "heading": "More by Amira Okonkwo",
                "items": [
                    {
                        "title": "The evidence from six hundred accounts",
                        "href": "/journal/series/reminder-thresholds/2/",
                        "snippet": (
                            "Median recovery by stage, and why earlier contact reduced the share that needed a call."
                        ),
                        "meta": "Series · 7 min read",
                    },
                ],
            },
            {
                "id": "related-further",
                "heading": "Further reading",
                "items": [
                    {
                        "title": "Late-payment prediction, explained",
                        "href": "/journal/product/late-payment-prediction/",
                        "snippet": (
                            "What the model sees, what it does not, and how a finance team should read the score."
                        ),
                        "meta": "Product · 7 min read",
                    },
                ],
            },
        ],
        "related_state": "ready",
    },
    "editorial/reading-progress.html": {
        "crumbs": [
            {"label": "Journal", "url": "/journal/"},
            {"label": "Operations", "url": "/journal/operations/"},
            {"label": "Why we moved reminder thresholds"},
        ],
        "docs_nav_label": "On this page",
        "docs_search_action": "/journal/search/",
        "progress_state": "ready",
        "toc_items": [
            {"label": "What changed", "href": "#what-changed"},
            {"label": "The evidence", "href": "#the-evidence"},
            {"label": "What we kept", "href": "#what-we-kept"},
        ],
    },
    "marketing/landing.html": {
        "logos": _MARKETING_LOGOS,
        "features": [
            {
                "icon": "bell",
                "heading": "Automatic reminders",
                "body": "Chases send themselves on your schedule, and stop the moment the money lands.",
                "url": "/features/reminders/",
            },
            {
                "icon": "check",
                "heading": "Reconciliation",
                "body": "Payments match themselves off against open invoices, without a spreadsheet.",
                "url": "/features/reconciliation/",
            },
            {
                "icon": "calendar",
                "heading": "Late-payment prediction",
                "body": "Know which accounts slip before they do, from how they have paid you before.",
                "url": "/features/prediction/",
            },
        ],
        "feature_rows": [
            {
                "heading": "Reminders that go out without you",
                "body": (
                    "Set the schedule once. Northwind sends the first nudge before the due "
                    "date, the firm one after it, and stops the moment the money lands."
                ),
                "media": _product_chrome(title="Reminder schedule", stage_svg=_reminder_stage_svg()),
            },
            {
                "heading": "Know who is about to run late",
                "body": (
                    "Every account carries a prediction based on how it has actually paid you "
                    "before, not on its stated terms."
                ),
                "media": _product_chrome(title="Payment risk", stage_svg=_prediction_stage_svg()),
            },
        ],
        "stats": [
            {"value": "21 days", "label": "Average time to pay"},
            {"value": "98%", "label": "Invoices collected in 60 days"},
            {"value": "4.9/5", "label": "Finance team review score"},
        ],
        "footer_groups": _MARKETING_FOOTER_GROUPS,
        # Layered product chrome for scorecard S5 (beside placement). Tokens
        # only; clean-room depth vs Plus stills, never kit markup.
        "hero_media": _product_chrome(
            title="Open invoices",
            stage_svg=_invoice_stage_svg(),
            stacked=True,
        ),
    },
    "marketing/pricing.html": {
        "solo_features": [
            "Unlimited invoices",
            "Automatic reminders",
            "PDF export",
            "Email support",
        ],
        "team_features": [
            "Everything in Solo",
            "Up to 10 users",
            "Shared templates",
            "Priority support",
        ],
        "scale_features": [
            "Everything in Team",
            "Multi-currency",
            "Custom roles",
            "Dedicated success manager",
        ],
        "faq_items": [
            {"question": "Can I cancel?", "answer": "Any time, from the billing page."},
            {
                "question": "Do you offer annual billing?",
                "answer": "Yes. Annual plans take two months off the monthly rate.",
            },
            {
                "question": "Can I change plan mid-cycle?",
                "answer": "Yes. Upgrades are prorated; downgrades take effect next cycle.",
            },
        ],
        "footer_groups": _MARKETING_FOOTER_GROUPS,
    },
    "marketing/about.html": {
        "stats": [{"value": "11", "label": "People"}, {"value": "4", "label": "Countries"}],
        "footer_groups": _MARKETING_FOOTER_GROUPS,
    },
    "marketing/campaign.html": {
        "offer_inclusions": [
            "Scale features for ninety days",
            "Team rate locked for the first year",
            "Dedicated onboarding call",
            "Import help for your first ledger",
        ],
        "stats": [
            {"value": "31 Oct", "label": "Offer closes"},
            {"value": "90 days", "label": "Scale included"},
            {"value": "£29", "label": "Locked monthly rate"},
        ],
        "faq_items": [
            {
                "question": "What happens after 31 October?",
                "answer": "New signups return to list price. Anyone who claimed the offer keeps the locked Team rate for the first year.",
            },
            {
                "question": "Do I need a card to claim it?",
                "answer": "No. The thirty-day trial still needs no card. The locked rate applies only if you stay after the trial.",
            },
            {
                "question": "Can I switch to Solo later?",
                "answer": "Yes. Downgrades take effect on the next invoice; the Scale window ends when you leave Team or Scale.",
            },
        ],
        "footer_groups": _MARKETING_FOOTER_GROUPS,
    },
    "marketing/contact.html": {
        "form": _ContactForm(),
        "contact_state": "ready",
        "faq_items": _CONTACT_FAQ,
        "footer_groups": _MARKETING_FOOTER_GROUPS,
    },
    "marketing/conversion.html": {
        "form": _LeadForm(),
        "steps": _CONVERSION_STEPS,
        "conversion_state": "ready",
        "footer_groups": _MARKETING_FOOTER_GROUPS,
    },
}

# --- The example SECTIONS (3.1.0, plan Phase 6a) ----------------------------
#
# A section is a fragment, not a document: it is the band a consumer copies
# into a page they already own. So sections are held to a different contract
# from the whole-page examples above (no doctype, no <html>, no #bw-main), and
# are listed separately rather than folded into _EXAMPLE_CONTEXTS.
#
# List-shaped sections need context: a Django template cannot build a list of
# dicts (or a list of strings for the feature checklist) inline. Sections that
# call scalar-only includes still render from an empty context.
_SECTION_FEATURES = [
    {
        "icon": "bell",
        "heading": "Automatic reminders",
        "body": "Chase on your schedule, not when you remember.",
        "url": "/features/reminders/",
    },
    {
        "icon": "calendar",
        "heading": "Late-payment prediction",
        "body": "Know which accounts slip before they do.",
    },
    {
        "icon": "check",
        "heading": "Reconciliation",
        "body": "Payments matched to invoices automatically.",
    },
]

# The listing entry contract (3.2.0, plan Phase 6a wave 2). One list serves all
# three listing variants, which is the whole finding those variants produced:
# what they share is the ENTRY SHAPE, not a grid, so no grid component was
# promoted out of them. A fourth variant that cannot render from this list is
# evidence the contract is wrong, not a reason to add a second list here.
_SECTION_ENTRIES = [
    {
        "title": "Chasing without the awkwardness",
        "summary": "How to write a reminder that gets paid without costing you the relationship.",
        "url": "/blog/chasing-without-the-awkwardness/",
        "meta": "14 July 2026",
        "tag": "Guides",
        "image": "/static/blog/chasing.jpg",
        "image_alt": "A printed invoice on a desk beside a phone",
        "category": "Chasing",
        "updated": "14 July 2026",
    },
    {
        "title": "What thirty days actually means",
        "summary": "Payment terms are a negotiation, not a setting. Here is how to pick yours.",
        "url": "/blog/what-thirty-days-means/",
        "meta": "2 July 2026",
        "tag": "Cashflow",
        "image": "/static/blog/terms.jpg",
        "image_alt": "A calendar with a payment date circled",
        "category": "Terms",
        "updated": "2 July 2026",
    },
    {
        "title": "Reconciliation, and why it is nobody's favourite",
        "summary": "Matching payments to invoices by hand is the tax you pay for getting paid.",
        "url": "/blog/reconciliation/",
        "meta": "20 June 2026",
        "tag": "Operations",
        "image": "/static/blog/reconciliation.jpg",
        "image_alt": "A bank statement beside a stack of invoices",
        "category": "Accounting",
        "updated": "20 June 2026",
    },
]

# Feature rows / list / pricing comparison fixtures for sections that call the
# Phase C includes (list-shaped context; cannot be authored inline).

_SECTION_FEATURE_ROW_MEDIA = mark_safe(
    '<svg viewBox="0 0 400 260" width="400" height="260" aria-hidden="true" focusable="false">'
    '<rect x="16" y="16" width="368" height="228" rx="12" '
    'fill="var(--bw-color-surface-sunken)" stroke="var(--bw-color-border)" />'
    "</svg>"
)
_SECTION_FEATURE_ROWS = [
    {
        "heading": "Reminders that go out without you",
        "body": (
            "Set the schedule once. Northwind sends the first nudge before the due "
            "date, the firm one after it, and stops the moment the money lands."
        ),
        "media": _SECTION_FEATURE_ROW_MEDIA,
    },
    {
        "heading": "Know who is about to run late",
        "body": (
            "Every account carries a prediction based on how it has actually paid you before, not on its stated terms."
        ),
        "media": _SECTION_FEATURE_ROW_MEDIA,
    },
]
_SECTION_FEATURE_LIST_ITEMS = [
    "Unlimited invoices and credit notes",
    "Automatic reminders on your own schedule",
    "Late-payment prediction on every account",
    "Bank reconciliation with Open Banking feeds",
    "VAT returns prepared and filed",
    "Export to CSV, or the API if you would rather",
]
_SECTION_PRODUCT_SHOT_MEDIA = mark_safe(
    '<svg viewBox="0 0 480 320" width="480" height="320" aria-hidden="true" focusable="false">'
    '<rect width="480" height="320" fill="var(--bw-color-surface-sunken)" />'
    '<rect x="24" y="24" width="240" height="16" rx="8" fill="var(--bw-color-border)" />'
    '<rect x="24" y="60" width="160" height="16" rx="8" fill="var(--bw-color-border)" />'
    "</svg>"
)
_SECTION_CASE_LIST_ITEMS = [
    {
        "result": "3.2x",
        "heading": "Receivables cycle",
        "body": "Median days-to-cash after the chase sequence shipped.",
        "url": "/work/receivables/",
    },
    {
        "result": "14 days",
        "heading": "Onboarding",
        "body": "Time from signup to first reconciled month.",
    },
    {
        "heading": "Bank feed adoption",
        "body": "Share of active accounts with a live Open Banking connection.",
        "url": "/work/bank-feeds/",
    },
]
_SECTION_DIRECTORY_ITEMS = [
    {
        "number": "01",
        "icon": "folder",
        "heading": "django-brickwork",
        "url": "/packages/django-brickwork/",
        "body": "The professional UI substrate for server-rendered Django.",
        "version": "3.34.0",
        "status": "Stable",
        "install": "pip install django-brickwork",
    },
    {
        "number": "02",
        "icon": "file",
        "heading": "django-icv-tree",
        "url": "/packages/django-icv-tree/",
        "body": "Materialised-path trees with a settings-string FK contract.",
        "version": "1.4.0",
        "status": "Stable",
        "install": "pip install django-icv-tree",
    },
    {
        "number": "03",
        "heading": "django-boundary",
        "body": "Tenant boundary mixins a consumer composes itself.",
        "version": "0.9.0",
        "status": "Beta",
    },
]
_SECTION_METHOD_ITEMS = [
    {
        "heading": "RECE",
        "stages": "Reach · Engage · Convert · Expand",
        "body": "The growth method: stages with measurable movement between them.",
        "url": "/rece/",
        "link_label": "Read RECE",
    },
    {
        "heading": "PRIME",
        "stages": "Prime · Run · Inspect · Merge · Evolve",
        "body": "The delivery method: a loop your whole engineering practice can run on.",
        "url": "/prime/",
        "link_label": "Read PRIME",
    },
]
_SECTION_OUTCOME_ITEMS = [
    {
        "heading": "Positioning",
        "body": "A clear offer a buyer can recognise in one sitting.",
    },
    {
        "heading": "Site architecture",
        "body": "Pages and packages that stay maintainable as the site grows.",
    },
    {
        "heading": "Delivery",
        "body": "Shipped work with a loop your team can run again.",
    },
]
_SECTION_COMPARISON_PLANS = [
    "Solo, £9 a month",
    "Team, £29 a month",
    "Scale, £89 a month",
]
_YES = {"included": True}
_NO = {"included": False}
_SECTION_COMPARISON_ROWS = [
    {"label": "Invoices a month", "cells": ["Unlimited", "Unlimited", "Unlimited"]},
    {"label": "People with a login", "cells": ["1", "Up to 10", "Unlimited"]},
    {"label": "Automatic reminders", "cells": [_YES, _YES, _YES]},
    {"label": "Late-payment prediction", "cells": [_NO, _YES, _YES]},
    {"label": "Shared chasing inbox", "cells": [_NO, _YES, _YES]},
    {"label": "Currencies", "cells": ["Sterling only", "Sterling and euro", "Any, with daily rates"]},
    {"label": "Legal entities", "cells": ["1", "1", "Unlimited"]},
    {"label": "SAML sign-in", "cells": [_NO, _NO, _YES]},
    {"label": "Audit trail export", "cells": [_NO, "90 days", "7 years"]},
    {"label": "Support", "cells": ["Email, next working day", "Email, same working day", "Email and phone, one hour"]},
]

# The pricing tiers, in the shape sections/pricing/three-tier.html documents.
# Note the key is cta_url even though the kwarg _pricing_table.html forwards is
# cta_href: that asymmetry is deliberate (consumer data vs an emitted
# attribute), documented in the plan, and pinned by the CTA-href test below.
_SECTION_TIERS = [
    {
        "name": "Solo",
        "price": "£9",
        "period": "/month",
        "description": "For one person invoicing a handful of clients.",
        "features": ["Unlimited invoices", "Automatic reminders"],
        "cta_label": "Start free trial",
        "cta_url": "/accounts/signup/?plan=solo",
    },
    {
        "name": "Team",
        "price": "£29",
        "period": "/month",
        "description": "For a finance function of two to ten.",
        "features": ["Everything in Solo", "Up to 10 users"],
        "cta_label": "Start free trial",
        "cta_url": "/accounts/signup/?plan=team",
        "highlighted": True,
        "badge": "Most popular",
    },
    {
        "name": "Scale",
        "price": "£89",
        "period": "/month",
        "description": "Multi-entity, multi-currency, audit trails.",
        "features": ["Everything in Team", "Multi-currency"],
        "cta_label": "Talk to sales",
        "cta_url": "/contact/",
    },
]

# Every trend carries a trend_label: a trend without one is a template-authoring
# defect _stat.html enforces at its own render (VIZ-002 / BR-BW-TPL-007), and the
# third stat omits both because not every number has a delta worth showing.
_SECTION_STATS = [
    {
        "value": "21 days",
        "label": "Average time to pay",
        "trend": "down",
        "trend_label": "17 days faster than before",
    },
    {
        "value": "£1.4m",
        "label": "Chased and collected this quarter",
        "trend": "up",
        "trend_label": "up 12% on last quarter",
    },
    {"value": "94%", "label": "Invoices paid without a phone call"},
]

# Pre-rendered portrait / bio images for #116 section examples. SVG so the
# fixture needs no binary asset; alt text is the accessible name.
_SECTION_PORTRAIT_IMAGE = mark_safe(
    '<svg viewBox="0 0 300 400" width="300" height="400" role="img" '
    'aria-labelledby="portrait-ada-title">'
    '<title id="portrait-ada-title">Ada Lovelace</title>'
    '<rect width="300" height="400" rx="12" fill="var(--bw-color-surface-sunken)"/>'
    '<circle cx="150" cy="140" r="56" fill="var(--bw-color-border-strong)"/>'
    '<rect x="70" y="220" width="160" height="120" rx="80" fill="var(--bw-color-border-strong)"/>'
    "</svg>"
)
_SECTION_BIO_IMAGE = mark_safe(
    '<svg viewBox="0 0 96 96" width="96" height="96" role="img" '
    'aria-labelledby="bio-ada-title">'
    '<title id="bio-ada-title">Ada Lovelace</title>'
    '<rect width="96" height="96" rx="12" fill="var(--bw-color-surface-sunken)"/>'
    '<circle cx="48" cy="36" r="18" fill="var(--bw-color-border-strong)"/>'
    '<rect x="18" y="60" width="60" height="40" rx="30" fill="var(--bw-color-border-strong)"/>'
    "</svg>"
)

_SECTION_CONTEXTS: dict[str, dict[str, object]] = {
    # Modal journey fragment (Beat Phase D): extends the shipped modal chrome,
    # so it is a fragment like a section, not a full document.
    "sections/modal/confirm.html": {
        "title": "Reset demo data",
        "modal_id": "confirm-reset",
        "close_href": "/interactions/",
        "backdrop_dismiss": False,
        # md is the CSS default (no --md rule); sm/lg/full carry size rules.
        "size": "sm",
    },
    "sections/content/callout.html": {},
    "sections/content/code.html": {},
    "sections/content/media-and-text.html": {},
    "sections/content/pager.html": {},
    "sections/content/prose-block.html": {},
    "sections/cta/centred-band.html": {},
    "sections/cta/full-bleed.html": {},
    "sections/cta/split.html": {},
    "sections/cta/start-aligned.html": {},
    "sections/bio/article-foot.html": {"bio_image": _SECTION_BIO_IMAGE},
    "sections/features/alternating-rows.html": {"feature_rows": _SECTION_FEATURE_ROWS},
    "sections/features/icon-grid.html": {"features": _SECTION_FEATURES},
    "sections/features/simple-list.html": {"feature_list_items": _SECTION_FEATURE_LIST_ITEMS},
    "sections/case-list/ruled.html": {"case_list_items": _SECTION_CASE_LIST_ITEMS},
    "sections/directory/numbered.html": {"directory_items": _SECTION_DIRECTORY_ITEMS},
    "sections/methods/quiet-columns.html": {"method_items": _SECTION_METHOD_ITEMS},
    "sections/outcomes/quiet-columns.html": {"outcome_items": _SECTION_OUTCOME_ITEMS},
    "sections/section/intro.html": {},
    "sections/section/reveal.html": {"feature_list_items": _SECTION_FEATURE_LIST_ITEMS},
    "sections/hero/bleed-soft-stage.html": {},
    "sections/hero/centred.html": {},
    "sections/hero/media-behind.html": {},
    "sections/hero/minimal.html": {},
    "sections/hero/product-shot.html": {
        "eyebrow": "Invoicing",
        "heading": "See it before you sign up",
        "lede": "A real screenshot, framed like product marketing rather than a live specimen.",
        "primary_cta_label": "Start free trial",
        "primary_cta_href": "/accounts/signup/",
        "media_placement": "beside",
        "shot_content": _SECTION_PRODUCT_SHOT_MEDIA,
    },
    "sections/hero/soft-stage.html": {},
    "sections/hero/split-media.html": {},
    "sections/listing/card-grid.html": {"entries": _SECTION_ENTRIES},
    "sections/listing/compact-table.html": {"entries": _SECTION_ENTRIES},
    "sections/listing/media-list.html": {"entries": _SECTION_ENTRIES},
    "sections/faq/single-column.html": {},
    "sections/faq/two-column.html": {},
    "sections/portrait/end.html": {"portrait_image": _SECTION_PORTRAIT_IMAGE},
    "sections/portrait/start.html": {"portrait_image": _SECTION_PORTRAIT_IMAGE},
    "sections/pricing/comparison-table.html": {
        "comparison_plans": _SECTION_COMPARISON_PLANS,
        "comparison_rows": _SECTION_COMPARISON_ROWS,
    },
    "sections/pricing/single-plan.html": {},
    "sections/pricing/three-tier.html": {"tiers": _SECTION_TIERS},
    "sections/stats/card-row.html": {},
    "sections/stats/inline-band.html": {"stats": _SECTION_STATS},
    "sections/stats/start-aligned.html": {"stats": _SECTION_STATS},
    "sections/stats/plain-start.html": {"stats": _SECTION_STATS},
    "sections/testimonial/logo-and-quote.html": {},
    "sections/testimonial/quote-grid.html": {},
    "sections/testimonial/single-quote.html": {},
}


def _example_engine() -> Engine:
    """A standalone engine that CAN see the examples.

    This is the only supported way to render an example, and the gallery uses
    the same shape. It deliberately does not touch the project's configured
    engines: pointing those at the examples directory would rebuild the
    extendable-page contract ADR-056 retires.

    ``app_dirs=True`` so the examples can resolve the brickwork components and
    shells they compose, exactly as they will in the project that copies them.

    The library set comes from ``get_default_libraries()``, the same discovery
    the configured DjangoTemplates backend runs. A bare ``Engine()`` does NOT
    inherit it, so ``{% load static %}`` and ``{% load i18n %}`` would fail;
    passing an explicit ``libraries`` dict instead REPLACES the set rather than
    extending it, with the same result. This is the one non-obvious line in
    rendering off-loader templates, and the gallery needs it too.
    """
    return Engine(
        dirs=[str(examples.examples_root())],
        app_dirs=True,
        libraries=get_default_libraries(),
    )


# --- 1. The loader cannot resolve an example --------------------------------


@pytest.mark.parametrize("name", sorted(_EXAMPLE_CONTEXTS))
def test_the_template_loader_cannot_resolve_an_example(name: str) -> None:
    """ADR-056 section 3: examples are package data, never on the loader path.

    A consumer must not be able to {% extends %} an example even by accident,
    which is what makes "pages are yours" structural rather than a request.
    """
    with pytest.raises(TemplateDoesNotExist):
        get_template(f"brickwork/examples/{name}")


@pytest.mark.parametrize("name", sorted(_EXAMPLE_CONTEXTS))
def test_no_example_is_reachable_under_any_plausible_prefix(name: str) -> None:
    # The bare name and the marketing namespace are the two other spellings a
    # consumer might reasonably try after seeing the file in the wheel.
    for candidate in (name, f"examples/{name}", f"brickwork_marketing/examples/{name}"):
        with pytest.raises(TemplateDoesNotExist):
            get_template(candidate)


def test_examples_do_not_live_under_any_app_templates_directory() -> None:
    """The mechanism itself, asserted directly rather than through its effect.

    APP_DIRS walks <app>/templates/. An examples tree that ended up inside one
    would be loadable no matter what the tests above happened to probe for.
    """
    root = examples.examples_root()
    assert root.name == "examples"
    assert "templates" not in root.parts[len(root.parts) - 3 :]


# --- 2. Every example renders, so drift against components fails CI ---------


@pytest.mark.parametrize("name", sorted(_EXAMPLE_CONTEXTS))
def test_every_example_renders_a_complete_document(name: str) -> None:
    template = _example_engine().get_template(name)
    html = template.render(Context(_EXAMPLE_CONTEXTS[name]))

    assert html.lstrip().lower().startswith("<!doctype html>")
    assert "<html" in html and "</html>" in html
    # The skip link's target: every example is a real, navigable page.
    assert 'id="bw-main"' in html


@pytest.mark.parametrize("name", sorted(_EXAMPLE_CONTEXTS))
def test_no_example_leaks_an_unresolved_template_variable(name: str) -> None:
    """An example is copy-paste source, so a stray {{ placeholder }} that never
    resolves would be shipped into a consumer's project verbatim."""
    template = _example_engine().get_template(name)
    html = template.render(Context(_EXAMPLE_CONTEXTS[name]))
    assert "{{" not in html
    assert "{%" not in html


def test_the_shipped_example_set_matches_what_the_tests_cover() -> None:
    """A new example with no context entry would otherwise be silently untested."""
    assert set(examples.list_examples()) == set(_EXAMPLE_CONTEXTS) | set(_SECTION_CONTEXTS)


def test_every_page_example_is_listed_in_the_examples_readme() -> None:
    """A new example with no README row is silently unfindable.

    icvoss/django-brickwork#199: ``app/date-range-picker.html`` shipped
    without ever being added to ``src/brickwork/examples/README.md``'s file
    table, so a consumer had no way to discover it short of reading the
    examples directory itself, and filed icvoss/django-brickwork#172 asking
    for the component it deliberately replaces. Sections are excluded: they
    are listed in their own table, under a different heading, in the same
    file.
    """
    on_disk = {name for name in examples.list_examples() if not name.startswith("sections/")}

    readme_text = (Path(__file__).resolve().parent.parent / "src" / "brickwork" / "examples" / "README.md").read_text(
        encoding="utf-8"
    )
    listed = set(re.findall(r"^\|\s*`([\w./-]+\.html)`\s*\|", readme_text, flags=re.MULTILINE))

    missing = on_disk - listed
    assert not missing, (
        f"{sorted(missing)} shipped in src/brickwork/examples/ but not listed in "
        "src/brickwork/examples/README.md's file table (icvoss/django-brickwork#199)"
    )


@pytest.mark.parametrize(
    ("name", "media_placement", "obsolete_class"),
    [
        ("sections/hero/media-behind.html", "behind", "bw-hero-behind"),
        ("sections/hero/split-media.html", "beside", "bw-hero-split"),
    ],
)
def test_hero_examples_use_the_shipped_media_placement_contract(
    name: str, media_placement: str, obsolete_class: str
) -> None:
    source = examples.read_example(name)
    assert "brickwork_marketing/components/_hero.html" in source
    assert f'media_placement="{media_placement}"' in source
    assert obsolete_class not in source


# --- 3. The example sections (3.1.0, plan Phase 6a) -------------------------


@pytest.mark.parametrize("name", sorted(_SECTION_CONTEXTS))
def test_every_section_renders(name: str) -> None:
    html = _example_engine().get_template(name).render(Context(_SECTION_CONTEXTS[name]))
    assert html.strip(), f"{name} rendered empty"


@pytest.mark.parametrize("name", sorted(_SECTION_CONTEXTS))
def test_a_section_is_a_fragment_not_a_document(name: str) -> None:
    """The contract that separates a section from a whole-page example.

    A section is dropped INTO a page the consumer already owns, so emitting a
    doctype or an <html> element would produce a nested document the moment it
    was used as intended.
    """
    html = _example_engine().get_template(name).render(Context(_SECTION_CONTEXTS[name]))
    lowered = html.lower()
    assert "<!doctype" not in lowered
    assert "<html" not in lowered
    assert "<body" not in lowered


@pytest.mark.parametrize("name", sorted(_SECTION_CONTEXTS))
def test_no_section_leaks_an_unresolved_template_variable(name: str) -> None:
    html = _example_engine().get_template(name).render(Context(_SECTION_CONTEXTS[name]))
    assert "{{" not in html
    assert "{%" not in html


@pytest.mark.parametrize("name", sorted(_SECTION_CONTEXTS))
def test_the_loader_cannot_resolve_a_section_either(name: str) -> None:
    """ADR-056 applies to sections exactly as it does to pages."""
    with pytest.raises(TemplateDoesNotExist):
        get_template(f"brickwork/examples/{name}")


@pytest.mark.parametrize("name", sorted(_SECTION_CONTEXTS))
def test_every_section_class_it_emits_is_actually_styled(name: str) -> None:
    """The icvoss/django-brickwork#120 defect class, applied to sections.

    A section whose markup names a class the shipped stylesheet does not define
    renders unstyled in the consumer's project while passing every "does it
    render" test. Catching that needs the compiled CSS, not the source, because
    the source is what the build consumes rather than what ships.

    Structural hooks with no styling of their own are exempt by name: block
    roots whose children carry every rule. They are listed explicitly so a
    genuinely dead class cannot hide among them.
    """
    unstyled_by_design = {
        # Block roots positioned entirely by their own children's rules.
        "bw-btn__label",
        "bw-feature-grid-section",
        "bw-feature-list-section",
        "bw-case-list-section",
        "bw-content-section",
        # Shared by all three listing variants, which have no layout in common:
        # every rule lives on __intro/__heading/__lede and the per-variant roots.
        "bw-listing-section",
        # Wave 2 (3.2.0). Each is a section root whose children carry every
        # rule, verified individually: none has a bare rule and all have styled
        # descendants. bw-pricing-table-section is the shipped component's own
        # root, in the same position as bw-feature-grid-section above.
        "bw-pricing-table-section",
        "bw-comparison-table",
        "bw-single-plan",
        "bw-faq-columns",
        "bw-testimonial-grid-section",
        "bw-stat-cards-section",
    }
    html = _example_engine().get_template(name).render(Context(_SECTION_CONTEXTS[name]))
    missing = unstyled_classes(html, allowlist=unstyled_by_design)
    assert not missing, f"{name} emits classes with no rule in the shipped CSS: {missing}"


def test_the_prose_floor_styles_the_elements_long_form_content_actually_uses() -> None:
    """Plan Phase 6 gate 2: blog and docs pages are mostly unclassed markup.

    Before 3.1.0 the package shipped no element-level rule at all, so a rendered
    Markdown body fell back to UA defaults inside an otherwise themed page. Each
    element below appears in a real shipped section, so a regression here is a
    visible defect on a page a consumer copied.
    """
    for selector in (
        "blockquote",
        "code",
        "pre",
        "table",
        "th",
        "caption",
        "figcaption",
        "hr",
    ):
        assert f".bw-prose :where({selector}" in _COMPILED_CSS or f", {selector}" in _COMPILED_CSS, (
            f"the prose floor does not style <{selector}>"
        )


def test_the_prose_floor_lands_at_zero_specificity() -> None:
    """Every descendant rule is wrapped in :where() so a consumer's own class on
    any child wins without !important. That is what makes it a floor rather than
    a style to fight."""
    assert ".bw-prose :where(" in _COMPILED_CSS
    # The block itself must never resort to !important to hold its ground.
    prose_block = _COMPILED_CSS[_COMPILED_CSS.index(".bw-prose") :]
    prose_block = (
        prose_block[: prose_block.index("/* --- Dark-theme resets")]
        if "/* --- Dark-theme resets" in prose_block
        else prose_block[:6000]
    )
    assert "!important" not in prose_block


# --- CTA hrefs actually reach the rendered anchors (ADR-060 spelling hunt) ---

# _hero.html and _cta.html accept the flat kwargs as *_href (#98); the
# marketing examples once passed the pre-#98 *_url spelling, which the
# templates never read, so the CTA buttons silently rendered with no href.
# This pins that every documented CTA link in the shipped examples is real.
_EXAMPLE_CTA_HREFS: dict[str, list[str]] = {
    "marketing/landing.html": ["/accounts/signup/", "/demo/", "/contact/"],
    "marketing/pricing.html": ["/accounts/signup/"],
    "marketing/about.html": ["/accounts/signup/", "/docs/"],
    "marketing/comparison.html": ["/accounts/signup/?plan=team"],
}


@pytest.mark.parametrize("name,hrefs", sorted(_EXAMPLE_CTA_HREFS.items()))
def test_example_marketing_cta_hrefs_reach_the_rendered_button(name: str, hrefs: list[str]) -> None:
    template = _example_engine().get_template(name)
    html = template.render(Context(_EXAMPLE_CONTEXTS[name]))
    for href in hrefs:
        assert f'href="{href}"' in html, f"{name} lost its CTA href={href!r} (flat kwarg must be *_href, not *_url)"


@pytest.mark.parametrize(
    "name",
    [
        "marketing/landing.html",
        "marketing/pricing.html",
        "marketing/about.html",
        "marketing/comparison.html",
    ],
)
def test_marketing_footers_use_shared_link_group_vocabulary(name: str) -> None:
    """Marketing archetypes share footer grouping without feature-card chrome.

    The marketing shell owns the landmark and empty slots only. Authored
    examples call `_marketing_footer_groups.html` so groups stack at narrow
    widths and form two columns from the sm breakpoint (#500 / #542).
    """
    template = _example_engine().get_template(name)
    html = template.render(Context(_EXAMPLE_CONTEXTS[name]))

    assert 'class="bw-marketing-footer__groups"' in html
    assert '<nav class="bw-marketing-footer__group" aria-labelledby="footer-product-heading">' in html
    assert '<nav class="bw-marketing-footer__group" aria-labelledby="footer-company-heading">' in html
    assert 'id="footer-product-heading">Product</h2>' in html
    assert 'id="footer-company-heading">Company</h2>' in html
    assert "bw-feature-grid" not in html.split("bw-site-footer")[-1]
    assert "bw-feature-card" not in html.split("bw-site-footer")[-1]
    assert html.index("footer-product-heading") < html.index("footer-company-heading")


# --- The base example carries every load-bearing line -----------------------

# examples/base.html is a STANDALONE document a consumer copies, so it cannot
# extend shell/base.html: copying a one-line extends would gain them nothing.
# That independence means it can drift. This is the drift check: each element
# below is load-bearing infrastructure the shell provides, and the base example
# must carry it or a consumer who copies the example silently loses it.
_LOAD_BEARING = {
    "the stylesheet link": r"brickwork/dist/brickwork\.css",
    "the skip link": r'class="bw-skip-link"\s+href="#bw-main"',
    "the skip link target": r'id="bw-main"',
    "the main element is focusable": r'id="bw-main"[^>]*tabindex="-1"',
    "the toast swap root": r"_toast_region\.html",
    "the modal swap root": r'id="bw-modal-root"',
    "the slide-over swap root": r'id="bw-slide-over-root"',
    "the theme axis": r"data-theme=",
    "the density axis": r"data-density=",
    "the direction axis": r"\bdir=",
    "the language attribute": r"\blang=",
    "the brand hook": r"data-bw-brand=",
    "the viewport meta": r'name="viewport"',
}


@pytest.mark.parametrize("description,pattern", sorted(_LOAD_BEARING.items()))
def test_the_base_example_carries_every_load_bearing_line(description: str, pattern: str) -> None:
    source = examples.read_example("base.html")
    assert re.search(pattern, source), f"examples/base.html has lost {description}"


def test_the_base_example_does_not_extend_a_shipped_shell() -> None:
    """It is a standalone document on purpose: a consumer copies it to OWN the
    skeleton. An extends line here would make the copy pointless."""
    assert "{% extends" not in examples.read_example("base.html")


def test_the_base_example_annotates_its_load_bearing_lines() -> None:
    # The annotation IS the deliverable for this file (ADR-056 section 4), so
    # an unannotated base example has failed at its job even if it renders.
    source = examples.read_example("base.html")
    assert source.count("LOAD-BEARING") >= 5


# --- The accessor module ----------------------------------------------------


def test_list_examples_returns_posix_relative_names() -> None:
    names = examples.list_examples()
    assert "base.html" in names
    assert "marketing/landing.html" in names
    assert all(not name.startswith("/") for name in names)
    assert names == sorted(names)


def test_read_example_returns_the_source_text() -> None:
    assert "{% extends" in examples.read_example("marketing/landing.html")


def test_read_example_rejects_an_unknown_name() -> None:
    with pytest.raises(examples.ExampleNotFoundError):
        examples.read_example("app/nope.html")


def test_read_example_rejects_path_traversal() -> None:
    # A gallery passing a user-supplied name must not be able to read the
    # package's own source, let alone outside it.
    with pytest.raises(examples.ExampleNotFoundError):
        examples.read_example("../templates/brickwork/shell/base.html")


def test_example_not_found_is_not_a_key_error() -> None:
    # Same reason IconNotFoundError stopped subclassing KeyError (#74): a
    # KeyError inside a template variable resolution is swallowed and
    # re-surfaces as silently empty output.
    assert not issubclass(examples.ExampleNotFoundError, KeyError)


# --- A fixture value must actually survive into the render (#232) -----------
#
# icvoss/django-brickwork#232: app/detail.html passed items=breadcrumb_items
# into _breadcrumbs.html, whose required key is crumbs, so the breadcrumb
# region rendered empty. Every OTHER test above only checks structural
# completeness (a doctype, no leaked "{{", a styled class): none of them ever
# looks at whether a SPECIFIC fixture value made it into the HTML, so an
# include-kwarg mismatch like #232's renders a complete, validly structured,
# silently WRONG page and nothing here would have failed.
#
# The fix is a literal-text contract, not a per-example hand-list (which is
# exactly the kind of assertion that goes stale the day someone adds a new
# example and forgets to add its check alongside it). _EXAMPLE_CONTEXTS and
# _SECTION_CONTEXTS already carry the fixture data; the DESIGN here is to walk
# each fixture dict and, for a fixed set of key names that every consuming
# component renders VERBATIM as visible text (see _LITERAL_TEXT_KEYS below),
# assert the string on that key reaches the rendered HTML. That is derived
# from the context data itself, so a new example needs no new assertion here:
# it is covered the moment its fixture uses one of these key names, exactly
# the shape that would have caught #232 (breadcrumb_items' "label" values).
#
# This intentionally does NOT try to assert on every string in a fixture.
# Several keys are real but non-literal: an enum consumed as a class suffix or
# an aria state (status, variant, trend), an icon registry name (icon) that
# renders as an SVG reference rather than text, or a sort/lookup key
# (sort_key, key, id). Asserting those "appear" would either be trivially true
# (icon names collide with real copy) or actively wrong (status values like
# "current" never appear as visible text at all), so they are left out on
# purpose rather than swept in via a blanket string walk.
_LITERAL_TEXT_KEYS = frozenset(
    {
        "label",
        "heading",
        "lede",
        "body",
        "title",
        "description",
        "message",
        "question",
        "answer",
        "author",
        "role",
        "quote",
        "name",
        "value",
        "summary",
        "meta",
        "tag",
        "eyebrow",
        "action_label",
        "cta_label",
        "primary_cta_label",
        "secondary_cta_label",
        "trend_label",
        "badge",
    }
)

# Fixture values that are real literal-text keys by name but do not survive
# byte-for-byte, or that the consuming template legitimately never renders.
# Each entry names the example and the exact fixture values that are exempt,
# with the reason, so a new mismatch cannot hide behind a growing allowlist
# without a citation.
#
# sections/listing/*.html share ONE fixture, `_SECTION_ENTRIES` (deliberately:
# test_examples.py's own module comment above documents that the three
# listing variants share the ENTRY CONTRACT, not a grid), but each variant's
# own "WHAT YOUR VIEW MUST SUPPLY" header comment names a narrower subset of
# that shape than the fixture as a whole carries. compact-table.html renders
# only title/category/updated (no tag, no summary, by its own header
# comment); media-list.html renders title/summary/meta/image/image_alt (no
# tag). Their "missing" tag/summary values are that documented, deliberate
# narrowing, not a dropped include kwarg, so they are exempted here rather
# than in a wider `_LITERAL_TEXT_KEYS` change that would reintroduce false
# negatives on tags/summaries that genuinely do need to render elsewhere.
_LITERAL_TEXT_EXEMPTIONS: dict[str, set[str]] = {
    "sections/listing/compact-table.html": {entry["tag"] for entry in _SECTION_ENTRIES}
    | {entry["summary"] for entry in _SECTION_ENTRIES},
    "sections/listing/media-list.html": {entry["tag"] for entry in _SECTION_ENTRIES},
}


def _iter_literal_text_values(value: object, *, under_literal_key: bool) -> list[str]:
    """Every string this fixture tree carries under a `_LITERAL_TEXT_KEYS` key.

    Recurses through dicts and lists/tuples so a nested shape (breadcrumbs'
    list of {label, url} dicts, a table's list of {label, value} rows, a
    pricing tier's list of feature strings) is covered without each example
    hand-listing its own nested keys. A bare string is only collected when it
    is reached while ``under_literal_key`` is True, i.e. it sits directly on,
    or inside a list directly on, one of `_LITERAL_TEXT_KEYS`.
    """
    found: list[str] = []
    if isinstance(value, dict):
        for key, child in value.items():
            found.extend(_iter_literal_text_values(child, under_literal_key=key in _LITERAL_TEXT_KEYS))
    elif isinstance(value, (list, tuple)):
        for item in value:
            found.extend(_iter_literal_text_values(item, under_literal_key=under_literal_key))
    elif isinstance(value, str) and under_literal_key and len(value.strip()) >= 4:
        # A short or blank string (e.g. a one-word status-like label) is too
        # likely to appear in the rendered HTML by coincidence (whitespace,
        # markup fragments) to be useful signal either way.
        found.append(value)
    return found


def _expected_literal_strings(context: dict[str, object]) -> set[str]:
    found: set[str] = set()
    for value in context.values():
        found.update(_iter_literal_text_values(value, under_literal_key=False))
    return found


def _missing_literal_strings(expected: set[str], html: str) -> list[str]:
    """Which of ``expected`` never reached ``html``.

    Django autoescapes ``{{ value }}`` by default, so a value carrying an
    apostrophe or ampersand (several examples' fixture copy does) reaches the
    HTML as its escaped form, not byte-for-byte. A value counts as present if
    either the raw or the HTML-escaped spelling appears, which is the correct
    reading of "survived the render" for ordinary (non `|safe`) template
    variables.
    """
    return sorted(value for value in expected if value not in html and django_escape(value) not in html)


@pytest.mark.parametrize("name", sorted(_EXAMPLE_CONTEXTS))
def test_every_fixture_literal_survives_into_the_example_render(name: str) -> None:
    """Derived regression coverage for #232's defect class.

    For every string the fixture carries under a key a component is documented
    to render verbatim (see `_LITERAL_TEXT_KEYS`), assert it actually reaches
    the rendered HTML. An include-kwarg mismatch (the component binds a
    different name than the example passes) means the value is dropped
    silently, exactly as `crumbs`/`items` was: the page still renders a
    complete, validly structured document, and only a check like this one
    notices the content never arrived.

    KNOWN LIMITATION: this searches the WHOLE rendered page, not the specific
    region the fixture value is meant to reach, so a value duplicated
    elsewhere on the page can mask a dropped kwarg for that one value. In
    `app/detail.html`, `"INV-2417"` is both a breadcrumb fixture value AND
    appears independently in the page title, page header and button hrefs
    (`{% block page_title %}Invoice INV-2417 - Northwind{% endblock %}` and
    similar); a regression that dropped ONLY the breadcrumb's `"INV-2417"`
    crumb would still pass this test, because the string is present anyway
    from those other, unrelated places. The #232 defect itself is still
    caught here because the breadcrumb fixture's OTHER label, `"Invoices"`,
    is distinctive: it appears nowhere else on the page, so its absence is
    real signal. Scoping each assertion to the component's own rendered
    region (rather than the full page) would close this gap; not done here
    because no shipped fixture today has a genuine collision on its only
    distinctive value, so the current whole-page check is the simpler check
    that still catches every real case in the shipped tree.
    """
    context = _EXAMPLE_CONTEXTS[name]
    expected = _expected_literal_strings(context) - _LITERAL_TEXT_EXEMPTIONS.get(name, set())
    if not expected:
        pytest.skip(f"{name}'s fixture carries no literal-text values to check")

    template = _example_engine().get_template(name)
    html = template.render(Context(context))

    missing = _missing_literal_strings(expected, html)
    assert not missing, (
        f"{name} rendered without these fixture values reaching the HTML "
        f"(an include-kwarg mismatch silently drops the value, #232): {missing}"
    )


@pytest.mark.parametrize("name", sorted(_SECTION_CONTEXTS))
def test_every_fixture_literal_survives_into_the_section_render(name: str) -> None:
    """The section-fixture counterpart of the example check above.

    Only sections whose context genuinely carries list-shaped data
    (`_SECTION_FEATURES`, `_SECTION_ENTRIES`, `_SECTION_TIERS`, `_SECTION_STATS`)
    have anything to check; the rest render from an empty context and are
    skipped rather than asserting on nothing.

    Carries the same whole-page-search limitation as the example-level check
    above (see that docstring's `"INV-2417"` example): a fixture value
    duplicated elsewhere on the same rendered page can mask a dropped kwarg
    for that one value specifically.
    """
    context = _SECTION_CONTEXTS[name]
    expected = _expected_literal_strings(context) - _LITERAL_TEXT_EXEMPTIONS.get(name, set())
    if not expected:
        pytest.skip(f"{name}'s fixture carries no literal-text values to check")

    html = _example_engine().get_template(name).render(Context(context))

    missing = _missing_literal_strings(expected, html)
    assert not missing, (
        f"{name} rendered without these fixture values reaching the HTML "
        f"(an include-kwarg mismatch silently drops the value, #232): {missing}"
    )


def test_the_docs_home_empty_state_replaces_the_start_here_cards() -> None:
    """docs/home.html's one real branch, rendered both ways.

    The archetype contract (docs/INTERFACE-SYSTEM.md) requires an empty state,
    and a docs site whose shell ships before its content is the day-one case.
    The fixture context renders the True branch, so nothing else in this suite
    ever exercises the False one: without this test the empty branch could
    reference an unregistered icon or a renamed component kwarg and stay green
    for ever.

    Asserts the DISCRIMINATOR, not mere presence: the start-here cards and the
    empty state must swap, so a template that rendered both (or neither) fails
    rather than passing on a substring that appears in each.
    """
    template = _example_engine().get_template("docs/home.html")
    base = dict(_EXAMPLE_CONTEXTS["docs/home.html"])

    populated = template.render(Context({**base, "has_published_docs": True}))
    empty = template.render(Context({**base, "has_published_docs": False}))

    assert "bw-card--interactive" in populated, "the populated branch lost its start-here cards"
    assert "bw-empty-state" not in populated, "the populated branch also rendered the empty state"

    assert "bw-empty-state" in empty, "the empty branch rendered no empty state"
    assert "bw-card--interactive" not in empty, "the empty branch also rendered the start-here cards"

    # The empty branch still orients: search and the rail are not part of the
    # swap, since a site with no published pages still has a search box that
    # legitimately returns nothing.
    assert 'role="search"' in empty, "the empty branch dropped search"


def test_the_docs_api_reference_empty_and_error_states_replace_the_body() -> None:
    """docs/api-reference.html's three reference_state branches.

    The archetype contract requires empty and error states. The fixture context
    renders ready only, so without this test the empty and error branches could
    reference a renamed component and stay green for ever.

    Asserts the DISCRIMINATOR for each branch: ready shows the signature and
    code panels; empty swaps to _empty_state; error swaps to bw_alert danger.
    A template that rendered two branches at once fails rather than passing on
    a shared substring.
    """
    template = _example_engine().get_template("docs/api-reference.html")
    base = dict(_EXAMPLE_CONTEXTS["docs/api-reference.html"])

    ready = template.render(Context({**base, "reference_state": "ready"}))
    empty = template.render(Context({**base, "reference_state": "empty"}))
    error = template.render(Context({**base, "reference_state": "error"}))

    assert "bw-badge" in ready and "/v3/invoices/{id}" in ready, "the ready branch lost its signature"
    assert "bw-code" in ready, "the ready branch lost its request/response code panels"
    assert "bw-empty-state" not in ready, "the ready branch also rendered the empty state"
    assert 'role="alert"' not in ready, "the ready branch also rendered the error alert"

    assert "bw-empty-state" in empty, "the empty branch rendered no empty state"
    assert "bw-badge" not in empty, "the empty branch also rendered the signature badge"
    assert "bw-code" not in empty, "the empty branch also rendered code panels"
    assert 'role="alert"' not in empty, "the empty branch also rendered the error alert"

    assert 'role="alert"' in error, "the error branch rendered no alert"
    assert "bw-empty-state" not in error, "the error branch also rendered the empty state"
    assert "bw-code" not in error, "the error branch also rendered code panels"

    # Empty and error still keep docs chrome: search and breadcrumbs stay.
    for html, label in ((empty, "empty"), (error, "error")):
        assert 'role="search"' in html, f"the {label} branch dropped search"
        assert "bw-breadcrumbs" in html, f"the {label} branch dropped breadcrumbs"


def test_the_docs_toc_empty_and_error_states_replace_the_body() -> None:
    """docs/toc.html's three toc_state branches.

    Same discriminator pattern as the API reference: ready shows the outline;
    empty and error swap the body without dropping docs chrome.
    """
    template = _example_engine().get_template("docs/toc.html")
    base = dict(_EXAMPLE_CONTEXTS["docs/toc.html"])

    ready = template.render(Context({**base, "toc_state": "ready"}))
    empty = template.render(Context({**base, "toc_state": "empty"}))
    error = template.render(Context({**base, "toc_state": "error"}))

    assert "Working with invoices" in ready, "the ready branch lost its outline links"
    assert "bw-empty-state" not in ready, "the ready branch also rendered the empty state"
    assert 'role="alert"' not in ready, "the ready branch also rendered the error alert"

    assert "bw-empty-state" in empty, "the empty branch rendered no empty state"
    assert "Working with invoices" not in empty, "the empty branch also rendered the outline"
    assert 'role="alert"' not in empty, "the empty branch also rendered the error alert"

    assert 'role="alert"' in error, "the error branch rendered no alert"
    assert "bw-empty-state" not in error, "the error branch also rendered the empty state"
    assert "Working with invoices" not in error, "the error branch also rendered the outline"

    for html, label in ((empty, "empty"), (error, "error")):
        assert 'role="search"' in html, f"the {label} branch dropped search"
        assert "bw-breadcrumbs" in html, f"the {label} branch dropped breadcrumbs"


def test_the_docs_navigation_empty_and_error_states_replace_the_body() -> None:
    """docs/navigation.html's three navigation_state branches."""
    template = _example_engine().get_template("docs/navigation.html")
    base = dict(_EXAMPLE_CONTEXTS["docs/navigation.html"])

    ready = template.render(Context({**base, "navigation_state": "ready"}))
    empty = template.render(Context({**base, "navigation_state": "empty"}))
    error = template.render(Context({**base, "navigation_state": "error"}))

    assert "bw-nav__list--horizontal" in ready, "the ready branch lost its horizontal section switcher"
    assert "bw-card--interactive" in ready, "the ready branch lost its section cards"
    assert "bw-empty-state" not in ready
    assert 'role="alert"' not in ready

    assert "bw-empty-state" in empty
    assert "bw-nav__list--horizontal" not in empty, "the empty branch still rendered the section switcher"
    assert "bw-card--interactive" not in empty
    assert 'role="alert"' not in empty

    assert 'role="alert"' in error
    assert "bw-empty-state" not in error
    assert "bw-nav__list--horizontal" not in error
    assert "bw-card--interactive" not in error

    for html, label in ((empty, "empty"), (error, "error")):
        assert 'role="search"' in html, f"the {label} branch dropped search"
        assert "bw-breadcrumbs" in html, f"the {label} branch dropped breadcrumbs"


def test_the_docs_search_results_states_are_mutually_exclusive() -> None:
    """docs/search-results.html distinguishes empty_query, empty_results, error and ready."""
    template = _example_engine().get_template("docs/search-results.html")
    base = dict(_EXAMPLE_CONTEXTS["docs/search-results.html"])

    ready = template.render(Context({**base, "results_state": "ready"}))
    empty_query = template.render(Context({**base, "results_state": "empty_query", "query": "", "results": ()}))
    empty_results = template.render(
        Context({**base, "results_state": "empty_results", "query": "xyzzy", "results": ()})
    )
    error = template.render(Context({**base, "results_state": "error", "results": ()}))

    assert "bw-card--interactive" in ready
    assert "Setting up and verifying webhooks" in ready
    assert "bw-empty-state" not in ready
    assert 'role="alert"' not in ready

    assert "No query yet" in empty_query
    assert "bw-card--interactive" not in empty_query
    assert "No results" not in empty_query

    assert "No results" in empty_results
    assert "No query yet" not in empty_results
    assert "bw-card--interactive" not in empty_results

    assert 'role="alert"' in error
    assert "bw-card--interactive" not in error
    assert "bw-empty-state" not in error

    for html, label in (
        (empty_query, "empty_query"),
        (empty_results, "empty_results"),
        (error, "error"),
    ):
        assert 'role="search"' in html, f"the {label} branch dropped search"
        assert "bw-breadcrumbs" in html, f"the {label} branch dropped breadcrumbs"


def test_the_docs_versioned_content_states_are_mutually_exclusive() -> None:
    """docs/versioned-content.html: ready, outdated, empty, error (#414)."""
    template = _example_engine().get_template("docs/versioned-content.html")
    base = dict(_EXAMPLE_CONTEXTS["docs/versioned-content.html"])

    ready = template.render(Context({**base, "version_state": "ready"}))
    outdated = template.render(Context({**base, "version_state": "outdated", "current_version": "3.30.0"}))
    empty = template.render(Context({**base, "version_state": "empty", "versions": ()}))
    error = template.render(Context({**base, "version_state": "error", "versions": ()}))

    assert "bw-version-switch" in ready
    assert "Since 3.2.0" in ready
    assert "Deprecated" in ready
    assert "Out of date" not in ready
    assert "bw-empty-state" not in ready
    assert 'role="alert"' not in ready

    assert "bw-version-switch" in outdated
    assert "Out of date" in outdated
    assert "View the latest version" in outdated
    assert 'role="alert"' in outdated
    assert "bw-empty-state" not in outdated

    assert "No versions published yet" in empty
    assert "bw-version-switch" not in empty
    assert "Since 3.2.0" not in empty

    assert "Versions unavailable" in error
    assert 'role="alert"' in error
    assert "bw-version-switch" not in error
    assert "bw-empty-state" not in error

    for html, label in ((empty, "empty"), (error, "error")):
        assert 'role="search"' in html, f"the {label} branch dropped search"
        assert "bw-breadcrumbs" in html, f"the {label} branch dropped breadcrumbs"


def test_the_editorial_article_empty_and_error_states_replace_the_body() -> None:
    """editorial/article.html's three article_state branches.

    Same discriminator pattern as the later docs archetypes: ready shows
    byline and prose; empty and error swap the body without dropping chrome.
    """
    template = _example_engine().get_template("editorial/article.html")
    base = dict(_EXAMPLE_CONTEXTS["editorial/article.html"])

    ready = template.render(Context({**base, "article_state": "ready"}))
    empty = template.render(Context({**base, "article_state": "empty"}))
    error = template.render(Context({**base, "article_state": "error"}))

    assert "Why we moved reminder thresholds" in ready
    assert "bw-article-meta" in ready
    assert "bw-avatar" in ready
    assert "bw-prose" in ready
    assert "bw-docs-toc" in ready
    assert "bw-empty-state" not in ready
    assert 'role="alert"' not in ready
    assert "In this article" in ready

    assert "bw-empty-state" in empty
    assert "bw-prose" not in empty
    assert "bw-docs-toc" not in empty
    assert 'role="alert"' not in empty

    assert 'role="alert"' in error
    assert "bw-empty-state" not in error
    assert "bw-prose" not in error
    assert "bw-docs-toc" not in error

    for html, label in ((empty, "empty"), (error, "error")):
        assert 'role="search"' in html, f"the {label} branch dropped search"
        assert "bw-breadcrumbs" in html, f"the {label} branch dropped breadcrumbs"


def test_the_editorial_author_empty_and_error_states_replace_the_body() -> None:
    """editorial/author.html's three author_state branches.

    Ready shows profile + article cards; empty keeps the profile and swaps
    the list for an empty state; error drops the invented profile for an
    alert without dropping chrome.
    """
    template = _example_engine().get_template("editorial/author.html")
    base = dict(_EXAMPLE_CONTEXTS["editorial/author.html"])

    ready = template.render(Context({**base, "author_state": "ready"}))
    empty = template.render(Context({**base, "author_state": "empty", "articles": ()}))
    error = template.render(Context({**base, "author_state": "error"}))

    assert "Amira Okonkwo" in ready
    assert "bw-avatar" in ready
    assert "bw-card" in ready
    assert "Why we moved reminder thresholds" in ready
    assert "bw-empty-state" not in ready
    assert 'role="alert"' not in ready
    assert "Also writing" in ready

    assert "Amira Okonkwo" in empty
    assert "bw-avatar" in empty
    assert "bw-empty-state" in empty
    assert "bw-card" not in empty
    assert 'role="alert"' not in empty

    assert 'role="alert"' in error
    assert "bw-empty-state" not in error
    assert "bw-card" not in error
    assert "bw-avatar" not in error

    for html, label in ((empty, "empty"), (error, "error")):
        assert 'role="search"' in html, f"the {label} branch dropped search"
        assert "bw-breadcrumbs" in html, f"the {label} branch dropped breadcrumbs"


def test_the_editorial_category_empty_and_error_states_replace_the_body() -> None:
    """editorial/category.html's three category_state branches.

    Ready shows badge + article cards; empty keeps the category header and
    swaps the list for an empty state; error drops the invented listing.
    """
    template = _example_engine().get_template("editorial/category.html")
    base = dict(_EXAMPLE_CONTEXTS["editorial/category.html"])

    ready = template.render(Context({**base, "category_state": "ready"}))
    empty = template.render(Context({**base, "category_state": "empty", "articles": ()}))
    error = template.render(Context({**base, "category_state": "error"}))

    assert "Operations" in ready
    assert "bw-badge" in ready
    assert "bw-card" in ready
    assert "Why we moved reminder thresholds" in ready
    assert "bw-empty-state" not in ready
    assert 'role="alert"' not in ready
    assert "Other categories" in ready

    assert "Operations" in empty
    assert "bw-badge" in empty
    assert "bw-empty-state" in empty
    assert "bw-card" not in empty
    assert 'role="alert"' not in empty

    assert 'role="alert"' in error
    assert "bw-empty-state" not in error
    assert "bw-card" not in error
    assert "bw-badge" not in error

    for html, label in ((empty, "empty"), (error, "error")):
        assert 'role="search"' in html, f"the {label} branch dropped search"
        assert "bw-breadcrumbs" in html, f"the {label} branch dropped breadcrumbs"


def test_the_editorial_archive_empty_and_error_states_replace_the_body() -> None:
    """editorial/archive.html's three archive_state branches.

    Ready shows month bands and cards; empty and error swap the body
    without dropping chrome.
    """
    template = _example_engine().get_template("editorial/archive.html")
    base = dict(_EXAMPLE_CONTEXTS["editorial/archive.html"])

    ready = template.render(Context({**base, "archive_state": "ready"}))
    empty = template.render(Context({**base, "archive_state": "empty", "months": ()}))
    error = template.render(Context({**base, "archive_state": "error"}))

    assert "August 2026" in ready
    assert "bw-card" in ready
    assert "Why we moved reminder thresholds" in ready
    assert "bw-empty-state" not in ready
    assert 'role="alert"' not in ready
    assert "Jump by year" in ready

    assert "bw-empty-state" in empty
    assert "bw-card" not in empty
    assert 'role="alert"' not in empty

    assert 'role="alert"' in error
    assert "bw-empty-state" not in error
    assert "bw-card" not in error

    for html, label in ((empty, "empty"), (error, "error")):
        assert 'role="search"' in html, f"the {label} branch dropped search"
        assert "bw-breadcrumbs" in html, f"the {label} branch dropped breadcrumbs"


def test_the_editorial_series_empty_and_error_states_replace_the_body() -> None:
    """editorial/series.html's three series_state branches."""
    template = _example_engine().get_template("editorial/series.html")
    base = dict(_EXAMPLE_CONTEXTS["editorial/series.html"])

    ready = template.render(Context({**base, "series_state": "ready"}))
    empty = template.render(Context({**base, "series_state": "empty", "parts": ()}))
    error = template.render(Context({**base, "series_state": "error"}))

    assert "Reminder thresholds" in ready
    assert "bw-card" in ready
    assert "Part 1:" in ready
    assert "Upcoming" in ready
    assert "bw-empty-state" not in ready
    assert 'role="alert"' not in ready
    assert "In this series" in ready

    assert "Reminder thresholds" in empty
    assert "bw-empty-state" in empty
    assert "bw-card" not in empty
    assert 'role="alert"' not in empty

    assert 'role="alert"' in error
    assert "bw-empty-state" not in error
    assert "bw-card" not in error

    for html, label in ((empty, "empty"), (error, "error")):
        assert 'role="search"' in html, f"the {label} branch dropped search"
        assert "bw-breadcrumbs" in html, f"the {label} branch dropped breadcrumbs"


def test_the_editorial_related_empty_and_error_states_replace_the_body() -> None:
    """editorial/related.html's three related_state branches."""
    template = _example_engine().get_template("editorial/related.html")
    base = dict(_EXAMPLE_CONTEXTS["editorial/related.html"])

    ready = template.render(Context({**base, "related_state": "ready"}))
    empty = template.render(Context({**base, "related_state": "empty", "groups": ()}))
    error = template.render(Context({**base, "related_state": "error"}))

    assert "Related reading" in ready
    assert "More in Operations" in ready
    assert "bw-card" in ready
    assert "bw-empty-state" not in ready
    assert 'role="alert"' not in ready
    assert "Related groups" in ready

    assert "bw-empty-state" in empty
    assert "bw-card" not in empty
    assert 'role="alert"' not in empty

    assert 'role="alert"' in error
    assert "bw-empty-state" not in error
    assert "bw-card" not in error

    for html, label in ((empty, "empty"), (error, "error")):
        assert 'role="search"' in html, f"the {label} branch dropped search"
        assert "bw-breadcrumbs" in html, f"the {label} branch dropped breadcrumbs"


def test_the_editorial_reading_progress_empty_and_error_states_replace_the_body() -> None:
    """editorial/reading-progress.html's three progress_state branches."""
    template = _example_engine().get_template("editorial/reading-progress.html")
    base = dict(_EXAMPLE_CONTEXTS["editorial/reading-progress.html"])

    ready = template.render(Context({**base, "progress_state": "ready"}))
    empty = template.render(Context({**base, "progress_state": "empty"}))
    error = template.render(Context({**base, "progress_state": "error"}))

    assert "data-bw-reading-progress" in ready
    assert "bw-progress" in ready
    assert 'aria-hidden="true"' in ready
    assert "bw-prose" in ready
    assert "bw-empty-state" not in ready
    assert 'role="alert"' not in ready
    assert "On this page" in ready

    assert "bw-empty-state" in empty
    assert "bw-progress" not in empty
    assert "bw-prose" not in empty
    assert 'role="alert"' not in empty

    assert 'role="alert"' in error
    assert "bw-empty-state" not in error
    assert "bw-progress" not in error
    assert "bw-prose" not in error

    for html, label in ((empty, "empty"), (error, "error")):
        assert 'role="search"' in html, f"the {label} branch dropped search"
        assert "bw-breadcrumbs" in html, f"the {label} branch dropped breadcrumbs"


def test_the_editorial_reading_progress_composes_progress_not_a_new_primitive() -> None:
    """#421 / #260: scroll glue updates --bw-progress-value on _progress.html."""
    template = _example_engine().get_template("editorial/reading-progress.html")
    html = template.render(Context(_EXAMPLE_CONTEXTS["editorial/reading-progress.html"]))

    assert 'include "brickwork/components/_progress.html"' not in html
    assert "bw-progress__fill" in html
    assert "--bw-progress-value" in html
    assert "data-bw-reading-progress-article" in html
    assert "setProperty" in html
    assert "aria-hidden" in html


def test_the_ops_data_empty_error_states_are_mutually_exclusive() -> None:
    """ops/data-empty-error.html's four data_state branches (#407).

    Ready shows stats and the job table; empty swaps to _empty_state; error
    swaps to bw_alert danger; loading keeps the filter and shows the table
    skeleton. Empty and error keep app chrome (nav + page header).

    Do not use role="alert" as the error discriminator: the filter bar's
    field-error containers also carry that role even when empty.
    """
    template = _example_engine().get_template("ops/data-empty-error.html")
    base = dict(_EXAMPLE_CONTEXTS["ops/data-empty-error.html"])

    ready = template.render(Context({**base, "data_state": "ready"}))
    empty = template.render(Context({**base, "data_state": "empty", "export_rows": ()}))
    error = template.render(Context({**base, "data_state": "error", "export_rows": ()}))
    loading = template.render(Context({**base, "data_state": "loading", "export_rows": ()}))

    assert "bw-stat-grid" in ready
    assert "bw-data-table" in ready
    assert "Nightly stock" in ready
    assert "bw-empty-state" not in ready
    assert "bw-alert--danger" not in ready
    assert "bw-data-table__skeleton" not in ready

    assert "bw-empty-state" in empty
    assert "No export jobs yet" in empty
    assert "bw-stat-grid" not in empty
    assert "bw-data-table" not in empty
    assert "bw-alert--danger" not in empty

    assert "bw-alert--danger" in error
    assert "Could not load export jobs" in error
    assert "bw-empty-state" not in error
    assert "bw-stat-grid" not in error
    assert "bw-data-table" not in error

    assert "bw-data-table__skeleton" in loading
    assert "bw-filter-bar" in loading
    assert "bw-stat-grid" not in loading
    assert "bw-empty-state" not in loading
    assert "bw-alert--danger" not in loading

    for html, label in ((empty, "empty"), (error, "error"), (loading, "loading")):
        assert "bw-nav" in html, f"the {label} branch dropped sidebar nav"
        assert "Export jobs" in html, f"the {label} branch dropped the page header"


def test_the_app_search_states_are_mutually_exclusive() -> None:
    """app/search.html distinguishes empty_query, empty_results, error, loading and ready (#404)."""
    template = _example_engine().get_template("app/search.html")
    base = dict(_EXAMPLE_CONTEXTS["app/search.html"])

    ready = template.render(Context({**base, "results_state": "ready"}))
    empty_query = template.render(Context({**base, "results_state": "empty_query", "query": "", "results": ()}))
    empty_results = template.render(
        Context({**base, "results_state": "empty_results", "query": "xyzzy", "results": ()})
    )
    error = template.render(Context({**base, "results_state": "error", "results": ()}))
    loading = template.render(Context({**base, "results_state": "loading", "results": ()}))

    assert "bw-card--interactive" in ready
    assert "Invoice INV-2417" in ready
    assert "bw-empty-state" not in ready
    assert 'role="alert"' not in ready
    assert 'aria-busy="true"' not in ready

    assert "No query yet" in empty_query
    assert "bw-card--interactive" not in empty_query
    assert "No results" not in empty_query

    assert "No results" in empty_results
    assert "No query yet" not in empty_results
    assert "bw-card--interactive" not in empty_results

    assert 'role="alert"' in error
    assert "bw-card--interactive" not in error
    assert "bw-empty-state" not in error

    assert 'aria-busy="true"' in loading
    assert "bw-skeleton" in loading
    assert "bw-card--interactive" not in loading
    assert "bw-empty-state" not in loading
    assert 'role="alert"' not in loading

    for html, label in (
        (ready, "ready"),
        (empty_query, "empty_query"),
        (empty_results, "empty_results"),
        (error, "error"),
        (loading, "loading"),
    ):
        assert 'role="search"' in html, f"the {label} branch dropped topbar search"


def test_the_app_activity_states_are_mutually_exclusive() -> None:
    """app/activity.html distinguishes ready, empty, error and loading (#405)."""
    template = _example_engine().get_template("app/activity.html")
    base = dict(_EXAMPLE_CONTEXTS["app/activity.html"])

    ready = template.render(Context({**base, "activity_state": "ready"}))
    empty = template.render(Context({**base, "activity_state": "empty", "events": ()}))
    error = template.render(Context({**base, "activity_state": "error", "events": ()}))
    loading = template.render(Context({**base, "activity_state": "loading", "events": ()}))

    assert "bw-list-item" in ready
    assert "Invoice INV-2422 paid" in ready
    assert "bw-badge" in ready
    assert "Attention needed" in ready
    assert "bw-empty-state" not in ready
    assert 'aria-busy="true"' not in ready

    assert "No activity yet" in empty
    assert "bw-empty-state" in empty
    assert "bw-list-item" not in empty
    assert "Attention needed" not in empty
    assert 'role="alert"' not in empty

    assert 'role="alert"' in error
    assert "Activity unavailable" in error
    assert "bw-list-item" not in error
    assert "bw-empty-state" not in error

    assert 'aria-busy="true"' in loading
    assert "bw-skeleton" in loading
    assert "bw-list-item" not in loading
    assert "bw-empty-state" not in loading


def test_the_marketing_contact_states_cover_form_empty_invalid_loading_error_success() -> None:
    """marketing/contact.html's contact_state branches (#402).

    Ready shows a blank form; invalid mounts field errors; loading mounts a
    busy submit; error keeps the form under a danger alert; success and
    empty replace the form band without dropping marketing chrome.
    """
    template = _example_engine().get_template("marketing/contact.html")
    base = dict(_EXAMPLE_CONTEXTS["marketing/contact.html"])

    ready = template.render(Context({**base, "contact_state": "ready"}))
    invalid = template.render(Context({**base, "contact_state": "invalid", "form": _bound_contact_form()}))
    loading = template.render(Context({**base, "contact_state": "loading"}))
    error = template.render(Context({**base, "contact_state": "error"}))
    success = template.render(Context({**base, "contact_state": "success"}))
    empty = template.render(Context({**base, "contact_state": "empty"}))

    assert 'method="post"' in ready
    assert "How can we help?" in ready
    assert "bw-empty-state" not in ready
    assert "Before you write" in ready

    assert "Check the highlighted fields" in invalid
    assert 'method="post"' in invalid
    assert "errorlist" in invalid or "bw-field__error" in invalid or "error" in invalid.lower()

    assert 'aria-busy="true"' in loading
    assert "Sending" in loading
    assert 'method="post"' in loading

    assert "We could not send that" in error
    assert 'method="post"' in error
    assert "bw-empty-state" not in error

    assert "Message received" in success
    assert "We have your message" in success
    assert 'method="post"' not in success
    assert "bw-empty-state" not in success

    assert "bw-empty-state" in empty
    assert 'method="post"' not in empty
    assert "Contact closed until Monday" in empty

    for html, label in ((ready, "ready"), (success, "success"), (empty, "empty")):
        assert "bw-site-header" in html, f"the {label} branch dropped marketing chrome"
        assert "bw-site-footer" in html, f"the {label} branch dropped the footer"


def test_the_marketing_conversion_states_cover_lead_capture_and_confirmation() -> None:
    """marketing/conversion.html's conversion_state branches (#403).

    Ready is mid-flow lead capture with a stepper; invalid and error keep
    the form; loading mounts a busy continue; success is the confirmation
    status after the last step.
    """
    template = _example_engine().get_template("marketing/conversion.html")
    base = dict(_EXAMPLE_CONTEXTS["marketing/conversion.html"])

    ready = template.render(Context({**base, "conversion_state": "ready"}))
    invalid = template.render(Context({**base, "conversion_state": "invalid", "form": _bound_lead_form()}))
    loading = template.render(Context({**base, "conversion_state": "loading"}))
    error = template.render(Context({**base, "conversion_state": "error"}))
    success = template.render(
        Context(
            {
                **base,
                "conversion_state": "success",
                "steps": _CONVERSION_STEPS_DONE,
            }
        )
    )

    assert "bw-stepper" in ready
    assert "About your company" in ready
    assert 'method="post"' in ready
    assert "You are on the calendar" not in ready

    assert "Check the highlighted fields" in invalid
    assert 'method="post"' in invalid

    assert 'aria-busy="true"' in loading
    assert "Saving" in loading

    assert "We could not save that step" in error
    assert 'method="post"' in error

    assert "You are on the calendar" in success
    assert "Demo confirmed" in success
    assert 'method="post"' not in success
    assert "bw-stepper" in success

    for html, label in ((ready, "ready"), (success, "success")):
        assert "bw-site-header" in html, f"the {label} branch dropped marketing chrome"
        assert "bw-site-footer" in html, f"the {label} branch dropped the footer"


def test_the_auth_checkout_empty_and_error_states_replace_the_body() -> None:
    """auth/checkout.html's three checkout_state branches."""
    template = _example_engine().get_template("auth/checkout.html")
    base = dict(_EXAMPLE_CONTEXTS["auth/checkout.html"])

    ready = template.render(Context({**base, "checkout_state": "ready"}))
    empty = template.render(Context({**base, "checkout_state": "empty"}))
    error = template.render(Context({**base, "checkout_state": "error"}))

    assert "Delivery details" in ready
    assert "bw-stepper" in ready
    assert "Order summary" in ready
    assert "bw-data-table" in ready
    assert "bw-empty-state" not in ready

    assert "bw-empty-state" in empty
    assert "bw-stepper" not in empty
    assert 'role="alert"' not in empty

    assert 'role="alert"' in error
    assert "bw-empty-state" not in error
    assert "bw-stepper" not in error


def test_the_auth_confirmation_empty_and_error_states_replace_the_body() -> None:
    """auth/confirmation.html's three confirmation_state branches."""
    template = _example_engine().get_template("auth/confirmation.html")
    base = dict(_EXAMPLE_CONTEXTS["auth/confirmation.html"])

    ready = template.render(Context({**base, "confirmation_state": "ready"}))
    empty = template.render(Context({**base, "confirmation_state": "empty"}))
    error = template.render(Context({**base, "confirmation_state": "error"}))

    assert "Order placed" in ready
    assert "ORD-1042" in ready
    assert "bw-data-table" in ready
    assert "bw-empty-state" not in ready

    assert "bw-empty-state" in empty
    assert "View receipt" not in empty
    assert 'role="alert"' not in empty

    assert 'role="alert"' in error
    assert "bw-empty-state" not in error
    assert "View receipt" not in error


def test_the_auth_enrolment_empty_and_error_states_replace_the_body() -> None:
    """auth/enrolment.html's three enrolment_state branches."""
    template = _example_engine().get_template("auth/enrolment.html")
    base = dict(_EXAMPLE_CONTEXTS["auth/enrolment.html"])

    ready = template.render(Context({**base, "enrolment_state": "ready"}))
    empty = template.render(Context({**base, "enrolment_state": "empty"}))
    error = template.render(Context({**base, "enrolment_state": "error"}))

    assert "Organisation details" in ready
    assert "bw-stepper" in ready
    assert "bw-form" in ready
    assert "bw-empty-state" not in ready

    assert "bw-empty-state" in empty
    assert "bw-stepper" not in empty
    assert 'role="alert"' not in empty

    assert 'role="alert"' in error
    assert "bw-empty-state" not in error
    assert "bw-stepper" not in error


def test_the_auth_receipt_empty_and_error_states_replace_the_body() -> None:
    """auth/receipt.html's three receipt_state branches."""
    template = _example_engine().get_template("auth/receipt.html")
    base = dict(_EXAMPLE_CONTEXTS["auth/receipt.html"])

    ready = template.render(Context({**base, "receipt_state": "ready"}))
    empty = template.render(Context({**base, "receipt_state": "empty"}))
    error = template.render(Context({**base, "receipt_state": "error"}))

    assert "Receipt ORD-1042" in ready
    assert "Paid" in ready
    assert "bw-data-table" in ready
    assert "bw-empty-state" not in ready
    assert 'role="alert"' not in ready

    assert "bw-empty-state" in empty
    assert "Download PDF" not in empty
    assert 'role="alert"' not in empty

    assert 'role="alert"' in error
    assert "bw-empty-state" not in error
    assert "Download PDF" not in error


def test_the_auth_review_empty_and_error_states_replace_the_body() -> None:
    """auth/review.html's three review_state branches."""
    template = _example_engine().get_template("auth/review.html")
    base = dict(_EXAMPLE_CONTEXTS["auth/review.html"])

    ready = template.render(Context({**base, "review_state": "ready"}))
    empty = template.render(Context({**base, "review_state": "empty"}))
    error = template.render(Context({**base, "review_state": "error"}))

    assert "Review and submit" in ready
    assert "Place order" in ready
    assert "bw-data-table" in ready
    assert "bw-empty-state" not in ready

    assert "bw-empty-state" in empty
    assert "Place order" not in empty
    assert 'role="alert"' not in empty

    assert 'role="alert"' in error
    assert "bw-empty-state" not in error
    assert "Place order" not in error


def test_the_auth_status_tracking_empty_and_error_states_replace_the_body() -> None:
    """auth/status-tracking.html's three tracking_state branches."""
    template = _example_engine().get_template("auth/status-tracking.html")
    base = dict(_EXAMPLE_CONTEXTS["auth/status-tracking.html"])

    ready = template.render(Context({**base, "tracking_state": "ready"}))
    empty = template.render(Context({**base, "tracking_state": "empty"}))
    error = template.render(Context({**base, "tracking_state": "error"}))

    assert "Order ORD-1042" in ready
    assert "bw-stepper" in ready
    assert "Timeline" in ready
    assert "bw-data-table" in ready
    assert "bw-empty-state" not in ready
    assert 'role="alert"' not in ready

    assert "bw-empty-state" in empty
    assert "bw-stepper" not in empty
    assert 'role="alert"' not in empty

    assert 'role="alert"' in error
    assert "bw-empty-state" not in error
    assert "bw-stepper" not in error

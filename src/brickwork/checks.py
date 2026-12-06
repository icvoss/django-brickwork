"""Django system checks for brickwork wiring (brickwork#101).

The number-one documented support trap (INTEGRATION.md section 3, brickwork#22)
was a silent failure: with "brickwork" in INSTALLED_APPS but
``brickwork.context_processors.theme`` missing from every DjangoTemplates
backend, the shell renders unstyled with no signal at all, and hand-mapping the
theme service's differently-named keys fails just as silently. That sat oddly
against the package's otherwise fail-fast philosophy (validate_nav_config at
import, bw_icon's exactly-one-of enforcement, unknown variants raising).

``check_theme_context_processor`` converts that rendering mystery into a named
startup message. It is registered from ``BrickworkConfig.ready()`` (apps.py),
the hook reserved for the check subsystem since Phase 0.

Why a Warning, not an Error: a consumer that uses only the component or
marketing layers (never a shell) is a legitimate install with no need for the
processor, and an Error would hard-fail its management commands. A deliberate
non-shell consumer silences the check the standard way::

    SILENCED_SYSTEM_CHECKS = ["brickwork.W001"]
"""

from __future__ import annotations

import logging

from django.conf import settings
from django.core.checks import Error, Tags, Warning, register

THEME_CONTEXT_PROCESSOR = "brickwork.context_processors.theme"

_DJANGO_TEMPLATES_BACKEND = "django.template.backends.django.DjangoTemplates"


def check_theme_context_processor(app_configs, **kwargs) -> list[Warning]:
    """Warn when no DjangoTemplates backend lists the brickwork theme processor.

    Passes as soon as ANY configured DjangoTemplates backend carries
    ``brickwork.context_processors.theme`` in its context_processors; a project
    with a second (e.g. Jinja2) backend is not penalised for the extra backend.
    """
    for config in settings.TEMPLATES:
        if config.get("BACKEND") != _DJANGO_TEMPLATES_BACKEND:
            continue
        # settings.TEMPLATES is typed as list[dict[str, object]] (django-stubs has
        # no narrower shape for it, since a project's TEMPLATES entry can carry
        # arbitrary backend-specific OPTIONS); "OPTIONS" is itself an
        # object-typed value here, so it is narrowed explicitly rather than
        # chaining .get() straight through, which mypy cannot check on "object".
        options = config.get("OPTIONS", {})
        processors = options.get("context_processors", []) if isinstance(options, dict) else []
        if THEME_CONTEXT_PROCESSOR in processors:
            return []
    return [
        Warning(
            "'brickwork' is installed but no DjangoTemplates backend lists "
            f"'{THEME_CONTEXT_PROCESSOR}' in its context_processors.",
            hint=(
                "The shell reads its bw_* context variables from that processor; "
                "without it the shell renders silently unstyled (the INTEGRATION.md "
                "section 3 sharp edge, brickwork#22). Add "
                f"'{THEME_CONTEXT_PROCESSOR}' to "
                "TEMPLATES[...]['OPTIONS']['context_processors']. If this project "
                "deliberately uses only brickwork's component or marketing layers "
                "and never renders a shell, silence this check with "
                "SILENCED_SYSTEM_CHECKS = ['brickwork.W001']."
            ),
            id="brickwork.W001",
        )
    ]


E001_ID = "brickwork.E001"
_PACKAGE_LOGGER_NAME = "brickwork"


def _has_reachable_handler(logger_name: str) -> bool:
    """Return whether a handler is attached anywhere in ``logger_name``'s
    hierarchy that a record from it would actually reach, walking ancestors
    while ``propagate`` is true. ``logging.lastResort`` (the module-level
    fallback that stderr-prints WARNING+ when nothing else is configured) is
    not a configured handler and is ignored, per ADR-101 decision 3: it
    exists precisely to be invisible/unmanaged, not a substitute for a real
    handler the consumer chose.
    """
    logger = logging.getLogger(logger_name)

    current: logging.Logger | None = logger
    while current is not None:
        if any(handler is not logging.lastResort for handler in current.handlers):
            return True
        if not current.propagate:
            return False
        current = current.parent

    return False


@register()
def check_logging_handler_configured(app_configs, **kwargs):  # type: ignore[no-untyped-def]
    """Fail with an Error when no handler reaches the brickwork logger hierarchy (brickwork.E001).

    ADR-101 decision 3 and docs/STANDARDS.md section 15: a package that
    emits through logging ships a boot-time check confirming the
    consumer's LOGGING configuration actually routes it somewhere, and
    it fails as an Error, not a Warning. The failures this package logs
    (navigation warnings from `brickwork.navigation`) rely on this.
    """
    if _has_reachable_handler(_PACKAGE_LOGGER_NAME):
        return []

    logger_names = f"'{_PACKAGE_LOGGER_NAME}'"
    return [
        Error(
            "No logging handler is configured to receive records from the "
            f"{logger_names} logger (or any of its ancestors while "
            "propagate=True), so failures brickwork logs will be invisible.",
            hint=(
                "Add a handler for the 'brickwork' logger (or the root logger, "
                "if it propagates) in your LOGGING setting, e.g. "
                "LOGGING['loggers']['brickwork'] = {'handlers': [...], "
                "'level': 'WARNING', 'propagate': True}."
            ),
            id=E001_ID,
        )
    ]


# --- Site-chrome parent (ADR-130) -------------------------------------------
#
# A project gives every public page one header and footer by owning a file
# named ``brickwork/shell/site.html`` that ``{% extends %}`` the package file
# of the same name (BR-BW-TPL-002). Two ways that goes wrong are silent or
# abrupt, so each gets a check:
#
# * brickwork.E002 (Error): the project's file defines a block the chain
#   depends on. ``shell`` would replace the whole page; overriding
#   ``bw_js_registration_check`` there silences the DEBUG diagnostics for every
#   page. Block names are one namespace across an extends chain, so the
#   override wins silently.
# * brickwork.W002 (Warning): the project's file exists but a loader finds the
#   package's own copy first, so the project's chrome is ignored. A Warning,
#   not an Error, because the page still renders with working package chrome.

E002_ID = "brickwork.E002"
W002_ID = "brickwork.W002"
SITE_TEMPLATE = "brickwork/shell/site.html"
SITE_RESERVED_BLOCKS = ("shell", "bw_js_registration_check")


def _package_site_template_path() -> str:
    import os

    import brickwork

    return os.path.realpath(os.path.join(os.path.dirname(brickwork.__file__), "templates", *SITE_TEMPLATE.split("/")))


def _django_template_engines():  # type: ignore[no-untyped-def]
    from django.template import engines
    from django.template.backends.django import DjangoTemplates

    return [backend for backend in engines.all() if isinstance(backend, DjangoTemplates)]


def _existing_site_sources(engine) -> list[str]:  # type: ignore[no-untyped-def]
    """Every file named SITE_TEMPLATE the engine's loaders would consider, in
    loader order (the order Django searches), keeping only files that exist.
    ``get_template_sources`` is the documented loader API; the cached loader
    delegates it to its child loaders in order."""
    import os

    sources: list[str] = []
    for loader in engine.template_loaders:
        for origin in loader.get_template_sources(SITE_TEMPLATE):
            name = os.path.realpath(str(origin.name))
            if os.path.isfile(name) and name not in sources:
                sources.append(name)
    return sources


def _defined_block_names(template) -> set[str]:  # type: ignore[no-untyped-def]
    """Block names a compiled template defines itself, at any depth.

    ``BlockNode`` and ``NodeList.get_nodes_by_type`` are not documented Django
    API, so CI exercises this on every Django version in its matrix."""
    from django.template.loader_tags import BlockNode

    return {node.name for node in template.nodelist.get_nodes_by_type(BlockNode)}


@register(Tags.templates)
def check_site_template_override(app_configs, **kwargs):  # type: ignore[no-untyped-def]
    """brickwork.E002 and brickwork.W002: a project's ``brickwork/shell/site.html``
    override defines no reserved block, and is the copy Django resolves."""
    import os

    from django.template import TemplateDoesNotExist

    package_path = _package_site_template_path()
    messages = []
    for backend in _django_template_engines():
        engine = backend.engine
        try:
            resolved = engine.get_template(SITE_TEMPLATE)
        except TemplateDoesNotExist:
            continue
        except Exception:  # a broken override raises when a page renders; not this check's job
            continue
        origin = os.path.realpath(str(resolved.origin.name))
        if origin != package_path:
            reserved = sorted(set(SITE_RESERVED_BLOCKS) & _defined_block_names(resolved))
            if reserved:
                messages.append(
                    Error(
                        f"{origin} overrides {SITE_TEMPLATE} and defines the reserved "
                        f"block(s) {', '.join(reserved)}. The site-chrome override fills the "
                        "chrome blocks only; defining these replaces the page or the DEBUG "
                        "diagnostics on every page.",
                        hint=(
                            "Remove those blocks from the override. Fill brand_logo, "
                            "brand_wordmark, site_nav, site_actions, site_footer and "
                            "footer_legal (django-brickwork docs/INTEGRATION.md, ADR-130)."
                        ),
                        obj=origin,
                        id=E002_ID,
                    )
                )
            continue
        later = [path for path in _existing_site_sources(engine) if path != package_path]
        if later:
            messages.append(
                Warning(
                    f"{later[0]} overrides {SITE_TEMPLATE}, but the template loaders find "
                    "the package's own copy first, so the project's site chrome is ignored "
                    "and every layout page renders the package's empty chrome.",
                    hint=(
                        "Put the project's templates directory in DIRS (searched before app "
                        "directories), or list the app that holds the override before "
                        "'brickwork' in INSTALLED_APPS."
                    ),
                    obj=later[0],
                    id=W002_ID,
                )
            )
    return messages

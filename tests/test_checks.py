"""Tests for the brickwork system checks (brickwork#101).

The top documented support trap (#22, INTEGRATION.md section 3) was a silent
failure: brickwork installed but brickwork.context_processors.theme missing
from every DjangoTemplates backend renders the shell unstyled with no signal.
brickwork.W001 names it at startup instead. Every test here overrides TEMPLATES
explicitly so the assertions hold identically under all three settings legs
(default, seams, consumer).
"""

from __future__ import annotations

import pytest
from django.core.checks import Warning, run_checks
from django.core.checks.registry import registry as check_registry
from django.test import override_settings

from brickwork.checks import THEME_CONTEXT_PROCESSOR, check_theme_context_processor

_DJANGO_BACKEND = "django.template.backends.django.DjangoTemplates"
_JINJA_BACKEND = "django.template.backends.jinja2.Jinja2"


def _templates(*backends: dict) -> list[dict]:
    return list(backends)


def _django_backend(processors: list[str] | None = None) -> dict:
    options: dict = {}
    if processors is not None:
        options["context_processors"] = processors
    return {"BACKEND": _DJANGO_BACKEND, "APP_DIRS": True, "DIRS": [], "OPTIONS": options}


def test_missing_processor_returns_w001() -> None:
    with override_settings(TEMPLATES=_templates(_django_backend(["django.template.context_processors.request"]))):
        result = check_theme_context_processor(None)
    assert len(result) == 1
    assert isinstance(result[0], Warning)
    assert result[0].id == "brickwork.W001"
    assert THEME_CONTEXT_PROCESSOR in result[0].msg


def test_present_processor_passes() -> None:
    with override_settings(TEMPLATES=_templates(_django_backend([THEME_CONTEXT_PROCESSOR]))):
        assert check_theme_context_processor(None) == []


def test_backend_without_options_or_processors_returns_w001() -> None:
    # A DjangoTemplates backend with no OPTIONS (or no context_processors key)
    # must not crash the check; it simply cannot list the processor.
    with override_settings(TEMPLATES=_templates(_django_backend())):
        result = check_theme_context_processor(None)
    assert [w.id for w in result] == ["brickwork.W001"]


def test_any_django_backend_listing_the_processor_passes() -> None:
    # Passing on ANY DjangoTemplates backend: a project with a second backend
    # (or a first backend without the processor) is not penalised as long as
    # one carries it.
    with override_settings(
        TEMPLATES=_templates(
            _django_backend(["django.template.context_processors.request"]),
            _django_backend([THEME_CONTEXT_PROCESSOR]),
        )
    ):
        assert check_theme_context_processor(None) == []


def test_non_django_backends_do_not_count() -> None:
    # A Jinja2-only project cannot render brickwork's Django templates at all;
    # the check still warns rather than treating the foreign backend as wiring.
    with override_settings(
        TEMPLATES=_templates({"BACKEND": _JINJA_BACKEND, "APP_DIRS": False, "DIRS": [], "OPTIONS": {}})
    ):
        result = check_theme_context_processor(None)
    assert [w.id for w in result] == ["brickwork.W001"]


def test_check_is_registered_with_django() -> None:
    # BrickworkConfig.ready() must register the check so `manage.py check`
    # actually runs it; a correct check function that never registers is the
    # silent failure all over again.
    assert check_theme_context_processor in check_registry.registered_checks


def test_run_checks_end_to_end_emits_and_clears_w001() -> None:
    # Through Django's own runner, not just the function in isolation.
    # Django 6.1 defaults databases=None to every connection and probes
    # connection.features (JSONField), which needs databases=[] or django_db.
    # Only package configuration checks are asserted, so skip DB probing.
    with override_settings(TEMPLATES=_templates(_django_backend([]))):
        ids = [message.id for message in run_checks(databases=[])]
    assert "brickwork.W001" in ids
    with override_settings(TEMPLATES=_templates(_django_backend([THEME_CONTEXT_PROCESSOR]))):
        ids = [message.id for message in run_checks(databases=[])]
    assert "brickwork.W001" not in ids


# --- brickwork.E002 / brickwork.W002: the site-chrome override (ADR-130) ------
#
# AC-BW-116. Each test writes a project override of brickwork/shell/site.html
# into a temporary DIRS entry and points TEMPLATES at it explicitly.

_SITE = "brickwork/shell/site.html"
_SITE_OVERRIDE_OK = (
    '{% extends "brickwork/shell/site.html" %}'
    "{% block brand_wordmark %}Acme{% endblock %}"
    '{% block site_nav %}<a href="/">Home</a>{% endblock %}'
    "{% block footer_legal %}&copy; Acme{% endblock %}"
)


def _write_site_override(root, body: str):  # type: ignore[no-untyped-def]
    path = root / "brickwork" / "shell" / "site.html"
    path.parent.mkdir(parents=True)
    path.write_text(body, encoding="utf-8")
    return path


def _project_first(tmp_path) -> list[dict]:  # type: ignore[no-untyped-def]
    # DIRS is searched before app directories: the documented placement.
    return [{"BACKEND": _DJANGO_BACKEND, "APP_DIRS": True, "DIRS": [str(tmp_path)], "OPTIONS": {}}]


def _package_first(tmp_path) -> list[dict]:  # type: ignore[no-untyped-def]
    # Explicit loaders with app directories ahead of the filesystem loader:
    # the package copy resolves first and the project file is never used.
    return [
        {
            "BACKEND": _DJANGO_BACKEND,
            "APP_DIRS": False,
            "DIRS": [str(tmp_path)],
            "OPTIONS": {
                "loaders": [
                    "django.template.loaders.app_directories.Loader",
                    "django.template.loaders.filesystem.Loader",
                ]
            },
        }
    ]


def _site_ids(result) -> list[str]:  # type: ignore[no-untyped-def]
    return [m.id for m in result if m.id in ("brickwork.E002", "brickwork.W002")]


def test_no_override_passes_both_site_checks() -> None:
    from brickwork.checks import check_site_template_override

    with override_settings(TEMPLATES=_templates(_django_backend([]))):
        assert _site_ids(check_site_template_override(None)) == []


def test_override_filling_chrome_blocks_passes(tmp_path) -> None:  # type: ignore[no-untyped-def]
    from brickwork.checks import check_site_template_override

    _write_site_override(tmp_path, _SITE_OVERRIDE_OK)
    with override_settings(TEMPLATES=_project_first(tmp_path)):
        assert _site_ids(check_site_template_override(None)) == []


@pytest.mark.parametrize("block", ["shell", "bw_js_registration_check"])
def test_override_defining_a_reserved_block_raises_e002(tmp_path, block: str) -> None:  # type: ignore[no-untyped-def]
    from django.core.checks import Error

    from brickwork.checks import check_site_template_override

    path = _write_site_override(tmp_path, _SITE_OVERRIDE_OK + "{% block " + block + " %}{% endblock %}")
    with override_settings(TEMPLATES=_project_first(tmp_path)):
        result = check_site_template_override(None)
    assert _site_ids(result) == ["brickwork.E002"]
    assert isinstance(result[0], Error)
    assert block in result[0].msg
    assert str(path.name) in result[0].msg


def test_reserved_block_nested_inside_a_chrome_block_still_raises_e002(tmp_path) -> None:  # type: ignore[no-untyped-def]
    # Block names are one namespace across the chain: a reserved name nested
    # inside an allowed block still shadows the package's.
    from brickwork.checks import check_site_template_override

    _write_site_override(
        tmp_path,
        '{% extends "brickwork/shell/site.html" %}'
        "{% block site_footer %}{% block bw_js_registration_check %}{% endblock %}{% endblock %}",
    )
    with override_settings(TEMPLATES=_project_first(tmp_path)):
        assert _site_ids(check_site_template_override(None)) == ["brickwork.E002"]


def test_override_found_after_the_package_copy_raises_w002(tmp_path) -> None:  # type: ignore[no-untyped-def]
    from brickwork.checks import check_site_template_override

    path = _write_site_override(tmp_path, _SITE_OVERRIDE_OK)
    with override_settings(TEMPLATES=_package_first(tmp_path)):
        result = check_site_template_override(None)
    assert _site_ids(result) == ["brickwork.W002"]
    assert isinstance(result[0], Warning)
    assert str(path) in result[0].msg or str(path.resolve()) in result[0].msg


def test_override_found_first_passes_w002(tmp_path) -> None:  # type: ignore[no-untyped-def]
    from brickwork.checks import check_site_template_override

    _write_site_override(tmp_path, _SITE_OVERRIDE_OK)
    with override_settings(TEMPLATES=_project_first(tmp_path)):
        assert "brickwork.W002" not in _site_ids(check_site_template_override(None))


def test_site_checks_run_through_the_registry_and_can_be_silenced(tmp_path) -> None:  # type: ignore[no-untyped-def]
    # Positive control: run_checks reports E002, and SILENCED_SYSTEM_CHECKS
    # suppresses it the standard way.
    _write_site_override(tmp_path, _SITE_OVERRIDE_OK + "{% block shell %}{% endblock %}")
    with override_settings(TEMPLATES=_project_first(tmp_path)):
        assert "brickwork.E002" in [m.id for m in run_checks()]
        with override_settings(SILENCED_SYSTEM_CHECKS=["brickwork.E002"]):
            assert "brickwork.E002" not in [m.id for m in run_checks() if not m.is_silenced()]
    _write_site_override(tmp_path / "late", _SITE_OVERRIDE_OK)
    with override_settings(TEMPLATES=_package_first(tmp_path / "late")):
        assert "brickwork.W002" in [m.id for m in run_checks()]
        with override_settings(SILENCED_SYSTEM_CHECKS=["brickwork.W002"]):
            assert "brickwork.W002" not in [m.id for m in run_checks() if not m.is_silenced()]

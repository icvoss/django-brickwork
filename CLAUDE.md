# django-brickwork: orientation for agents

This repo is the PyPI Django package for Brickwork. It vendors the published
`@bwui/tokens` and `@bwui/css` dist into the wheel, and keeps a release
mirror of units whose editorial home is `icvoss/brickwork`. Read
`LOCKSTEP.md` before touching anything under the manifest.

## Where work belongs

| The change touches | It belongs on |
|---|---|
| Tokens, CSS, component templates (HTML), frontend JS, `@bwui/*` packages, APP-CRAFT | `icvoss/brickwork` |
| Python: template tags and their arguments, services, system checks, Django integration, packaging, the release mirror and `@bwui` pins | `icvoss/django-brickwork` |
| The brickworkui.com site: pages, docs, content, deploy | `icvoss/brickworkui.com` |
| A change needing both a tag argument and its template or CSS | One issue per repo, cross-linked with full `owner/repo#N` references; the template or CSS half lands in brickwork first, then syncs |

## Hard rule: the mirror is not source

Files listed under the units in `lockstep-manifest.json` (tokens source, CSS
layers, templates, frontend JS) are never edited here as source. Change
`icvoss/brickwork`, then sync into this repo. For tokens and CSS, also
publish `@bwui/*` and bump the pins in `package.json` before the wheel's CSS
changes. CI fails when a mirrored file differs from the manifest. See
`LOCKSTEP.md` for the sync commands and the current pins.

File issues and PRs for token, CSS, template or frontend JS changes on
`icvoss/brickwork`, not here, even when the symptom shows up in this package.

## Governance

This file adds routing only. The repo remains governed by the oss umbrella
`CLAUDE.md` (release gate, spec-first workflow, dependency rule), which
loads through the directory tree in a local checkout.

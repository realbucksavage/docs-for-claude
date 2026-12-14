# docs-for-claude

Claude Code plugin that writes documents in fixed formats (incident reports, ADRs, runbooks, design docs, release notes) and converts markdown documents to styled `.docx` and PDF files.

## Contents

| Skill | Purpose |
|---|---|
| `render-themed-docs` | Renders markdown to `.docx` and PDF with a theme from `tokens.json`: title with accent rule, colored section headings, left-aligned bullets, captioned figures. Can infer the tokens from Figma, CSS, design-token JSON or an existing `.docx`. |
| `write-document` | Writes a document in one of the formats below from a template, validates its header fields and sections with `validate.py`, and renders it with `render-themed-docs`. |

## Document formats

A format defines the header fields, the required sections and their order, and the required tables for one kind of document. Files are in `skills/write-document/formats/`: a template (`<name>.md`), validation rules (`<name>.json`) and a complete example (`examples/<name>.md`).

```
python3 skills/write-document/scripts/validate.py --list
python3 skills/write-document/scripts/validate.py incident-report report.md
```

### Incident report (`incident-report`)

Record of a production incident. Header: ID, severity (SEV1–SEV4), status, start/detect/resolve times, duration, services, lead, author, report status. Sections: Summary, Impact, Timeline, Root cause, Detection, Resolution, Action items, Lessons learned, Appendix (optional). The validator checks that the duration matches the start and resolve times.

![Incident report example, pages 1 and 2](https://raw.githubusercontent.com/realbucksavage/docs-for-claude/assets/formats/incident-report.png)

### Architecture decision record (`adr`)

One architecture decision, numbered `ADR-NNNN`. Header: status (Proposed, Accepted, Rejected, Deprecated, Superseded), date, deciders, supersedes, superseded by. Sections: Context, Decision, Alternatives considered (table of options, pros, cons and why not chosen), Consequences (positive, negative, follow-up work), Related (optional). `Superseded by` is required when the status is Superseded.

![ADR example, pages 1 and 2](https://raw.githubusercontent.com/realbucksavage/docs-for-claude/assets/formats/adr.png)

### Runbook (`runbook`)

Operating procedure for one service or alert. Header: service, owner team, environments, dashboards, last reviewed, reviewed by. Sections: Purpose, Prerequisites, Alerts covered (table), Diagnosis, Remediation, Rollback (numbered steps), Verification, Escalation (table), Related (optional). The validator warns when the last review is more than 180 days old.

![Runbook example, pages 1 and 2](https://raw.githubusercontent.com/realbucksavage/docs-for-claude/assets/formats/runbook.png)

### Design doc (`design-doc`)

Proposal for a system change, for review before building it. Header: authors, reviewers, status, created, last updated, tracking ticket. Sections: Summary, Background, Goals and non-goals, Proposed design, Alternatives considered (table), Risks (table of likelihood, impact and mitigation), Rollout, Open questions, Appendix (optional).

![Design doc example, pages 1 and 2](https://raw.githubusercontent.com/realbucksavage/docs-for-claude/assets/formats/design-doc.png)

### Release notes (`release-notes`)

Changes in one release, for its users. Header: version, release date, release type (Major, Minor, Patch, Hotfix), previous version, audience. Sections: Highlights, New features, Changes, Fixes, Deprecations and removals (optional), Known issues, Upgrade steps. Breaking changes are marked `**Breaking:**`.

![Release notes example, pages 1 and 2](https://raw.githubusercontent.com/realbucksavage/docs-for-claude/assets/formats/release-notes.png)

## Requirements

- [pandoc](https://pandoc.org/), from a package manager or a [static binary](https://github.com/jgm/pandoc/releases). The scripts use `$PANDOC`, then `PATH`, then `skills/render-themed-docs/assets/bin/pandoc`.
- Python 3 (standard library only), for `hide_bookmarks.py`
- For PDF output, one of: LibreOffice (`soffice`), or the `typst` Python package (`pip install typst`)
- Optional, for visual verification: PyMuPDF
- Optional, to regenerate the theme: Python 3 with `python-docx`

## Install

```
/plugin marketplace add realbucksavage/docs-for-claude
/plugin install docs-for-claude@docs-for-claude
```

## Theme

Colors, fonts and margins are in `skills/render-themed-docs/assets/tokens.json`. Run `build_reference_docx.py` to regenerate `reference.docx` after editing it. `extract_tokens.py` infers a `tokens.json` from a Figma export, CSS/HTML, a design-token JSON or an existing `.docx`; see `references/infer-tokens.md`. Sizes and spacing are in `build_reference_docx.py`. Design tokens are listed in `skills/render-themed-docs/references/theme-spec.md`.

## Contributing

### Adding a document format

1. Pick a kebab-case name, such as `runbook`. Check open issues and pull requests to avoid duplicating a format in progress.
2. Add `skills/write-document/formats/<name>.json`, following the schema in `skills/write-document/references/format-spec.md`. If the format needs a cross-field rule, add it to `run_checks()` in `scripts/validate.py` and document it in the spec.
3. Add the template `formats/<name>.md`:
   - one `# ` title matching `title_pattern`;
   - a header table with an empty first row (`| | |`) if the format has header fields;
   - every section from the `.json`, in order, each with a `<!-- -->` guidance comment and `{{placeholders}}`;
   - table separator rows whose dash counts set the column width ratios.
4. Add a complete example `formats/examples/<name>.md` with realistic, invented data (no real names, customers or systems). It must pass `validate.py <name> formats/examples/<name>.md` with no errors or warnings.
5. Run `python3 skills/write-document/scripts/snapshot.py <name>` to write `docs/formats/<name>.png` (needs pandoc, LibreOffice or typst, and PyMuPDF). Look at the image and fix layout problems in the template. `docs/formats/` is git-ignored: attach the image to the pull request description instead of committing it.
6. Add a section for the format under [Document formats](#document-formats) with a one-paragraph summary and the snapshot link (`https://raw.githubusercontent.com/realbucksavage/docs-for-claude/assets/formats/<name>.png`), and add a note to the "Format notes" section of `skills/write-document/SKILL.md` for rules Claude must follow that the validator does not check.
7. Add the document type's common names to the `description` in `skills/write-document/SKILL.md` so the skill is picked up for it.

### Changing the theme or renderer

Theme changes go through `tokens.json` and `build_reference_docx.py`; see `skills/render-themed-docs/references/theme-spec.md`. After changing either, regenerate every snapshot with `snapshot.py` and attach the changed images to the pull request.

### Snapshots

README images are stored on the `assets` branch, which shares no history with `main`, so plugin installs do not download them. After a pull request that adds or changes a snapshot is merged, a maintainer regenerates it with `snapshot.py` and publishes it:

```
skills/write-document/scripts/publish_snapshots.sh [name ...]
git push origin assets
```

### Style

- Write documentation, templates and guidance comments in American English, in plain factual sentences.
- Python scripts use the standard library only, except `snapshot.py` and the theme build script.
- One format per pull request.

## License

MIT. See `LICENSE`.

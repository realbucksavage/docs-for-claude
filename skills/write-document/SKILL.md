---
name: write-document
description: Writes a document in a fixed format (document formats) with the required header fields and sections in a set order, validates it, and renders it with render-themed-docs. Formats are incident report, architecture decision record, runbook, design doc and release notes. Use when the user asks to write, draft, start, fill in, review or check an incident report, postmortem, post-incident review, ADR, architecture decision, runbook, playbook, operating procedure, design doc, RFC, technical proposal, release notes or changelog for a release, or any document type listed in this skill's formats directory, or asks which document formats are available.
---

# write-document

A document format is a fixed structure for one kind of document: a header table of metadata, then required `##` sections in a set order. Each format lives in `formats/`:

| File | Contents |
|---|---|
| `formats/<name>.md` | Template: the skeleton, `{{placeholders}}`, and `<!-- guidance -->` per section |
| `formats/<name>.json` | Rules: header fields and allowed values, sections, required tables, checks |
| `formats/examples/<name>.md` | A complete example that passes validation |

List formats with `python3 scripts/validate.py --list`. Paths are relative to this skill's directory.

## Writing a document

1. Pick the format. If the request does not match one, say which formats exist; do not invent a structure.
2. Read the format's `.json`, template and example before writing.
3. Collect the facts. Use what the user gave and any sources they point to (tickets, chat threads, logs, dashboards, commits). Do not invent times, numbers, names or ticket IDs. Where a fact is unknown, leave its `{{placeholder}}` in place and list the open items for the user at the end.
4. Copy the template to the output path (ask for one if not given; default to the current directory with a kebab-case file name) and fill it in. Follow each section's guidance comment, then delete the comments.
5. Validate:
   ```bash
   python3 scripts/validate.py <format> <document.md>
   ```
   Fix every error. Fix warnings unless the user wants the deviation. Placeholders that are left on purpose show up as errors; report them instead of guessing values.
6. Render with the `render-themed-docs` skill when the user wants a `.docx` or PDF (`../render-themed-docs/assets/render.sh <document.md> both`), and follow its verification steps.

## Rules for all formats

- Keep the template's table column order and separator rows; the dash counts set relative column widths in the rendered table.
- Keep the empty first row (`| | |`) of the header table. It makes the table render without a header row.
- Exactly one `#` title, matching the format's `title_pattern`.
- Inside numbered steps, indent code blocks by three spaces and put a blank line before and after each one.
- Do not add sections the format does not define. Put extra material in an `Appendix` if the format has one.
- Write factual, plain sentences. No blame on individuals; describe systems and processes.

## Format notes

### incident-report

- Severity definitions are in `severity_levels` in `incident-report.json`. Suggest a level from them when the user has not given one, and say it is a suggestion.
- All timestamps use one timezone, written in the header (`2026-12-13 14:02 UTC`). Timeline rows use `HH:MM` in that timezone; add the date when the incident spans days.
- `Duration` must equal `Resolved` minus `Started`; the validator checks it.
- While the incident is `Ongoing`, `Resolved` and `Duration` are `—`.
- Every action item has one owner, a due date and a priority (P1–P3).

### adr

- Number ADRs in sequence. Find the highest existing `ADR-NNNN` in the user's ADR directory (often `docs/adr/` or `docs/decisions/`) and use the next number; ask if there is no directory.
- An accepted ADR is not edited except to change its status. A changed decision gets a new ADR that lists the old one in `Supersedes`; set the old one to `Superseded` with `Superseded by` filled in.
- Include doing nothing as an alternative when it was a real option.

### runbook

- Every command must be exact and copy-pasteable, with namespaces, contexts and flags. Do not write a command you have not seen in the user's sources; leave a placeholder instead.
- Diagnosis steps say what a normal and an abnormal result look like and which step to go to next.
- The validator warns when `Last reviewed` is more than 180 days old.

### design-doc

- Write the Summary last, so it matches the design.
- Goals should be measurable. Non-goals list what a reader might expect but the design does not cover.
- `Last updated` must not be earlier than `Created`.

### release-notes

- Write for the audience in the header. Customer and partner notes describe behavior, not internal tickets or code.
- Start breaking changes with `**Breaking:**` and add an upgrade step for each.
- Sections with nothing to report contain "None." rather than being removed; only Deprecations and removals is optional.
- Use `git log <previous>..<version>` and merged pull requests as sources when the user points to a repository.

## Adding a format

See `references/format-spec.md` for the `.json` schema and the repository README's contributing section for the checklist.

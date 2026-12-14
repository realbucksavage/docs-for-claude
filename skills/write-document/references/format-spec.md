# Format definition schema

Each format is `formats/<name>.json`. `scripts/validate.py` reads it; nothing else is generated from it.

## Top-level keys

| Key | Required | Description |
|---|---|---|
| `name` | yes | Kebab-case ID; matches the file names |
| `title` | yes | Display name |
| `description` | yes | One sentence; shown by `validate.py --list` |
| `template` | yes | Template file name in `formats/` |
| `title_pattern` | no | Regex the `#` title must match |
| `header` | no | Header table rules (below) |
| `sections` | yes | Ordered list of `##` sections (below) |
| `checks` | no | Named cross-field checks (below) |
| any other key | no | Format-specific reference data for Claude, such as `severity_levels` |

## `header.fields[]`

The header table is the first pipe table between the title and the first `##` section, with field names in the first column and values in the second. Bold markers around names are ignored.

| Key | Description |
|---|---|
| `name` | Field name as written in the first column |
| `required` | `true` if the value must be present and not empty or `—` |
| `required_unless` | `{ "<other field>": ["<value>", ...] }`: required unless the other field has one of these values. The row must still exist. |
| `enum` | Allowed values |
| `pattern` | Regex the value must match |
| `hint` | Human-readable form of `pattern`, used in error messages |

## `sections[]`

| Key | Description |
|---|---|
| `heading` | `##` heading text (case-insensitive match) |
| `required` | Missing required sections are errors. Sections not listed are warnings. Listed sections must appear in the listed order. |
| `subsections` | `###` headings expected inside the section; missing ones are warnings |
| `table.columns` | Exact column names of the first table in the section |
| `table.min_rows` | Minimum number of body rows |
| `table.required_cells` | Columns that must not be empty or `—` in any row |
| `ordered_list` | `true` if the section must contain numbered steps (`1.`) |

## `checks`

A list of checks, implemented in `run_checks()` in `scripts/validate.py`. Each entry is an object, or the name of a fixed incident-report check.

Objects take `type`, `field`, the type's own keys, and optional `"level": "warning"` (default: error). Dates are `YYYY-MM-DD` or `YYYY-MM-DD HH:MM TZ`.

| `type` | Keys | Rule |
|---|---|---|
| `not_before` | `field`, `reference` | `field` is not earlier than `reference` (same timezone) |
| `max_age_days` | `field`, `days` | `field` is at most `days` days before today |

Named checks:

| Name | Fields used | Rule |
|---|---|---|
| `detected_after_started` | Started, Detected | Detected is not earlier than Started (same timezone) |
| `duration_matches` | Started, Resolved, Duration | Duration equals Resolved minus Started (same timezone) |

Add a new check type to `run_checks()` when a format needs a rule these do not cover.

## Always checked

- No `{{placeholder}}` left anywhere (error).
- No `<!-- -->` comments left (warning).
- Exactly one `#` title (error).
- No section listed in the format is empty (error).

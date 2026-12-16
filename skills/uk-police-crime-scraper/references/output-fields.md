# Output fields

Every crime record is one JSON object in the default dataset. Field values come from the `data.police.uk` street-level crime item and are cleaned of HTML tags and extra whitespace. Empty strings become `null` for `persistent_id`, `street_name`, `context`, `outcome_category` and `outcome_date`.

| Field | Type | API source | Notes |
| --- | --- | --- | --- |
| `crime_id` | integer | `id` | Police.uk crime record ID |
| `persistent_id` | string or null | `persistent_id` | Empty string becomes `null`; use it for joins when present |
| `category` | string | `category` | Crime category slug, e.g. `bicycle-theft`, `anti-social-behaviour`, `shoplifting` |
| `month` | string | `month` | Published month in `YYYY-MM` form |
| `location_type` | string | `location_type` | Source location type, usually `Force` or `BTP` |
| `street_id` | integer or null | `location.street.id` | Police.uk street identifier |
| `street_name` | string or null | `location.street.name` | Approximate street label, often `On or near ...` |
| `latitude` | number or null | `location.latitude` | Converted from the API string to a number |
| `longitude` | number or null | `location.longitude` | Converted from the API string to a number |
| `context` | string or null | `context` | Additional source context when present; empty string becomes `null` |
| `outcome_category` | string or null | `outcome_status.category` | Latest recorded outcome category |
| `outcome_date` | string or null | `outcome_status.date` | Month of the outcome in `YYYY-MM` form |
| `source_url` | string | constant | Always `https://data.police.uk/` |
| `source` | string | constant | Always `uk_police` |

## Upstream fields the Actor does not return

The raw API item also carries `location_subtype` (usually an empty string), the full nested `location` object and the full nested `outcome_status` object. The Actor flattens the location into `latitude`, `longitude`, `street_id` and `street_name`, flattens the outcome into `outcome_category` and `outcome_date`, and drops `location_subtype`.

## Empty results

A run with no matching rows fails and pushes no row. There is no `no_results` sentinel object. A failure to read the response also pushes no row. Check the run status and log before treating an empty dataset as a successful zero-row search.

## Sample rows

[../examples/real-sample-output.json](../examples/real-sample-output.json) contains two rows from the live `all-crime?lat=51.5074&lng=-0.1278&date=2026-10` response mapped with the Actor's exact field rules: one `bicycle-theft` record with a `persistent_id` and a recorded outcome, and one `anti-social-behaviour` record without an outcome.

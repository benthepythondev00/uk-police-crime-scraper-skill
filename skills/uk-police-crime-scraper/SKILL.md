---
name: uk-police-crime-scraper
description: Collect street-level UK police crime and outcome records for a latitude, longitude and month through the UK Police Crime Scraper Apify Actor. Returns one JSON row per record with category, approximate street, mapped coordinates, outcome category and outcome date. Use for Police.uk open-data research, neighbourhood crime counts, local journalism, civic dashboards, property and public-safety analysis, and UK crime data exports.
---

# UK Police Crime Scraper

## What this skill does

UK Police Crime Scraper calls the public [data.police.uk street-level crime API](https://data.police.uk/docs/method/crime-street/) (`GET /crimes-street/all-crime`) through the [UK Police Crime Scraper Apify Actor](https://apify.com/benthepythondev/uk-police-crime-scraper) and returns one structured row per crime record within roughly a 1 mile radius of a point. Each row carries `crime_id`, `persistent_id`, `category`, `month`, `location_type`, `street_id`, `street_name`, `latitude`, `longitude`, `context`, `outcome_category`, `outcome_date`, `source_url` and `source`.

Use it when a task asks for UK street-level crime data, Police.uk open-data exports, local area crime snapshots by coordinates, category counts, outcome tracking, or civic and public-safety datasets. Do not use it for exact incident addresses (locations are anonymised and approximated), for Scotland-wide crime comparisons (only British Transport Police publishes Scottish records in this feed), or as a risk score for people or properties.

## Output fields

| Field | Type | Meaning |
| --- | --- | --- |
| `crime_id` | integer | Police.uk crime record ID (`id`) |
| `persistent_id` | string or null | Persistent crime identifier when the source provides one; empty strings become `null` |
| `category` | string | Crime category slug, e.g. `bicycle-theft` or `anti-social-behaviour` |
| `month` | string | Published month in `YYYY-MM` form |
| `location_type` | string | Source location type, usually `Force` or `BTP` (British Transport Police) |
| `street_id` | integer or null | Police.uk street identifier |
| `street_name` | string or null | Approximate street label, often `On or near ...` |
| `latitude` | number or null | Anonymised map point latitude, converted from the API string |
| `longitude` | number or null | Anonymised map point longitude, converted from the API string |
| `context` | string or null | Source context text when present; empty strings become `null` |
| `outcome_category` | string or null | Latest outcome category when an outcome has been recorded |
| `outcome_date` | string or null | Month of the recorded outcome in `YYYY-MM` form |
| `source_url` | string | Always `https://data.police.uk/` |
| `source` | string | Always `uk_police` |

A run with zero rows fails with `UK Police open crime API returned no matching rows. Check the input and source availability, then try again.` No `no_results` row is pushed. Full field mapping and sample rows are in [references/output-fields.md](references/output-fields.md).

## Setup

1. Get an Apify API token from [Apify Console](https://console.apify.com/account/integrations) and export it as `APIFY_TOKEN`, or sign in with the Apify CLI (`apify login`).
2. Install this skill:

```bash
npx skills add benthepythondev00/uk-police-crime-scraper-skill --skill uk-police-crime-scraper -y
```

3. Or connect to the Actor directly through the Apify MCP server:

`https://mcp.apify.com/?tools=benthepythondev/uk-police-crime-scraper`

## Cost rule

The Actor charges `$0.002` per returned result on the Apify Free plan (`$2.00` per 1,000 results) plus a `$0.00005` one-time Actor Start event at the default 512 MB memory. Paid plans cost less per result and per start: Bronze `$0.0018` / `$0.000045`, Silver `$0.0017` / `$0.0000425`, Gold `$0.0016` / `$0.00004`, Platinum `$0.0015` / `$0.0000375` and Diamond `$0.0014` / `$0.000035`. Before the first paid run, state the estimated cost (10 results is about `$0.02005`) and cap the run with `maxTotalChargeUsd`. The bundled script sets the cap from `--max-results` and accepts an explicit `--max-charge-usd`.

## Verified limits and traps

Four behaviours were checked against the live build and the live data.police.uk API on 2026-12-16:

1. **The latest month lags behind today.** The about page listed data covering November 2023 to October 2026, and `https://data.police.uk/api/crimes-street-dates` reported `2026-10` as the latest month. A request for `2026-11` answered HTTP 200 with `[]` and `2026-12` answered HTTP 404, so both make the Actor raise the zero-row error and fail after charging the start event. Leave `month` empty for the latest published month, or check `crimes-street-dates` before passing an explicit month.
2. **`maxResults` slices the response, it does not page.** The API returns every street-level record in the radius. For central London (`51.5074, -0.1278`) in `2026-10` the live API returned 4,542 rows; a request for `2026-09` returned 3,777 and `2026-08` returned 4,160. The Actor keeps the first `maxResults` rows (clamped to 1 to 1000, default 3), so `maxResults: 1000` still misses later records. For complete area coverage call the API directly or use the monthly CSV archive.
3. **Zero rows fail the run.** Coordinates outside the published feed, a month with no records, or a future month push no rows and mark the run failed. The `$0.00005` start event is still charged. Pick coordinates in England, Wales or Northern Ireland, or a location covered by British Transport Police.
4. **Locations are approximate.** data.police.uk anonymises coordinates to map points placed over a street centre, public place or commercial premise. Street names are often `On or near ...`, and counts are not a direct measure of individual risk or police performance.

## Quick start with the bundled script

The script uses only the Python standard library.

```bash
export APIFY_TOKEN=...
python3 skills/uk-police-crime-scraper/scripts/query_uk_police_crime.py \
  --lat 51.5074 --lng -0.1278 --month 2026-10 --max-results 10
```

Preview the request and cost cap without spending:

```bash
python3 skills/uk-police-crime-scraper/scripts/query_uk_police_crime.py \
  --lat 51.5074 --lng -0.1278 --month 2026-10 --max-results 10 --dry-run
```

Filter returned rows locally without extra Actor cost:

```bash
python3 skills/uk-police-crime-scraper/scripts/query_uk_police_crime.py \
  --lat 51.5074 --lng -0.1278 --month 2026-10 --max-results 100 \
  --category bicycle-theft --outcome "Under investigation" --output rows.json
```

Useful flags: `--lat`, `--lng`, `--month`, `--max-results` (1 to 1000, default 10), `--category`, `--outcome`, `--street`, `--max-charge-usd`, `--timeout`, `--output`, `--token`, `--dry-run`. Run `--help` for the full list.

`--category`, `--outcome` and `--street` are case-insensitive substring filters over rows returned by the Actor. They do not narrow the upstream request and do not add cost, so raise `--max-results` enough to cover the records you expect before filtering.

## Actor inputs

The Actor reads these keys (see [references/actor-inputs.md](references/actor-inputs.md)):

| Key | Type | Default | Notes |
| --- | --- | --- | --- |
| `latitude` | number | `51.5074` | Centre latitude, -90 to 90; omitting or passing 0 falls back to central London |
| `longitude` | number | `-0.1278` | Centre longitude, -180 to 180; omitting or passing 0 falls back to central London |
| `month` | string | `""` | Optional `YYYY-MM` month. Empty means the API's latest published month |
| `maxResults` | integer | `3` | Clamped to 1 to 1000 and applied as a slice over the returned rows |

Direct synchronous API example:

```bash
curl -sS -X POST \
  "https://api.apify.com/v2/acts/benthepythondev~uk-police-crime-scraper/run-sync-get-dataset-items?timeout=300&maxTotalChargeUsd=0.02005" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"latitude":51.5074,"longitude":-0.1278,"month":"2026-10","maxResults":10}'
```

The `maxTotalChargeUsd` cap goes in the URL query string, never in the JSON body. See [references/police-uk-api.md](references/police-uk-api.md) for endpoint parameters, publication dates, coverage, anonymisation and reuse terms.

## Workflow

1. Pick the point and month. Leave `month` empty at first to get the latest published month, or read `https://data.police.uk/api/crimes-street-dates` to choose a month that actually has data.
2. Estimate the cost from `maxResults` (`maxResults * $0.002 + $0.00005` on the Free plan), state it, and run with `maxTotalChargeUsd` set.
3. Decide whether `maxResults` covers the area. If you need every row, call the API directly or download the monthly CSV archive because the Actor caps at 1,000 rows.
4. Use `crime_id` and `persistent_id` for deduplication and joins, and `category`, `outcome_category` and `month` for counts and trend tables.
5. Quote the approximate nature of locations and cite `https://data.police.uk/`. Handle the data under the Open Government Licence v3.0.
6. For monitoring, save an Apify Task with the same input and diff `crime_id`, `persistent_id` and `outcome_category` between months.

## References

- [references/actor-inputs.md](references/actor-inputs.md): input keys, request mapping, limits, errors and cost.
- [references/output-fields.md](references/output-fields.md): every output field with its API source, null handling and sample rows.
- [references/police-uk-api.md](references/police-uk-api.md): endpoint parameters, coverage, publication cadence, anonymisation, archive and licence notes.
- [examples/input-london-crime.json](examples/input-london-crime.json): runnable Actor input.
- [examples/real-sample-output.json](examples/real-sample-output.json): two live records mapped by the Actor's exact field rules.

## Attribution

Built by Ben ([benthepythondev on Apify](https://apify.com/benthepythondev)). Live Actor, pricing and input schema: [UK Police Crime Scraper - Street-Level Open Data on Apify](https://apify.com/benthepythondev/uk-police-crime-scraper). Related Apify Actors: [UK Police Forces List Scraper](https://apify.com/benthepythondev/uk-police-forces-list-scraper), [UK Postcodes Scraper](https://apify.com/benthepythondev/uk-postcodes-scraper) and [UK Food Hygiene Scraper](https://apify.com/benthepythondev/uk-food-hygiene-scraper).

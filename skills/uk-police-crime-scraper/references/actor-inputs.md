# Actor inputs

The [UK Police Crime Scraper Actor](https://apify.com/benthepythondev/uk-police-crime-scraper) reads four input keys. Values outside the limits are handled by the Actor or the schema.

| Key | Type | Default | Limit or behavior |
| --- | --- | --- | --- |
| `latitude` | number | `51.5074` | Schema range -90 to 90. The Actor request uses `inp.get("latitude") or 51.5074`, so an omitted or `0` value falls back to central London. |
| `longitude` | number | `-0.1278` | Schema range -180 to 180. The Actor request uses `inp.get("longitude") or -0.1278`, so an omitted or `0` value falls back to central London. |
| `month` | string | `""` | Optional `YYYY-MM`. When set, sent as the API `date` parameter. Leave empty for the API's latest published month. |
| `maxResults` | integer | `3` | Clamped in the Actor to 1 through 1000. Applied as a slice over rows returned by the API. |

## Request mapping

- Endpoint: `GET https://data.police.uk/api/crimes-street/all-crime?lat=<latitude>&lng=<longitude>` plus `&date=<month>` when `month` is set.
- The Actor sends a descriptive user agent and retries HTTP 408, 425, 429, 500, 502, 503, 504 and transport errors up to 4 attempts with backoff.
- Rows come from the JSON array returned by the API. Each row is normalized with the field map in [output-fields.md](output-fields.md).
- The Actor receives the full array for the point and month and slices it to `maxResults`. It does not send a page size to the API.
- Only four keys are read. Extra input keys are ignored.

## Direct API call

The synchronous endpoint returns crime rows directly:

```bash
curl -sS -X POST \
  "https://api.apify.com/v2/acts/benthepythondev~uk-police-crime-scraper/run-sync-get-dataset-items?timeout=300&maxTotalChargeUsd=0.02005" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"latitude":51.5074,"longitude":-0.1278,"month":"2026-10","maxResults":10}'
```

`maxTotalChargeUsd` is a query parameter, not a body field. The bundled script's default cap is `maxResults * 0.002 + 0.00005` rounded to five decimals, which covers the Free plan price at the Actor's default 512 MB memory. On paid Apify plans the per-result and start prices are lower, so the same cap stays safe.

## Errors and empty results

- An upstream failure after retries or a non-retryable HTTP status (for example 404 for an unpublished future month) produces no rows and raises the zero-row error.
- A successful upstream call with an empty array raises `UK Police open crime API returned no matching rows. Check the input and source availability, then try again.` The dataset is empty and the run is marked failed.
- On 2026-12-16 the latest published month was `2026-10`. `month` set to `2026-11` returned HTTP 200 with `[]`, and `2026-12` returned HTTP 404. Both failed the Actor run.
- The start event is charged when the run starts, so a zero-result attempt still costs `$0.00005` on the Free plan.
- The Actor does not push a `no_results` sentinel row. Treat a failed run and an empty array as the same "nothing matched" outcome.

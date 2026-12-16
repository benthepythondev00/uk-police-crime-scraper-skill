# data.police.uk street-level crime API notes

The Actor calls the public street-level crime endpoint at `https://data.police.uk/api/crimes-street/all-crime`. No key, login or cookie is needed.

## Street-level crime endpoint

`GET https://data.police.uk/api/crimes-street/all-crime?lat=<lat>&lng=<lng>&date=<YYYY-MM>`

- `lat` and `lng` select a point and return crimes within roughly a 1 mile radius.
- `date` is optional. When omitted, the API shows the latest published month.
- Swap `all-crime` for a category slug such as `bicycle-theft` or `anti-social-behaviour` to request one category.
- For a custom polygon use `poly=lat,lng:lat,lng:...` instead of `lat`/`lng`. A custom area with more than 10,000 crimes returns HTTP 503. The Actor does not expose `poly`.
- The API returns a JSON array. Each item has `category`, `persistent_id`, `id`, `location` (`latitude`, `longitude`, `street.id`, `street.name`), `context`, `month`, `location_type`, `location_subtype` and `outcome_status`.

## Publication dates and coverage

- On 2026-12-16, `https://data.police.uk/about/` listed the period November 2023 to October 2026, and `https://data.police.uk/api/crimes-street-dates` reported `2026-10` as the latest month.
- A request for `date=2026-11` answered HTTP 200 with `[]`; `date=2026-12` answered HTTP 404. Check `crimes-street-dates` before passing a fixed month, or leave `month` empty.
- Coverage is England, Wales and Northern Ireland, plus British Transport Police records for Scotland. Because only BTP provides Scottish records in this feed, Scottish crime levels appear much lower than reality.
- Publisher: Single Online Home National Digital Team, with data from the 43 geographic police forces in England and Wales, British Transport Police, the Police Service of Northern Ireland and the Ministry of Justice.
- The API returns all rows for the point and month in one response. Central London (`51.5074, -0.1278`) returned 4,542 rows for `2026-10`, 3,777 for `2026-09` and 4,160 for `2026-08`. The Actor caps each run at `maxResults` (maximum 1,000).

## Related public endpoints

- `GET https://data.police.uk/api/crime-categories` lists category slugs and names.
- `GET https://data.police.uk/api/forces` lists police force IDs and names.
- `GET https://data.police.uk/api/crimes-street-dates` lists published months and the forces that reported for each.
- Monthly CSV archive: `https://data.police.uk/data/` and `https://data.police.uk/data/archive/latest.zip`.
- Street-level crime method docs: `https://data.police.uk/docs/method/crime-street/`.

## Anonymisation and interpretation

data.police.uk approximates each location to a map point over a street centre, public place or commercial premise. Coordinates are not exact incident addresses. Street names are often `On or near <street>`. Counts reflect recorded crimes and published outcomes, not a direct measure of individual risk or police performance. Interpret changes with population and local context, and avoid using the data to profile people or properties.

## Reuse terms

data.police.uk publishes its data under the Open Government Licence v3.0. Preserve attribution to data.police.uk and keep `source_url` with stored copies. Review `https://data.police.uk/about/` and the Open Government Licence page before redistributing bulk rows.

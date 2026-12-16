# UK Police Crime Scraper: Agent Skill (SKILL.md) for coding agents

UK Police Crime Scraper is an Apify Actor that reads the public `data.police.uk` street-level crime API (`GET /crimes-street/all-crime`) and returns one structured row per crime record within roughly a 1 mile radius of a latitude and longitude. Rows carry the crime ID, persistent ID, category, published month, approximate street, mapped coordinates, recorded outcome and source attribution. This repository packages it as a portable agent skill (`skills/uk-police-crime-scraper/SKILL.md`) so Claude Code, Cursor, Codex, Gemini CLI and other agents that load Agent Skills can collect UK street-level crime data by coordinates and month without writing Police.uk client code.

The skill teaches an agent when to use the Actor, which input keys it reads, what each paid run costs and how to cap it. The bundled Python script uses only the standard library, prints JSON rows, can filter results locally by category, outcome or street, and can write them to a file.

## Install

```bash
npx skills add benthepythondev00/uk-police-crime-scraper-skill --skill uk-police-crime-scraper -y
```

Requires an Apify API token in `APIFY_TOKEN` (or the Apify CLI sign-in) for live runs. A dry run needs no token.

## Quick start

```bash
export APIFY_TOKEN=...
python3 skills/uk-police-crime-scraper/scripts/query_uk_police_crime.py \
  --lat 51.5074 --lng -0.1278 --month 2026-10 --max-results 10
```

Preview the exact request and cost cap without spending:

```bash
python3 skills/uk-police-crime-scraper/scripts/query_uk_police_crime.py \
  --lat 51.5074 --lng -0.1278 --month 2026-10 --max-results 10 --dry-run
```

Filter returned rows locally without extra Actor cost:

```bash
python3 skills/uk-police-crime-scraper/scripts/query_uk_police_crime.py \
  --lat 51.5074 --lng -0.1278 --month 2026-10 --max-results 100 \
  --category bicycle-theft --outcome "Investigation complete" --output rows.json
```

The Actor is billed at `$0.002` per returned result plus a `$0.00005` Actor Start event on the Apify Free plan at the default 512 MB memory (`$2.00` per 1,000 results; paid plans go lower, down to `$0.0014` per result on Diamond). The Store markdown twin lists "from $1.60 / 1,000 results". State the estimated cost before the first paid run and keep the `maxTotalChargeUsd` cap. A query with zero matches fails the run and pushes no row.

## What is inside

| File | Contents |
| --- | --- |
| [skills/uk-police-crime-scraper/SKILL.md](skills/uk-police-crime-scraper/SKILL.md) | Skill instructions with YAML frontmatter (`name`, `description`), progressive disclosure, verified limits and cost rule. |
| [skills/uk-police-crime-scraper/scripts/query_uk_police_crime.py](skills/uk-police-crime-scraper/scripts/query_uk_police_crime.py) | Standard-library CLI: validates coordinates, month and limits, estimates cost, enforces a charge cap, calls the Apify REST API, applies local filters and prints or saves JSON rows. |
| [skills/uk-police-crime-scraper/references/actor-inputs.md](skills/uk-police-crime-scraper/references/actor-inputs.md) | Actor input keys, request mapping, limits, errors and cost. |
| [skills/uk-police-crime-scraper/references/output-fields.md](skills/uk-police-crime-scraper/references/output-fields.md) | Every output field with its API source, null handling, dropped fields and the empty-run behavior. |
| [skills/uk-police-crime-scraper/references/police-uk-api.md](skills/uk-police-crime-scraper/references/police-uk-api.md) | Street-level endpoint parameters, publication dates, coverage, anonymisation, archive and reuse terms. |
| [skills/uk-police-crime-scraper/examples/real-sample-output.json](skills/uk-police-crime-scraper/examples/real-sample-output.json) | Two live `2026-10` rows mapped with the Actor's exact field rules. |
| [scripts/generate_snapshot.py](scripts/generate_snapshot.py) | Refreshes `data/actor.json` from the public Apify Store API and fails on drift with `--check`. |
| [tests/test_skill.py](tests/test_skill.py) | Offline checks for frontmatter, links, script mapping, cost caps, local filters, snapshot consistency and sample rows. |

## Data source and limits

The Actor calls `GET https://data.police.uk/api/crimes-street/all-crime` with `lat`, `lng` and an optional `date` month. The endpoint needs no API key. Four behaviors were verified live on 2026-12-16:

- **Month lag:** the latest published month was `2026-10`. `2026-11` returned HTTP 200 with `[]` and `2026-12` returned HTTP 404, so both fail the Actor run after charging the start event. Leave `month` empty for the latest month or check `https://data.police.uk/api/crimes-street-dates`.
- **Row ceiling:** central London returned 4,542 records for `2026-10`, and the Actor slices the first `maxResults` rows (1 to 1000, default 3). Use the direct API or the monthly CSV archive for complete area coverage.
- **Zero results fail:** no `no_results` sentinel row is pushed, and the start event is still charged.
- **Approximate locations:** data.police.uk anonymises coordinates to street-level map points. Coverage is England, Wales and Northern Ireland plus British Transport Police records for Scotland, so Scottish totals are incomplete.

## Verify locally

```bash
python3 -m unittest discover -s tests -v
python3 scripts/generate_snapshot.py --check
```

The test suite is offline. `generate_snapshot.py --check` calls the public Apify Store API and confirms the committed metadata still matches the live Actor.

## Attribution and live product

Built and maintained by Ben ([benthepythondev on Apify](https://apify.com/benthepythondev)). Run the Actor, read pricing, or connect it through MCP:

- Actor page: https://apify.com/benthepythondev/uk-police-crime-scraper
- MCP endpoint: https://mcp.apify.com/?tools=benthepythondev/uk-police-crime-scraper
- Markdown twin: https://apify.com/benthepythondev/uk-police-crime-scraper.md

Related Apify Actors: [UK Police Forces List Scraper](https://apify.com/benthepythondev/uk-police-forces-list-scraper), [UK Postcodes Scraper](https://apify.com/benthepythondev/uk-postcodes-scraper), [UK Food Hygiene Scraper](https://apify.com/benthepythondev/uk-food-hygiene-scraper).

## License

MIT for the skill package and scripts. data.police.uk data is published under the Open Government Licence v3.0; preserve attribution to data.police.uk and review the licence before redistributing records.

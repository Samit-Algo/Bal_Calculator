# bal-screening

Indicative **Bushfire Attack Level (BAL)** screening for NSW addresses.

Type an address; the tool geocodes it, queries official NSW map services live
(vegetation, slope, bushfire-prone land), and estimates an AS 3959 Method-1 style BAL
as the worst case across eight compass directions.

> ⚠️ **Screening tool only.** Vegetation comes from a 5 m regional map (NSW SVTM) and
> slope from ~30 m SRTM. The distance thresholds in `BAL_TABLE_FLAT` are **indicative**.
> A certified BAL requires a **BPAD-accredited site assessment** under AS 3959.

## Install

```bash
cd bal-screening
python -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e .            # runtime deps: requests, folium, streamlit
pip install -e ".[dev]"     # + pytest, ruff, mypy
```

## Run — CLI

```bash
# console script (installed by pip)
bal "12 Smith Street, Grafton NSW, Australia"

# or as a module
python -m bal_screening "1 Echo Point Road, Katoomba NSW, Australia"

bal "<address>" --debug      # verbose diagnostics to stderr (stdout stays pure JSON)
bal --selftest               # offline sanity checks
```

The CLI prints a JSON document with these top-level keys (unchanged from the original
prototype): `address`, `coordinate`, `bushfire_prone_land`, `bfpl_attributes`,
`input_1_FDI`, `input_4_slope_by_bearing_deg`, `classified_veg_found`, `governing_case`,
`ESTIMATED_BAL`, `_disclaimer`.

## Run — Streamlit app

```bash
streamlit run app/streamlit_app.py
```

Enter an address and you get the estimated BAL, a map with the 100 m assessment ring and
classified-vegetation dots (coloured by class, governing direction in red), and a table
of every find including its NSW Plant Community Type (PCT) id.

## Configuration

Environment variables (all optional; defaults reproduce the original behaviour exactly):

| Variable | Default | Meaning |
|---|---|---|
| `BAL_USER_AGENT_EMAIL` | `samitalgoexercises2025@gmail.com` | contact embedded in the HTTP `User-Agent` |
| `BAL_HTTP_TIMEOUT_S` | `30` | per-request timeout (seconds) |
| `BAL_REQUEST_DELAY_S` | `0.15` | polite delay between SVTM samples |
| `BAL_RING_DISTANCE_M` | `100` | radius used for slope sampling |

## Architecture

`src/` layout, single installable package `bal_screening`:

```
config / constants / rules / enums / models / exceptions / geometry   # core
clients/        arcgis, geocoding, vegetation, bushfire_prone, elevation   # all I/O, one shared Session
domain/         crosswalk (formation -> AS 3959 class), bal_rules (lookup_bal)
service.py      BalAssessmentService.assess(address) -> AssessmentResult
visualization/  map_renderer (build_map / save_map)
cli.py          console entry point
```

Data flows **clients → domain → service → models**. Only `clients/*` perform network I/O
(via one shared `requests.Session`); `domain/*` is pure and fully unit-tested. Structured
data uses dataclasses; `AssessmentResult.to_dict()` reproduces the exact public JSON shape.

- **Geocoding** tries the official **NSW G-NAF address point** first (same source as
  *Trees Near Me*), then falls back to **OpenStreetMap Nominatim**.
- **`BAL_TABLE_FLAT`** holds **indicative** distance thresholds. **Replace it with the
  exact AS 3959 tables** for a real assessment — the placeholder is clearly marked in
  `rules.py`.

## Tests / quality

```bash
pytest          # domain unit tests (crosswalk, BAL rules, geometry)
ruff check src
mypy src
```

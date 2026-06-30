# Funda Smoke Tests

A compact, well-architected smoke test suite for [funda.nl](https://www.funda.nl),
built as a personal demo project to showcase a scalable Playwright + pytest
setup. The goal is five lightweight, high-signal smoke suites that give
confidence before a release — not exhaustive coverage, but a fast safety net,
designed to scale toward ~200 tests over time without a rewrite.

## Tech Stack & Why

| Choice | Reasoning |
|---|---|
| **Python + Playwright (sync API)** | I had recently set up a Python Playwright framework and know the syntax well — picked it so I could focus on test quality and architecture rather than fighting unfamiliar tooling. The sync API is simpler to read and integrates natively with pytest; async would only be justified if I needed multiple browsers running concurrently inside a single test. |
| **pytest** | Native fixture system, parametrization, and marker-based test selection — exactly what's needed to organize 5 suites today and scale to many more later. |
| **Page Object Model + layered architecture** | See [Project Structure](#project-structure) below. |
| **Azure DevOps Pipelines** | Chosen as the CI target to demonstrate pipeline design; suites can be selected individually via boolean parameters at trigger time. |
| **Allure** | Richer, more navigable reports than plain JUnit/HTML — especially valuable once a team is triaging failures across 100+ tests, not 20. |

## Project Structure

```
funda-smoke-tests/
├── pages/                      # Locators + actions only — no assertions
│   ├── base_page.py
│   ├── home_page.py
│   ├── search_results_page.py
│   ├── property_detail_page.py
│   └── components/
│       ├── price_filter.py
│       └── cookie_banner.py
│
├── models/                     # Plain data classes — no Playwright, no I/O
│   ├── listing.py
│   └── price_range.py
│
├── utils/                      # Pure helper functions
│   ├── text_parsing.py
│   └── allure_helpers.py
│
├── testdata/                   # Static fixtures / parametrize inputs
│   ├── search_terms.py
│   └── price_boundaries.py
│
├── tests/                      # Test logic — orchestrates pages + models + assertions
│   ├── test_homepage.py
│   ├── test_search.py
│   ├── test_map.py
│   ├── test_filters.py
│   └── test_property_detail.py
│
├── conftest.py
├── pytest.ini
├── requirements.txt
├── .env.example
└── azure-pipelines.yml
```

**Why this split:** at 5 suites a single `HomePage` class holding every locator
is fine. At ~200 tests it becomes an unmaintainable god-object. Separating
locators (`pages/`), data shape (`models/`), pure logic (`utils/`), and test
input (`testdata/`) from orchestration (`tests/`) means new suites can be added
by composing existing pieces instead of duplicating code — each layer has one
job and tests stay readable as the count grows.

## Test Suites

Each suite uses a different technique deliberately, to demonstrate range rather
than five copies of the same pattern.

| Suite | Marker | Technique | What it covers |
|---|---|---|---|
| Homepage | `homepage` | Basic smoke | Page load, navigation, search bar, cookie banner dismissal |
| Search | `search` | UI relevance assertion | Autocomplete suggestions for "Amsterdam" all contain "amsterdam" |
| Map | `map` | Network-level assertion | Map toggle triggers a real request to Google Maps that succeeds (the map iframe itself is hidden/non-deterministic, so this is the meaningful check) |
| Filters | `filters` | Parametrized boundary testing | Price filter validation across normal range, min-only, max-only, and min>max (which Funda flags with a live validation message) |
| Property Detail | `property_detail` | Data consistency check | Asserts the address/price/stats shown on a search result card match the same listing's detail page — a real class of bug (summary data drifting from full listing data) |

## Running Locally

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1        # Windows
pip install -r requirements.txt
playwright install chromium

cp .env.example .env              # set your own FUNDA_USER_AGENT

pytest -m homepage -v             # run one suite
pytest -m "homepage or search" -v # run several
pytest -v                         # run everything
```

Reports are written to `reports/report.html` and `allure-results/` after every
run. Tests run in parallel locally via `pytest-xdist` (`-n auto` in `pytest.ini`).

## CI/CD Pipeline (Azure DevOps)

`azure-pipelines.yml` exposes each suite as a boolean parameter — all default
to `true` — so any combination can be selected at trigger time instead of
always running everything:

- Builds a pytest `-m` marker expression dynamically from the selected booleans
- Installs Python, dependencies, and Playwright's Chromium
- Runs tests headless, in parallel
- Publishes JUnit results to the native Tests tab
- Publishes an Allure report as an embedded pipeline tab (via the official
  `PublishAllureReport@2` task), including a screenshot automatically
  attached to any failing test
- The `.env` secret (a custom user agent) is stored as a locked pipeline
variable, never committed — `.env` itself is gitignored

## Future Scaling (toward ~200 tests)

- Split `pages/search_results_page.py` further as more filter types get
  tested (currently only price; type/area/bedrooms would each get their own
  `components/` file)
- Add a `@pytest.mark.flaky` convention (or `pytest-rerunfailures`) for tests
  inherently coupled to real third-party ad-loading timing — document them
  rather than silently quarantining
- Extend the Allure failure hook to also capture the page URL and browser
  console errors, not just a screenshot — cheap now, valuable when triaging
  failures across hundreds of tests instead of a handful
- Move `testdata/` toward a small per-suite fixture file pattern if input
  volume grows significantly, so adding a new boundary case doesn't mean
  touching test logic
- Consider Azure DevOps parallel jobs (not just `pytest-xdist` within one
  agent) once suite count makes single-agent runtime impractical
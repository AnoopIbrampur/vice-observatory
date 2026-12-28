# Vice Observatory

An independent GTA VI launch-attention observatory, built from public Wikimedia pageviews and source-linked publisher announcements. No paid APIs or API keys.

**Status:** Launch release. The 28 December 2026 snapshot holds **20 series** and **4,592 daily observations**. **855 historical predictions** are scored retrospectively, plus **45 for GTA VI**, kept separate. **107 tests**, CI on two Python versions, and a public live demo.

**[Daily GitHub Pages mirror](https://anoopibrampur.github.io/vice-observatory/)** · **[Live dashboard](https://vice-observatory-anoop.poeticskink11.chatgpt.site)** (public, no login required) · **[Case study](docs/CASE_STUDY.md)** · **[Architecture](docs/ARCHITECTURE.md)** · **[Portfolio copy](docs/PORTFOLIO_COPY.md)**

The source repository and hosted demo are public. Anonymous requests verified both pages and the source/analysis payload hashes without cookies or authorization. The static runtime is portable and requires no paid API key. See [deployment](docs/DEPLOYMENT.md) and [phase checkpoints](docs/PHASES.md).

[![Verify project](https://github.com/AnoopIbrampur/vice-observatory/actions/workflows/ci.yml/badge.svg)](https://github.com/AnoopIbrampur/vice-observatory/actions/workflows/ci.yml)

![GTA VI launch section of the dashboard](docs/screenshots/launch-desktop.jpg)

## Open the dashboard locally

```sh
python3 -m http.server 8765 --bind 127.0.0.1 --directory dist
```

Open [http://127.0.0.1:8765/](http://127.0.0.1:8765/) in a modern browser. No build, npm install, API key, or paid service is needed. Serve over localhost or HTTPS; opening the HTML with `file://` is unsupported.

The interface includes shareable event investigations with 29-day context charts, fixed before/after summaries, publisher evidence and nearby events; 26 sourced events with searchable type/status filters and window coverage, an exact-title identity audit, daily publication history, and time-window filters, daily/mean views, keyboard date inspection, raw/indexed launch comparisons, release selectors, a source-linked event timeline, data tables, shareable views, methodology, and downloads. See [Phase 3 verification](docs/PHASE_3.md) and [design decisions](docs/DESIGN.md).

## Reliability and operating workflows

GitHub CI actually passes on Python 3.11 and 3.13 with Node 22. It checks unit tests, source/analysis replay, all versioned downloads, static payload budgets, and loopback HTTP serving without requiring Wikimedia access. Daily publication at 12:23 UTC uses an isolated candidate, full checks, GitHub commits and GitHub Pages deployment. Failed acquisition retains the last good observations and records the failure. The Sites demo reads this same publication, with an explicit verified bundled fallback. A separate manual workflow still offers a candidate artifact. See [Phase 4 evidence](docs/PHASE_4.md) and [workflow operations](docs/WORKFLOWS.md).

## The question

How does attention change around GTA VI announcements and launch, and how does its launch window compare with other major releases?

The measured signal is daily **English Wikipedia article pageviews**, not sales, unique people, sentiment, or active players. Event annotations describe timing; they do not establish causation. GTA VI launched on 19 November 2026, verified from the [publisher announcement](https://ir.take2games.com/node/32696/pdf).

## What is included

- An interactive attention explorer with daily values, trailing averages, verified event annotations, and accessible data tables.
- Release-aligned historical comparisons in raw and indexed units.
- Downloadable data, source provenance, freshness reporting, and reproducible analysis.
- An evaluation of simple past-only forecasting baselines, including failures.

See the [full project plan](PROJECT_PLAN.md), [source audit](docs/SOURCE_AUDIT.md), [data contract](docs/DATA_CONTRACT.md), and [Phase 1 verification report](docs/PHASE_1.md).

## Findings so far

- **Launch day was enormous.** GTA VI's article drew **750,227 views** on 19 November 2026, **27.8 times** its fixed pre-launch baseline of 26,989 a day.
- **The launch week was the busiest here, but the jump was mid-pack.** It averaged **372,699 views a day**, the most of 19 original launches. That is **140.9%** above the week before, which ranks **8th** (range 72.6% to 231.4%). 18 November alone drew 519,632 views, which lifts the "before" average. That window was fixed in advance and has not been moved. The ranking was added after the results were known.
- A yesterday-only predictor has lower full-window MAE than a trailing-week mean in all 19 historical evaluation windows. The weekly mean does better in the three-day GTA V re-release regime; the [full findings report](docs/FINDINGS.md) includes that exception and all per-game scores.
- On GTA VI itself, yesterday's count also wins: WAPE **28.7%** versus **62.8%** over 45 of 45 fixed targets, and in all three regimes. This was scored after the counts were known and never enters the historical figures.

The original rules and expanded cohort were fixed before their respective benchmark computations in the [analysis protocol](docs/ANALYSIS_PROTOCOL.md). See [Phase 2 verification](docs/PHASE_2.md). A [dated amendment](docs/ANALYSIS_PROTOCOL.md#amendment--2026-12-28--gta-vi-launch-window) covers the GTA VI scores. All scores are retrospective; none is a forecast made in advance.

**Data gap:** daily publication began failing on 17 November 2026. Launch-period counts were retrieved from Wikimedia on 28 December, not collected day by day. See [what broke and what changed](docs/OPERATIONS.md#publication-outage-from-17-november-2026).

## Run and reproduce

Requirements: **Python 3.11+** and **curl** on your PATH. No pip packages, API keys, account, or paid services are required. curl uses verified TLS and your system's certificate trust store.

```sh
git clone https://github.com/AnoopIbrampur/vice-observatory.git
cd vice-observatory

# Tests use isolated synthetic fixtures and committed real snapshots, without network access.
python3 -m unittest discover -s tests -v

# Dashboard state and snapshot-integrity tests (Node 22+, no npm packages).
node --test tests/dashboard.test.mjs

# Verify the committed real-data snapshot without network access.
python3 -m scripts.pipeline verify

# Recompute and verify analysis from that exact snapshot, without network access.
python3 -m scripts.analysis build
python3 -m scripts.analysis verify
python3 -m scripts.publication record
python3 -m scripts.title_audit verify

# Validate startup/download integrity and payload budgets without external APIs.
python3 -m scripts.check_release

# Exercise actual HTTP serving on a short-lived local loopback server.
python3 -m scripts.smoke_http

# Rebuild identical JSON/CSV from preserved responses into a separate directory.
python3 -m scripts.pipeline replay --output /tmp/vice-observatory-replay

# Optional: acquire a new snapshot using real network requests.
python3 -m scripts.pipeline refresh --as-of 2026-11-11
```

Without `--as-of`, refresh uses the current UTC date and requests only earlier days. A recent day may not yet be published by Wikimedia; incomplete source responses are never filled with zero. The daily publication falls back to the last complete day, up to three days earlier; a longer or interior gap fails. See [operations](docs/OPERATIONS.md) for failure recovery and refresh behavior.

## Inspect the data

[`data/current.json`](data/current.json) is the current version pointer. Its `dataset`, `csv`, `health`, and `manifest` fields resolve relative to `data/`. Each references an immutable snapshot directory. The dashboard loads browser-ready copies in `dist/data/` and `dist/analysis/` and verifies their hashes and matching source identities before display.

- `data/raw/`: exact Wikimedia response bytes, named by SHA-256.
- `data/receipts/`: request URLs, requested intervals, acquisition times, selected response headers, and payload checksums.
- `data/snapshots/`: versioned manifest, validated dataset, CSV, and coverage report.
- `config/`: explicit article identities, release dates, source evidence, and event status.
- `scripts/pipeline.py`: collection, validation, atomic publication, and offline replay.
- `tests/`: fault injection and end-to-end checks for provenance and safe publication.

[`analysis/current.json`](analysis/current.json) points to derived JSON, release-aligned CSV, per-day prediction CSV, the exact analysis protocol, and the findings report. Resolve its `files` paths relative to `analysis/`. Each analysis manifest records the source snapshot, protocol hash, and analysis-code hash; a source refresh makes previous analysis stale until rebuilt. Browser-ready copies live in `dist/analysis/`.

Initial snapshot: GTA VI from November 1, 2023 through November 10, 2026 (1,106 days), and 181-day historical windows for GTA V's 2022 console re-release, Red Dead Redemption 2, and Cyberpunk 2077. No GTA VI launch-day or post-launch observation is fabricated.

The daily workflow refreshes the data and deploys GitHub Pages. The separate Sites demo reads that published data, but changes to its interface still need their own deployment.

## Sources and credit

Pageviews are provided by the [Wikimedia Analytics API](https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/), whose data is available under CC0 1.0. Code is MIT-licensed. Publisher announcements are linked as evidence; their text and artwork are not republished as project assets. This is an independent portfolio project by [Anoop Ibrampur](https://anoopibrampur.github.io/), unaffiliated with Rockstar Games, Take-Two Interactive, CD PROJEKT RED, or Wikimedia.

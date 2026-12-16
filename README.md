# Branch Cash Denomination Planner

**Decision:** should a branch hold back specific banknotes for later higher-priority demand? In the synthetic demonstration, setting a reserve of 45 notes **per branch/day/denomination** shifts 96,049 filled notes from routine to critical demand, with no change in overall fills (380,880) or ending inventory (53,652). Critical notes filled rise from 31,927 to 127,976. This is a capacity trade-off, not a demand forecast or a recommendation to adopt the scenario.

[Open interactive demo](https://rpate2000.github.io/branch-cash-denomination-planner/) · [Policy engine](model.js) · [Full audit](audit.json)

![Comparison of synthetic routine and critical fulfillment under arrival order and 45-note reservation](preview.svg)

## Why it matters

A branch can have enough cash value in aggregate and still not have the correct mix of notes. Rather than treating all denominations as interchangeable, this simulator evaluates each denomination separately. This synthetic study illustrates cash operations, controls, auditable prioritization, and scenario analysis; it is not an employer project or proof of professional branch-cash management.

## Policy

Each branch, day, and banknote denomination owns a separate inventory. Starting stock varies by branch, day, season, and denomination. Routine demand arrives first; priority demand is the later wave. The arrival-order scenario has reserve 0. Reservations constrain the first wave; priority demand then draws from what remains; after that, routine backfill consumes any spare stock. Every group reconciles to opening notes = routine fulfilled + critical fulfilled + ending stock. No substitution, indivisible whole-withdrawal logic, deposits/replenishment, or priority-class validation is modeled. In particular, partial note fulfillment is possible, secondary customer wait time is not modeled, and the labels do not imply real customer characteristics.

## Data and regeneration

- Fixed seed **171221** plus modeled day, using NumPy's default RNG. Data uses synthetic region, branch number, working season, slot, requested denomination, wave, and notes requested.
- One primary fact per branch, modeled day, and arrival slot: **100 branches × 365 days × 180 slots = 6,570,000 unique requests**. Demand and wave mix vary with region, season, and slot. Requested notes are positive integers and are never duplicated to pad size.
- Joined stock grain: branch × day × denomination, 109,500 logical stock groups. The full audit performs 328,500 conservation checks (three policies each group); independently aggregates with bincount and direct indexed addition; checks branch/slot uniqueness within each day, transaction-count parity; reports 35,501,802 requested notes and 683,618,420 illustrative currency units.
- Browser companion is a deterministic subset: every fifth branch and every seventh modeled day, all three denominations, **3,180** branch/day/denomination groups. Generated aggregates, not the full request-level corpus, are shipped to the browser. No employer/customer data.

```sh
python -m pip install -r requirements.txt
python generate.py --write  # regenerates audit.json and data.js
node test_model.js
npm install --no-save playwright
CHROMIUM=/usr/bin/chromium node test_browser.js
python -m http.server 8000  # visit localhost:8000
```

The deterministic generator reproduces the complete transaction population by calling `batch(day)` for each day. It streams one modeled day at a time rather than storing a multi-million-row file. `DEMO_URL` can point the browser-test script at a deployed demo. If Chromium is installed elsewhere, set `CHROMIUM` to its executable.

## Evidence map

| Capability | Working evidence |
|---|---|
| Synthetic data, temporal grain, audit | `generate.py`, `audit.json`; independent aggregation/conservation |
| Cash inventory and policy simulation | `model.js`, `test_model.js`; exact integer allocations and backfill |
| Visual communication | `index.html`, `preview.svg`; each stack labels exact note counts and whether reserve changed |
| UAT and controls | `test_browser.js`; scope and policy, keyboard/reduced-motion, mobile/desktop, CSV parity |

### Verification

The model suite covers 900 region/season/policy/supply/demand combinations plus explicit baseline, empty and hand-calculated backfill fixtures. The browser suite verifies 320, 390 and 1440 pixel layouts, two independent inputs in combination, chart/CSV alignment, downloadable CSV, and keyboard reset.

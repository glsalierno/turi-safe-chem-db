# TURI Safe Chem DB

On-demand chemical hazard and safer-solvent screening: enter a CAS number, get identity, GHS/physchem, expert or automatic TURI hazard scores, and optional SDS or Hansen enrichment.

Landing page: [turi-safe-chem-db site](https://glsalierno.github.io/turi-safe-chem-db/) (published from `site/` once GitHub Pages is enabled).

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Capabilities CI](https://github.com/glsalierno/turi-safe-chem-db/actions/workflows/capabilities-ci.yml/badge.svg)](https://github.com/glsalierno/turi-safe-chem-db/actions/workflows/capabilities-ci.yml)

Research software from **TURI / UMass Lowell**. This repository’s code is MIT-licensed. Licensed third-party tools (HSPiP binaries and `.sofx` libraries) are **not** redistributed here.

<!-- TODO: confirm whether a screenshot of the DoSS UI (port 8502) can be added under docs/ -->

## What it does

| Capability | Notes |
|------------|--------|
| Single-CAS lookup (Streamlit, port **8502**) | `python scripts/run_doss_streamlit.py` or `streamlit run apps/doss_ondemand/app.py --server.port 8502` |
| Searchable chemical picker | Bundled lookup covers **1,254** CAS; free-text CAS works for chemicals outside that set |
| Batch CAS mode + CSV download | Yes |
| Expert and automatic TURI hazard scores | Six science categories (Acute, Chronic, Ecological, Fate & Transport, Atmospheric, Physical), each 0–10; **overall = max** of those six (Process / Life Cycle are not in the overall). Bundled `data/p2oasys_score_lookup.sqlite`. Optional expert CSV overlay (`data/priority_expert_p2oasys_scores.csv`, sidebar toggle). Override the database path with `P2OASYS_SCORE_LOOKUP_DB`. |
| PubChem identity / physchem / GHS / NFPA | Throttle-hardened client with disk cache |
| CAMEO Chemicals NFPA 704 | Bundled `data/cameo_nfpa.sqlite` (~970 CAS) plus optional full desktop DB via `CAMEO_SQLITE`; sidebar toggle, default ON |
| Fisher and TCI SDS enrichment | Optional, on-demand, best-effort (live HTTP may be blocked) |
| HSPiP D/P/H/RER | Optional local `.sofx` and/or licensed CLI; not shipped |
| HSP-predicted glove polymer screen | Not a breakthrough-time claim; curated SDS glove material wins when present |

Every advertised capability is listed in [`CAPABILITIES.md`](CAPABILITIES.md) and checked by `tests/test_capabilities.py`.

## Quick start

Python **3.10+** (3.11–3.13 tested). Network access is required for live PubChem / Fisher / TCI calls. The bundled score database works offline.

```bash
git clone https://github.com/glsalierno/turi-safe-chem-db.git
cd turi-safe-chem-db
python -m venv .venv
# Windows:  .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
# optional, so `packages.*` imports resolve without PYTHONPATH:
# pip install -e .

python scripts/run_doss_streamlit.py
```

Open http://localhost:8502

Port **8502** is intentional: it avoids clashing with other Streamlit apps on 8501.

Without an editable install, set `PYTHONPATH` to the repository root.

Developer tests:

```bash
pip install -r requirements-dev.txt
# optional RDKit, only for vendors/cas_to_hspip CLI canonicalization — prefer conda:
# conda install -c conda-forge rdkit
PYTHONPATH=. pytest
PYTHONPATH=. python -m packages.capability_report
```

Last clean local run on this tree: **`307 passed, 16 skipped`** (`pytest` with `PYTHONPATH=.`).

### TURI coworkers (no Git required)

The **Teams pack** (`TURI-SafeChemDB-TeamsPack`) is the supported coworker install: sync the folder and use the pack’s `README_START_HERE.md` / `run_doss.bat` (also port 8502). This GitHub repository is the source of truth for developers. See [docs/TEAMS_DEPLOY.md](docs/TEAMS_DEPLOY.md) and [docs/START_HERE_TEAMS.md](docs/START_HERE_TEAMS.md).

## Example (one CAS)

1. Launch the app as in Quick start.
2. Pick **Acetone** from the searchable list, or enter CAS **`67-64-1`**.
3. You should see PubChem identity and GHS/physchem when the network is up.
4. From the bundled score database (offline), acetone resolves as an **expert** TURI hazard score with **overall 8** (max of the six science categories). Automatic scores, when used, are labelled with source `auto` and are **never averaged** with expert scores — expert CSV overlay wins first, then SQLite expert rows, then SQLite auto.
5. Missing evidence stays blank or is marked with an explicit gap such as `needs_HSPiP`. Values are never invented. HSP glove flags are labelled **HSP-predicted**.

Offline check (no Streamlit required):

```bash
PYTHONPATH=. python -c "from packages.p2oasys_core.lookup import resolve_p2oasys; print(resolve_p2oasys('67-64-1', expert_df=None))"
# -> {'overall': '8', 'source': 'expert', 'detail': 'sqlite:p2oasys_score_lookup.sqlite', 'name': 'Acetone'}
```

CSV export uses a DoSS-compatible column layout.

## TURI hazard scorer

`packages/p2oasys_scorer/` computes TURI hazard scores from hazard evidence, using the bundled TURI Hazard Matrix (`Hazard Matrix Group Review 9-19-23.xlsx`). Scorer version: `p2oasys_scorer_v6.9_ecosar_gapfill` (module names are unchanged for now).

```python
from packages.p2oasys_scorer import (
    load_p2oasys_matrix,
    compute_p2oasys_scores,
    compute_p2oasys_scores_with_trace,
    SCORER_VERSION,
)

matrix = load_p2oasys_matrix(DEFAULT_MATRIX_PATH)          # bundled matrix
scores = compute_p2oasys_scores(hazard_data, matrix)
scores, trace = compute_p2oasys_scores_with_trace(hazard_data, matrix)  # with audit trail
```

- **Aggregation:** subcategory and category scores use the mean of the two highest values (not the max), as on the TURI site.
- **34 automatic subcategories:** Acute 9, Chronic 7, Ecological 2, Fate 3, Atmospheric 4, Physical 9.
- **Decision trace:** every score lists its evidence, rejected candidates and the matrix rule used.
- **pH heuristic:** U-shaped pH scoring from experimental or OPERA pKa, or functional-group SMARTS.

**Bundled data:** the TURI Hazard Matrix, IARC / ODP / GWP / HAP lookup CSVs, a CAMEO NFPA SQLite and IPCC GWP tables.

`packages/auto_p2oasys/` returns **expert scores** from the bundled score database when a chemical has them, and otherwise falls back to the automatic pipeline (PubChem, CAMEO, CompTox, IUCLID, SDS and prediction adapters) and the scorer above.

## Configuration

| Variable | Purpose |
|----------|---------|
| `P2OASYS_SCORE_LOOKUP_DB` | Override path to the bundled score-lookup SQLite (default `data/p2oasys_score_lookup.sqlite`) |
| `P2OASYS_MATRIX_PATH` | Override path to the TURI Hazard Matrix Excel (default: bundled in `packages/p2oasys_scorer/data/`) |
| `P2OASYS_DATA_DIR` | Override the scorer's lookup-table directory (IARC, ODP/GWP, HAP CSVs) |
| `EXPERT_P2OASYS_CSV` | Optional expert CSV overlay (not loaded until the sidebar checkbox or an upload) |
| `HSPIP_PATH` / `HSPIP_EXE` | HSPiP install dir or `HSPiP.exe` (sidebar also prompts). Placeholder: `<YOUR_HSPIP_INSTALL>` |
| `HSPIP_DATA` / `HSPIP_DATA_DIR` | Directory of licensed HSPiP `.sofx` libraries |
| `DOSS_ENABLE_FISHER` | Default for the Fisher SDS sidebar toggle (`1`/`0`; default on) |
| `CAMEO_SQLITE` | Optional path to a full CAMEO Chemicals `cameo.sqlite` (default: bundled `data/cameo_nfpa.sqlite`) |
| `PUBCHEM_MIN_INTERVAL_S` | Minimum seconds between PubChem requests (default `0.35`) |
| `PUBCHEM_MAX_RETRIES` | Max retries on 429/503 (default `5`) |
| `PUBCHEM_CACHE_DIR` | PubChem cache directory (default `data/cache/pubchem/`) |
| `PUBCHEM_CACHE_MAX_AGE_S` | Cache TTL in seconds (default `86400`) |
| `PYTHONPATH` | Repository root, if you did not `pip install -e .` |

The in-app **HSPiP setup** section can also persist paths to `config/hspip_path.txt` (gitignored) and `~/.turi-safe-chem-db/hspip_path.txt`.

The names above are the current environment-variable identifiers in this repository. <!-- TODO: if these names are ever changed to drop the historical mark, document the new names and a compatibility alias. -->

## IUCLID Dossier Access (Optional)

The `packages/iuclid_core` package provides optional access to **ECHA REACH Study Results** dossiers (IUCLID 6 `.i6z` format) for measured toxicological and physicochemical data.

### What it extracts

| Endpoint Type | Data |
|--------------|------|
| Acute toxicity | Oral/dermal LD50, inhalation LC50 (mg/kg bw, ppm) |
| Aquatic toxicity | Fish/daphnia/algae LC50/EC50 (mg/L) |
| Repeated-dose | NOAEL/LOAEL oral/inhalation (mg/kg bw/day) |
| Physicochemical | Flash point (°C), vapour pressure (mm Hg), log Kow, BCF |
| Biodegradability | Ready biodegradation % |

### Configuration

| Variable | Purpose |
|----------|---------|
| `IUCLID_ENABLED` | `true`/`false`/`auto` (default: auto — enabled if source exists) |
| `IUCLID_DOSSIER_SOURCE` | Path to extracted dossiers folder or bulk `.zip` |
| `IUCLID_DOSSIER_INDEX` | Path to ECHA `dossier_info*.xlsx` or prebuilt `.sqlite` index |
| `IUCLID_FORMAT_DIR` | Path to IUCLID format pack (for phrase labels; optional) |
| `IUCLID_CACHE_DIR` | Cache location (default: `~/.turi-safe-chem-db/iuclid_cache/`) |

Legacy aliases supported: `OFFLINE_LOCAL_ARCHIVE`, `OFFLINE_DOSSIER_INFO_XLSX`.

### Obtaining ECHA data

The REACH Study Results bulk download (~10 GB, ~27k dossiers) must be obtained directly from ECHA:
https://iuclid6.echa.europa.eu/reach-study-results

1. Accept the ECHA terms in a browser
2. Download and extract (or point at the `.zip` directly)
3. Set `IUCLID_DOSSIER_SOURCE` to the folder/zip path
4. Optionally set `IUCLID_DOSSIER_INDEX` to the included `dossier_info*.xlsx`

**This data is NOT included in the repo** — only synthetic test fixtures are committed.

### Cache building

```bash
# Build cache for the TURI hazard-scored universe (~1,255 CAS)
python -m packages.iuclid_core.cache build --scope universe

# Build from a custom CAS list
python -m packages.iuclid_core.cache build --cas-list my_cas.txt

# Check cache status
python -m packages.iuclid_core.cache status
```

### When not configured

A single clear log message is emitted: `"IUCLID disabled: IUCLID_DOSSIER_SOURCE not set"`. The package never fails silently.

### Attribution

When using ECHA REACH Study Results data, cite ECHA as the source per their legal notice. The data is **not for REACH registration purposes**.

## Outputs

- On-screen assessment for one or many CAS numbers.
- CSV download in the DoSS-shaped spreadsheet layout.
- Optional SDS-derived NFPA, physchem, glove notes, and lab $/kg when Fisher/TCI enrichment succeeds.
- Optional Hansen D/P/H/RER when HSPiP data or CLI is configured.

**Source rules:** never invent hazard scores, NFPA digits, prices, or Hansen parameters. Lab/bulk cost columns are **$/kg**, or `-` when unknown. NFPA Health/Flame use a precautionary max across Fisher / TCI / PubChem (see **NFPA Source**). Glove HSP flags are **HSP-predicted**, not breakthrough times. Automatic TURI hazard scores are labelled separately from **expert scores** (`source` is `expert` or `auto`); the two are never averaged, and expert values take precedence.

## CAMEO Chemicals (NFPA 704)

Local NOAA/EPA data — **not** a scrape of [cameochemicals.noaa.gov](https://cameochemicals.noaa.gov).

- Bundled extract: `data/cameo_nfpa.sqlite` (~970 CAS with diamonds; preferred non-mixture row per CAS)
- Optional full desktop DB: install [CAMEO Chemicals 3.1.0](https://www.epa.gov/cameo/cameo-chemicals-software) and/or set `CAMEO_SQLITE`
- Sidebar toggle **CAMEO Chemicals NFPA (local)** (default ON); ratings merge with Fisher/TCI/PubChem via precautionary max

## PubChem Bulk Index (Offline/High-Volume)

For high-volume CAS lookups or offline operation, build a local index from PubChem's FTP bulk files. This provides:
- **Offline mode** (`PUBCHEM_OFFLINE_MODE=1`): No network calls, uses only local data
- **Reduced API load**: Checks bulk index first, falls back to API on miss
- **GHS/NFPA from LCSS**: Hazard data from Laboratory Chemical Safety Summaries

### Bulk Files Indexed

| File | Purpose | Size | Required |
|------|---------|------|----------|
| `CID-Identifiers.tsv.gz` | CAS → CID (PRIMARY, official) | ~50 MB | Yes |
| `CID-Synonym-filtered.gz` | CAS → CID (FALLBACK) | ~600 MB | Yes |
| `CID-LCSS.xml.gz` | GHS, NFPA, flash point, IARC | ~456 MB | Yes |
| `CID-SMILES.gz` | CID → SMILES | ~3.5 GB | Optional |
| `CID-Title.gz` | CID → compound name | ~2.5 GB | Optional |
| `CID-InChI-Key.gz` | CID → InChI key | ~4 GB | Optional |

**Core files:** ~1.1 GB compressed + ~300 MB SQLite index
**Full index:** ~11 GB compressed + ~2 GB SQLite index

### CLI Commands

```bash
# Core files only (~1.1 GB download)
python -m packages.doss_core.pubchem_bulk build

# Include optional large files (~11 GB download)
python -m packages.doss_core.pubchem_bulk build --full

# Restrict index to specific CAS list (much smaller)
python -m packages.doss_core.pubchem_bulk build --cas-file expert_cas.txt

# Check and update if stale (>30 days old)
python -m packages.doss_core.pubchem_bulk refresh

# Show index status and statistics
python -m packages.doss_core.pubchem_bulk status

# Look up a CAS number (for testing)
python -m packages.doss_core.pubchem_bulk lookup 67-64-1

# Remove all bulk data
python -m packages.doss_core.pubchem_bulk clear --yes
```

### Environment Variables

| Variable | Purpose |
|----------|---------|
| `PUBCHEM_BULK_DIR` | Override bulk data directory (default `~/.turi-safe-chem-db/pubchem-bulk/`) |
| `PUBCHEM_DISABLE_BULK` | Set to `1` to skip bulk lookup entirely |
| `PUBCHEM_OFFLINE_MODE` | Set to `1` to block ALL live PubChem calls |

### CAS → CID Resolution

199 of 1,228 expert CAS numbers map to multiple PubChem CIDs. Resolution rules:
1. Prefer CID from `CID-Identifiers` (official registry) over synonyms
2. Among same-source candidates, prefer lowest CID (parent compound)
3. All candidates stored; `cid_ambiguous` flag set when multiple found

### LCSS Data Coverage

From `CID-LCSS.xml.gz` (257,169 records, validated identical to live for 44/44 tested):
- ✅ GHS H/P codes, signal word, pictograms
- ✅ NFPA Health/Fire/Reactivity
- ✅ Flash point, vapor pressure, IARC
- ❌ **LD50 (Toxicity Data)** — NOT in LCSS, differs ~1 in 6 vs live
- ❌ **LC50/Aquatic (Ecotoxicity)** — NOT in LCSS, mostly lost

### Source Flags (Never Silently Blank)

Results include explicit provenance flags:
- `pubchem_source`: `"api"`, `"ftp_lcss"`, or `"ftp_bulk"`
- `toxicity_sections`: `"present"` (API) or `"absent"` (LCSS lacks LD50/LC50)

### Important Notes

- **Bulk files NOT committed to git** — stored in user data directories
- **Streaming parser:** Multi-GB files processed line-by-line with bounded memory
- **Offline mode does NOT write to HTTP cache** — keeps caches honest
- See [CAPABILITIES.md](CAPABILITIES.md) for full capability matrix

## Limits

- HSPiP.exe, CLI licenses, and `.sofx` libraries are not included. Obtain HSPiP yourself from [hansen-solubility.com](https://www.hansen-solubility.com/HSPiP). Close the HSPiP GUI before using the CLI.
- Live Fisher/TCI access is best-effort (network and bot-protection dependent). TCI may return Akamai / 403.
- PubChem is rate-limited; after retries the UI reports a throttle and batch scripts stop rather than continuing to fire requests.
- Automatic scores and HSP glove flags are not a substitute for expert review. This is research software.

## Citation

If you use this tooling in publications or internal reports, please cite the software via [`CITATION.cff`](CITATION.cff), or acknowledge:

> Toxics Use Reduction Institute (TURI), University of Massachusetts Lowell — TURI Safe Chem DB / DoSS on-demand.

Maintainer: [glsalierno](https://github.com/glsalierno).

<!-- TODO: add a Zenodo DOI when this tree is archived. -->

## License

- **Code** in this repository: **MIT** — see [LICENSE](LICENSE).
- **HSPiP exclusion:** HSPiP software, CLI licenses, and `.sofx` data libraries are NOT covered by this MIT license. Obtain them separately from Hansen Solubility / HSPiP. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
- **Third-party terms** still apply: PubChem (NCBI), HSPiP (Hansen Solubility), Fisher / TCI websites.

## Capability Registry

Every feature is tracked in the **capability registry** to prevent silent feature loss:

```bash
# Show status of all capabilities
python -m packages.capability_report
```

Output shows ACTIVE, DISABLED, MISSING_DATA, or TODO for each capability, with env vars to configure.

| File | Purpose |
|------|---------|
| `capabilities.yaml` | Machine-readable registry with modules, tests, env vars |
| `CAPABILITIES.md` | Human-readable capability documentation |
| `tests/test_capabilities.py` | One test per capability |
| `packages/capability_config.py` | Centralized config (no hard-coded paths) |
| `docs/PORTING_CHECKLIST.md` | Version/release guidelines |

See [CAPABILITIES.md](CAPABILITIES.md) for the full capability list.

## Docs

- [docs/INSTALL.md](docs/INSTALL.md)
- [docs/HSPiP_CLI.md](docs/HSPiP_CLI.md)
- [docs/TEAMS_DEPLOY.md](docs/TEAMS_DEPLOY.md)
- [docs/PORTING_CHECKLIST.md](docs/PORTING_CHECKLIST.md)
- [PACKAGING_NOTES.md](PACKAGING_NOTES.md)
- [CAPABILITIES.md](CAPABILITIES.md)

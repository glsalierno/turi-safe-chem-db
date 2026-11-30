# data/

Small **seed** files and bundled score-lookup sqlite DBs:

| File | Role |
|------|------|
| `priority_cas_list.txt` | Priority solvent CAS list |
| `priority_expert_p2oasys_scores.csv` | 62-set expert scores (Auto6 maxes; CSV overlay; wins over sqlite) |
| `p2oasys_score_lookup.sqlite` | Harvest expert + automatic TURI hazard scores / subcategory lookup (~1,250 CAS) |
| `p2oasys_harvest.sqlite` | Canonical harvest pages 1–101 split (single-CAS chosen; mixtures parked) |
| `fisher_catalog_by_cas.csv` | Fisher part numbers / product URLs |
| `priority_solvents_queue.csv` | Queue metadata for batch runs |
| `cameo_nfpa.sqlite` | Slim CAMEO Chemicals 3.1.0 NFPA 704 extract (one preferred row per CAS) |

## Do not commit here

- Raw harvest page CSVs / GHaz* trees
- `*.sofx`, HSPiP binaries
- Runtime SQLite caches (`cache/*.db`)
- PubChem response cache (`cache/pubchem/*.json`) — auto-created, gitignored
- Batch report CSVs with hundreds of rows (keep locally)

Override paths with `EXPERT_P2OASYS_CSV`, `P2OASYS_SCORE_LOOKUP_DB`, `HSPIP_DATA`.

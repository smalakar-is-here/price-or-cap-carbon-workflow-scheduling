# Third-party programs and data

| Source | Files here | Terms |
|---|---|---|
| CaWoSched, commit dfc8e49, github.com/KIT-EAE/CaWoSched | `pilot15_code/CaWoSched_dfc8e49.tar.gz`, unchanged; benchmark cases derived from its workflows and power profiles | MIT, Copyright (c) 2025 KIT-EAE; licence text inside the archive |
| CWM, commit 50e9ef5, github.com/KIT-EAE/CWM | `pilot15_code/CWM_50e9ef5.tar.gz`, unchanged | MIT, Copyright (c) 2026 Dominik Schweisgut; licence text inside the archive |
| SMARD electricity market data: Bundesnetzagentur, SMARD.de | Carbon intensity for German control areas, computed by us from generation by source, in the `.npz` files and result files | CC BY 4.0, credit "Bundesnetzagentur \| SMARD.de" |
| EIA-930 hourly generation: U.S. Energy Information Administration, eia.gov | Carbon intensity for PJM, ERCOT and CAISO, computed by us from generation by source, in the `.npz` files and result files | U.S. government data, cited as a source |
| WfInstances, WfCommons project, github.com/wfcommons/WfInstances | `lite/wf/workflows.pkl` inside `locked_run/bundle.bin`: 29 workflows, converted (task graph, run times and file sizes, rescaled); result files refer to them | LGPL-3.0, https://www.gnu.org/licenses/lgpl-3.0.html |
| SPECpower_ssj2008 results, first quarter of 2025, spec.org | Published figures in `pilot15_code/cwm_spec.csv` | Cited as a source |
| Emission factors: Umweltbundesamt (Germany), EIA (United States) | Factors in the code | Cited as a source |

We changed the data as described in the article (selection of periods and areas, unit conversion, aggregation, gap handling). The providers do not endorse this work.

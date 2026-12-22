# Life Cycle Assessment (LCA) & Techno-Economic Analysis (TEA) Portfolio

**Author:** Ishan Garg | B.E. Chemical Engineering, Thapar Institute of Engineering & Technology  
**Focus:** Industrial Decarbonization, Energy Systems, Scope 3 Accounting, and Policy-Relevant Modeling  
**Tools:** openLCA, Python (NumPy, Pandas, Monte Carlo), Excel, LaTeX

---

## Portfolio Summary

| # | Project | Functional Unit | Key Findings | Tools & Standards | Report |
|---|---|---|---|---|---|
| **1** | **EV 2W Battery Pack LCA & TEA (LFP vs. NMC811)** | 1.0 kWh nominal pack (3.0 kWh scooter) | LFP cuts factory-gate GWP by **11.2%** (`69.88` vs. `78.71 kg CO₂e/kWh`), lifetime carbon by **57.4%**, and levelized storage cost by **64.9%** (`$0.045` vs. `$0.127/kWh`). | openLCA v2.7, IPCC 2021 (ISO 14067), GREET/BatPaC, BNEF 2026 | [View PDF](./01-ev-battery-lca-tea/ev_battery_lca_tea_report.pdf) |
| **2** | **Household Rice-Cooking Operational LCA (India)** | 1 kg raw rice cooked | Operational emissions span `0.2413` to `1.9189 kg CO₂/kg`; cooking control cuts emissions up to **50%**. Electric rice cookers beat LPG once India's grid drops below **`0.635 kg CO₂/kWh`**. | Python (Google Colab), Monte Carlo (10,000 runs), CEA Grid Data | [View PDF](./02-rice-cooking-operational-lca/rice_cooking_lca_paper.pdf) |
| **3** | **LPG-Based Domestic Cooking LCA (India)** | 1.0 MJ useful heat delivered | Harmonized base-case GWP100 is **`0.11144 kg CO₂e/MJ`** (62.5% efficiency; 90.6% direct combustion). Upgrading efficiency from 60% to 65% cuts GWP by **7.7%**. | openLCA, BAFU 2026 v1.1, ReCiPe 2016 Midpoint (H), ISO 14040 | [View PDF](./03-lpg-domestic-cooking-lca/lpg_domestic_cooking_lca_paper.pdf) |

---

## Repository Structure

* `01-ev-battery-lca-tea/` — Full research paper (PDF & `.tex`), openLCA Sankey diagrams, and reconciled BOM/TEA model.
* `02-rice-cooking-operational-lca/` — Full research paper (PDF & `.tex`) and Python/Colab Monte Carlo & sensitivity scripts.
* `03-lpg-domestic-cooking-lca/` — Full research paper (PDF & `.tex`) and openLCA Cradle-to-Use inventory model.

---

## Contact
Feel free to connect on [LinkedIn]((https://www.linkedin.com/in/ishan-garg-9b2074337/)) for collaborations, research discussions, or feedback.

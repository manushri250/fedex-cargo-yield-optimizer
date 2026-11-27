# FedEx Cargo Yield Optimizer

**Demand simulation · Capacity allocation · Dynamic pricing · Prescriptive analytics**

![Python](https://img.shields.io/badge/Python-3-blue) ![Pandas](https://img.shields.io/badge/Pandas-Analytics-purple) ![NumPy](https://img.shields.io/badge/NumPy-Simulation-blue) ![Opsium](https://img.shields.io/badge/Opsium_2026_|_IIT_Madras-Finalist-orange)

A Python-based decision-support prototype for air cargo revenue management. The system simulates regional cargo demand, allocates demand across fleet categories, introduces supplemental capacity using threshold-based rules, and evaluates load-factor-driven pricing against a flat-rate baseline.

**Competition:** Opsium 2026, IIT Madras — Finalist | **Team:** Silvercrest | **My contribution:** End-to-end technical development.

## Results at a glance

| Metric | Original competition scenario |
|---|---:|
| Simulated gross revenue uplift | **9.30%** |
| Baseline revenue | $12,403,392.41 |
| Dynamic pricing revenue | $13,557,396.40 |
| Reported incremental revenue | $1,154,003.97 |
| Simulated cargo volume | 3,646,684.85 lbs |
| Mean product-level load factor | 66.23% |
| Scenario horizon | 31 days (January 2025) |
| Regions / product categories | 4 / 8 |

![Revenue comparison](assets/revenue_comparison.png)

> These are original competition simulation results, not actual FedEx financial results or independently reproduced performance. Revenue uplift excludes operating costs and does not represent profit or ROI. Minor differences in totals arise from row-level rounding.

## Business problem

Air cargo capacity is time-sensitive inventory: unused capacity loses its selling opportunity when a flight departs. Static pricing and fixed capacity can limit revenue capture during demand peaks and leave capacity unused during quieter periods. This prototype explores how demand scenarios, supplemental capacity and bounded pricing rules can support operational and commercial decisions.

## System architecture

```mermaid
flowchart TD
    A[Scenario parameters] --> B[Demand simulator]
    B --> C[Regional demand CSV]
    C --> D[Demand shaper]
    D --> E[Allocated cargo CSV]
    E --> F[Dynamic yield engine]
    F --> G[Gold layer results]
    G --> H[Executive reporting]
    H --> I[Regional KPIs and revenue summary]
```

| Module | Responsibility |
|---|---|
| `src/demand_simulator.py` | Generate synthetic daily demand across regions and products |
| `src/demand_shaper.py` | Map products to fleet categories and allocate supplemental capacity |
| `src/final_engine.py` | Calculate load factors, pricing multipliers, revenue and recommendations |
| `src/executive_report.py` | Aggregate financial and operational indicators |

## 1. Demand simulation

The simulator creates 992 initial records (31 days × 4 regions × 8 products). It combines randomly generated base demand with regional, promotional, sentiment and sustainability factors.

$$W = B \times R \times (1+0.25P) \times (S/4) \times E$$

- Base demand `B`: random integer from 2,000 to 4,999.
- Regional multiplier `R`: 1.4 for AS-EU, 0.8 for OTHERS, 1.1 for TPAC and AS-ME.
- Promotion flag `P`: 1 on Friday and Saturday, otherwise 0.
- Sentiment `S`: randomly sampled from 3.0–5.0.
- Sustainability factor `E`: randomly sampled from 0.7–1.0.
- An additional 1.3× weekend multiplier applies to FICP and OTHERS on Saturday and Sunday.

This is a stochastic scenario generator, not a trained time-series forecasting model.

## 2. Fleet mapping and capacity allocation

| Fleet category | Products |
|---|---|
| P | IP, IPD, IPF |
| O | IE, IED, IEF, FICP |
| E | OTHERS |

For each date, region and fleet category, the engine compares total demand with 92% of the configured base capacity. When demand exceeds this threshold, a supplemental boost flight with 60% of base capacity is introduced. Demand is distributed 75% to the primary flight and 25% to the boost flight. Otherwise, all demand is assigned to the primary flight.

The implementation divides each flight's planned capacity equally among its mapped product categories. This is a heuristic allocation, not a capacity-constrained optimization solver.

## 3. Dynamic yield management

Product-level load factor is calculated as:

$$L = 100 \times \frac{\text{Allocated weight}}{\text{Planned product capacity}}$$

| Load factor | Pricing rule before clipping |
|---|---|
| L ≥ 92% | 1.15 + 0.02(L − 92) |
| 70% ≤ L < 92% | 1.02 + 0.003(L − 70) |
| 50% ≤ L < 70% | 1.00 |
| L < 50% | 0.96 − 0.004(50 − L) |

The multiplier is rounded to three decimals and bounded between **0.90× and 1.35×**. Baseline revenue is allocated weight multiplied by the configured product rate; scenario revenue is baseline revenue multiplied by the pricing multiplier.

![Dynamic pricing logic](assets/pricing_logic.png)

The engine also estimates unused pallet positions using a 140 lb weight proxy and produces UPSell, PROMO or STABLE recommendations. The proxy does not measure actual cargo volume or aircraft geometry.

## 4. Executive analytics

### Regional performance

| Region | Reported incremental revenue | Mean load factor |
|---|---:|---:|
| AS-ME | $348,210.77 | 68.65% |
| AS-EU | $327,875.36 | 65.07% |
| TPAC | $291,811.06 | 68.12% |
| OTHERS | $186,106.78 | 62.92% |

![Regional performance](assets/regional_performance.png)

### Pricing recommendations

| Strategy | Records | Share |
|---|---:|---:|
| Upsell | 600 | 41.1% |
| Stable | 427 | 29.3% |
| Promotion | 432 | 29.6% |

![Pricing strategy distribution](assets/pricing_strategy.png)

The distribution is calculated from the 1,459 records reported in the original executive summary, rather than the illustrative percentages in the competition slides. Records represent product-level recommendations, not unique flights or completed commercial transactions.

## Repository structure

```text
fedex-cargo-yield-optimizer/
├── assets/                    # Portfolio visualizations
├── data/
│   ├── flight_metadata.csv
│   ├── optimized_forecast.csv
│   └── regional_demand.csv
├── docs/
│   └── competition_presentation.pdf
├── outputs/
│   ├── executive_report.txt
│   ├── final_fedex_gold_layer.csv
│   └── regional_kpi_summary.csv
├── src/
│   ├── demand_simulator.py
│   ├── demand_shaper.py
│   ├── final_engine.py
│   └── executive_report.py
├── .gitignore
├── requirements.txt
└── README.md
```

## Running the original pipeline

Python 3 with Pandas and NumPy is required. Exact original dependency versions were not recorded.

**Use a separate working copy if you want to preserve the archived competition datasets and outputs.** The scripts write to fixed relative paths and may overwrite existing files, especially on case-insensitive filesystems such as Windows.

From the repository root:

```bash
python -m pip install -r requirements.txt
python src/demand_simulator.py
python src/demand_shaper.py
python src/final_engine.py
python src/executive_report.py
```

The original scripts generate `data/regional_demand.csv`, `data/optimized_forecast.csv`, `outputs/FINAL_FEDEX_GOLD_LAYER.csv`, `outputs/EXECUTIVE_ANALYTICS_REPORT.txt` and `outputs/REGIONAL_KPI_SUMMARY.csv`. Archived filenames differ in capitalization and, for the text report, naming. The simulator has no fixed random seed, so new runs will not necessarily reproduce the archived metrics. `flight_metadata.csv` is an archived artifact and is not read by the supplied pipeline.

## Methodology and scope

- **Synthetic demand:** No historical demand training, external sentiment feed or forecast accuracy validation is implemented.
- **Capacity:** The fixed boost-flight split does not guarantee feasible loads, available aircraft or SLA compliance.
- **Pricing:** Demand is held constant under price changes; elasticity, customer retention and competitive responses are not modelled.
- **Financial impact:** Supplemental flight costs, fuel, handling and margins are excluded. The pricing floor does not establish profitability.
- **Utilization:** Reported load factor is an unweighted mean of product-level records, not fleet-wide capacity-weighted utilization.
- **Volume:** The pallet proxy does not establish physical loading feasibility or revenue per cubic foot.
- **Reproducibility:** Original source algorithms and competition results are preserved; no rerun or independent validation has been performed for this portfolio update.

## Competition presentation

[View the original Silvercrest competition presentation (PDF)](docs/competition_presentation.pdf).

The presentation is retained as a historical competition artifact. It includes conceptual capabilities such as XGBoost/LSTM forecasting and volumetric optimization that are not implemented in the supplied Python code. This README describes the actual implementation and uses revenue uplift rather than ROI when reporting the original financial scenario.

## Technical competencies

Python · Pandas · NumPy · Stochastic simulation · Heuristic allocation · Revenue management · Dynamic pricing · Prescriptive analytics · Data pipelines · Executive KPI reporting

---

Independent student competition prototype. Not an official FedEx product or production deployment. Configured rates and capacities are scenario inputs; their correspondence to actual FedEx operations has not been verified.

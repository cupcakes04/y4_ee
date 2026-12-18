# Slide 1: Off-Grid Solar System for a Rural Health Centre

**Module:** EEEE3054 Renewable Energy Technologies (CW2)  
**Name & ID:** Nicholas Khor (`20617556`)  
**Assigned Coordinates:** $18.7^\circ\text{ N}, 29.6^\circ\text{ E}$ $\rightarrow$ **Chosen Village Site:** Dongola / Argo Island, Sudan ($19.16^\circ\text{ N}, 30.48^\circ\text{ E}$)

---

## 1. Daily Power Requirement

![Figure 1: Case Study Power Requirements](../assets/lectures/cw2_fig1_load.png)

---

## 2. Daily & Annual Energy Demand ($E = P \times t$)

| 4-Hour Time Block | Power Needed $P$ (kW) | Hours $t$ (h) | Energy $E = P \times t$ (kWh) | Supply Mode |
| :---: | :---: | :---: | :---: | :--- |
| **0 to 4** | $0.2$ | $4$ | $0.8\text{ kWh}$ | Night (Battery) |
| **4 to 8** | $1.0$ | $4$ | $4.0\text{ kWh}$ | Morning (Battery) |
| **8 to 12** | **$2.0$ (Peak)** | $4$ | **$8.0\text{ kWh}$** | **Daytime (Direct Sun)** |
| **12 to 16** | **$1.5$** | $4$ | **$6.0\text{ kWh}$** | **Daytime (Direct Sun)** |
| **16 to 20** | $0.5$ | $4$ | $2.0\text{ kWh}$ | Evening (Battery) |
| **20 to 24** | $0.2$ | $4$ | $0.8\text{ kWh}$ | Night (Battery) |
| **Total per Day** | **Peak = $2.0\text{ kW}$** | **$24\text{ h}$** | **$21.6\text{ kWh/day}$** | **Day: $14.0\text{ kWh}$ / Night: $7.6\text{ kWh}$** |

*Table 1: Daily energy demand calculated from Figure 1.*

- **Total Daily Energy:** $0.8 + 4.0 + 8.0 + 6.0 + 2.0 + 0.8 = \mathbf{21.6\text{ kWh/day}}$
- **Total Yearly Energy ($E_{\text{req}}$):** $21.6\text{ kWh/day} \times 365\text{ days} = \mathbf{7,884\text{ kWh/year}}$
- **Main Point:** **$14.0\text{ kWh}$ ($65\%$)** is used between **8 AM and 4 PM** when the sun is shining!

---

### What to Say (Speaker Notes)
- **Core Objective:** Off-grid renewable power design for a rural health centre in Northern Sudan.
- **Load Metrics:** Daily demand of **21.6 kWh/day** (7,884 kWh/year) with a peak load of **2.0 kW** (08:00–12:00).
- **Daytime Solar Alignment:** **14.0 kWh (65%)** consumed during daylight hours (08:00–16:00), directly matching PV production.
- **Overnight Storage Demand:** **7.6 kWh (35%)** needed during evening/night (16:00–08:00) for refrigeration and lights.

---

## All slides

1. **[Off-Grid Solar System for a Rural Health Centre](01_title_and_load_profile.md)** (current slide)
2. [Location Selection & Local Climate](02_site_selection_and_climate.md)
3. [Checking All Renewable Energy Sources at Our Location](03_renewable_resources_overview.md)
4. [Comparing Solar PV (1st Choice) vs. Wind Power (2nd Choice)](04_solar_vs_wind_comparison.md)
5. [Proposed Off-Grid Solar + Battery System Diagram](05_system_block_diagram.md)
6. [Sizing the Solar PV Array & Inverter](06_pv_array_sizing_L3.md)
7. [Sizing the Battery Energy Storage System (BESS)](07_battery_sizing_L5.md)
8. [System Cost Breakdown & Payback Time](08_cost_breakdown_and_payback.md)
9. [CO₂ Emissions Savings & 5 System Comparisons](09_co2_savings_and_5_comparisons.md)
10. [Critique of Generative AI & References](10_ai_critique_and_references.md)

[← Previous](10_ai_critique_and_references.md) · [Next →](02_site_selection_and_climate.md)

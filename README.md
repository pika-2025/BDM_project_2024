# 📦 Inventory Analytics Dashboard — Pipes & Sanitary Ware Store

> *A data-driven inventory management system built on 6 months of real transaction data from a plumbing supplies retail/wholesale business*

[![Python](https://img.shields.io/badge/Python-3.12-blue?style=for-the-badge&logo=python)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)](https://plotly.com/)

🔗 **Live Demo:** [Your Streamlit URL here]

---

## 🏢 Business Context
Based in Jehanabad, Bihar along NH22, **Chaudhary Pipes & Sanitary Ware** operates a robust B2B and B2C retail/wholesale model. In business for 7 years as a primary dealer for the Ashirvad brand, the shop manages a complex inventory of **631 unique products** spread across **14 core categories**.

## 🛑 Problem Statement
Due to manual tracking and intuition-based ordering, the business faced critical operational challenges:
- **Inefficient inventory management** resulting in bloated carrying costs.
- Frequent **overstocking** of slow-moving items and unexpected **stockouts** of high-demand staples.
- Subsequent **cash flow blockages** limiting the ability to invest in new, profitable product lines.

---

## ✨ What This Dashboard Does
This standalone analytics platform transforms raw transaction logs into actionable operational intelligence across 11 key views:
- **🏠 Overview:** High-level KPIs, revenue trends, and category performance summaries.
- **📊 ABC Analysis:** Pareto classification highlighting the most valuable inventory driving 80% of revenue.
- **📈 XYZ Analysis:** Demand volatility scoring to distinguish stable staples from erratic sellers.
- **🔀 ABC-XYZ Matrix:** A master 9-grid strategy matrix blending value and velocity.
- **💰 Profit Analysis:** Deep-dive into gross margins highlighting the most and least profitable items.
- **👥 Customer Segments:** Revenue and order value comparisons between retail walk-ins vs. wholesale contractors.
- **🚚 Supplier Analysis:** Risk visualization tracking total spend and over-dependency on single suppliers.
- **🔮 Demand Forecast:** 3-month weighted moving average projections for upcoming category demand.
- **⚠️ Risk Scoring:** Proactive alert system ranking items with the highest mathematical probability of critical stockouts.
- **🛒 Basket Analysis:** Item co-occurrence heatmaps identifying bundle and cross-sell opportunities.
- **🎛️ Reorder Calculator:** Interactive EOQ engine calculating dynamic safety stock and specific reorder quantities based on user inputs.

---

## 🧠 Methodology
- **ABC Analysis:** Standard 80/15/5 threshold splits capturing top, mid, and bottom revenue generators.
- **XYZ Analysis:** Coefficient of Variation (CV)-based distribution measuring demand stability.
- **Combined Matrix:** Cross-referencing ABC and XYZ into 9 distinct inventory management paradigms.
- **Demand Forecasting:** Algorithmic weighted moving average favoring recent sales (0.5, 0.3, 0.2).
- **Interactive Replenishment:** Calculating Average Daily Demand, Z-Score driven Safety Stock variations, and Economic Order Quantity (EOQ)-modeled reordering points.

---

## 💡 Key Findings
- 🏆 **Category A Strategy:** Just **95 items** generate **79.87%** of the business's total revenue.
- 📉 **Demand Volatility:** A massive **80.7% of items** fall into the 'Z' class, exhibiting highly erratic purchasing patterns.
- 📅 **Seasonality:** Overall sales peaked distinctly in **September**.
- 🚰 **Top Driver:** The **Pipe Fittings** category stands unchallenged as the highest grossing product family.
- ⚙️ **Recommendation:** Immediate automation of safety stock buffering specifically for the high-value, stable-demand **AX** items.

---

## 🛠️ Tech Stack
- **Data Engineering:** Python, Pandas, Numpy (Native array logic; no heavy ML libraries).
- **Data Visualization:** Plotly Express & Plotly Graph Objects.
- **Frontend & Deployment:** Streamlit, hosted natively on Streamlit Cloud.

---

## 📸 Screenshots
*[Screenshot: Overview Dashboard]*<br>
*[Screenshot: ABC-XYZ Matrix Mapping]*<br>
*[Screenshot: Interactive Reorder Calculator]*

---

## 🚀 How to Run Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/inventory-dashboard.git
   cd inventory-dashboard
   ```

2. **Set up a virtual environment (optional but recommended):**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows use: .venv\Scriptsctivate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Launch the dashboard:**
   ```bash
   streamlit run app.py
   ```

---

## 📂 Project Structure
```text
inventory-dashboard/
├── .streamlit/
│   └── config.toml             # Streamlit theme and UI configurations
├── data/
│   ├── purchase_clean.csv      # Processed & anonymized purchase records
│   └── sales_clean.csv         # Processed & anonymized sales records
├── modules/
│   ├── __init__.py
│   ├── analysis_basic.py       # Core ABC/XYZ metric logic
│   ├── analysis_advanced.py    # Complex forecasting & risk engines
│   └── charts.py               # Centralized Plotly rendering functions
├── app.py                      # Main Streamlit application frontend
├── clean_and_anonymize.py      # Pipeline script for raw data scrubbing
├── categorize_items.py         # Keyword & CSV classification mapper
├── map_remaining.py            # Override logic for edge-case inventory
├── Product_Category.csv        # Exact mapping lookup dict
├── requirements.txt            # Python dependencies
└── README.md                   # Project documentation
```

---

## 🔒 Data Privacy Note
*Analysis performed on real 6-month transaction data (April–September 2024). Customer and supplier identities have been strictly mathematically anonymized to numerical hashes prior to analysis. Real business figures and operational metrics are explicitly used with the business owner's permission for portfolio demonstration.*

---
**Author:** [Your Name / 🔗 LinkedIn / 🐙 GitHub]

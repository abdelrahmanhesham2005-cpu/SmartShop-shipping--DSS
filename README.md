# SmartShop Shipping Decision Support System (AHP + TOPSIS)

An interactive Decision Support System (DSS) built with **Streamlit**, **NumPy**, and **Pandas** to evaluate and rank shipping providers for **SmartShop** across domestic and international orders using **AHP** (Analytic Hierarchy Process) for criterion weights and **TOPSIS** (Technique for Order of Preference by Similarity to Ideal Solution) for alternative ranking.

نظام تفاعلي لدعم قرارات الشحن لمتجر **SmartShop** (محلي ودولي) باستخدام **Streamlit** و**NumPy** و**Pandas**، حيث يجمع بين **AHP** لحساب أوزان المعايير وفحص الاتساق، و**TOPSIS** لترتيب شركات الشحن.


## Key Features 

- **Interactive Data Editing & Filtering:** Filter providers (`All (8)`, `Domestic Only`, `International Only`) and edit rows dynamically via `st.data_editor`.
- **AHP Pairwise Matrix & Consistency Check:** Reads `data/Ahp-wights.csv`, safely sets the criteria index column when present, computes normalized weights, and calculates Consistency Ratio (`CR`, target $\le 0.10$).
- **TOPSIS Multi-Criteria Ranking:** Normalizes criteria values, applies AHP weights, separates `benefit` vs. `cost` impacts, computes `TOPSIS_Score` and `Rank`, and renders a bar chart.
- **Fault-Tolerant Numeric Handling:** Converts non-numeric/missing matrix entries safely (`fillna(1.0)`), guards against zero-division (`1e-9`), and resolves the provider name column dynamically (`name_col`).


## Criteria & Impact Types 

| Criterion | Type / Impact | Direction |
| :--- | :--- | :--- |
| `Shipping_Cost` | Cost  | Lower is better (الأقل أفضل) |
| `Delivery_Time` | Cost  | Lower is better (الأقل أفضل) |
| `Damage_Rate` | Cost  | Lower is better (الأقل أفضل) |
| `Success_Rate` | Benefit  | Higher is better (الأعلى أفضل) |
| `Customer_Satisfaction` | Benefit  | Higher is better (الأعلى أفضل) |

---

## Project Structure 

```text
smartshop-shipping--dss/
├── app.py
├── requirements.txt
├── README.md
└── data/
    ├── SmartShop.csv
    └── Ahp-wights.csv

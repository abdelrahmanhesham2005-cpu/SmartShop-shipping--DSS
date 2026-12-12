import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="SmartShop Shipping Company", layout="wide")
st.title("SmartShop — Decision Support System (AHP + TOPSIS)")
st.caption("AHP : calculate criteria weights | Topsis : Rank options")

criteria = ["Shipping_Cost", "Delivery_Time", "Success_Rate", "Customer_Satisfaction"]


#1-problem defination
st.header("1. Problem Definition")
company = st.text_input("Company Name", value="SmartShop")
problem = st.text_area("Business Problem",
    value="Choosing the best shipping options for SmartShop across domestic and international orders based on shipping cost, delivery time, success rate, and customer satisfaction.",
)

#2.Alternatives and Criteria Data
st.header("2. Shipping Alternatives & Criteria")
df=pd.read_csv("data/SmartShop.csv")
df.columns = df.columns.str.strip()

filter_choice = st.selectbox("Show Providers", ["All (8)", "Domestic Only", "International Only"])
if filter_choice == "Domestic Only":
    data_to_edit = df[df["Type"] == "Domestic"].reset_index(drop=True)
elif filter_choice == "International Only":
    data_to_edit = df[df["Type"] == "International"].reset_index(drop=True)
else:
    data_to_edit = df.copy()

edited_df = st.data_editor(data_to_edit, num_rows="dynamic", use_container_width=True)

#3-Ahp Matrix
st.header("3. AHP Pairwise Comparison Matrix")
ahp_df=pd.read_csv("data/Ahp-wights.csv")

if ahp_df.columns[0].lower() in ["criterion", "criteria", "unnamed: 0"]:
    ahp_df = ahp_df.set_index(ahp_df.columns[0])

edited_ahp = st.data_editor(ahp_df, use_container_width=True)

def calculate_ahp(matrix_df):
    cols = criteria if all(c in matrix_df.columns for c in criteria) else matrix_df.select_dtypes(include=[np.number]).columns[:len(criteria)]
    A = matrix_df[cols].apply(pd.to_numeric, errors="coerce").fillna(1.0).to_numpy(dtype=float)
    n = A.shape[0]
    weights = (A / A.sum(axis=0)).mean(axis=1)
    weights = weights / weights.sum()

    
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="SmartShop Shipping Company", layout="wide")
st.title("SmartShop — Decision Support System (AHP + TOPSIS)")
st.caption("AHP : calculate criteria weights | Topsis : Rank options")

criteria = ["Shipping_Cost", "Delivery_Time","Damage_Rate", "Success_Rate", "Customer_Satisfaction"]


#1-problem defination
st.header("1. Problem Definition")
company = st.text_input("Company Name", value="SmartShop")
problem = st.text_area("Business Problem",
    value="Choosing the best shipping options for SmartShop across domestic and international orders based on shipping cost, delivery time, success rate, and customer satisfaction.",
)

#2.Alternatives and Criteria Data
st.header("2. Shipping Alternatives & Criteria")
df=pd.read_csv("data/SmartShop.csv")
df.columns = df.columns.str.strip()

filter_choice = st.selectbox("Show Providers", ["All (8)", "Domestic Only", "International Only"])
if filter_choice == "Domestic Only":
    data_to_edit = df[df["Type"] == "Domestic"].reset_index(drop=True)
elif filter_choice == "International Only":
    data_to_edit = df[df["Type"] == "International"].reset_index(drop=True)
else:
    data_to_edit = df.copy()

edited_df = st.data_editor(data_to_edit, num_rows="dynamic", use_container_width=True)

#3-Ahp Matrix
st.header("3. AHP Pairwise Comparison Matrix")
ahp_df=pd.read_csv("data/Ahp-wights.csv")

if ahp_df.columns[0].lower() in ["criterion", "criteria", "unnamed: 0"]:
    ahp_df = ahp_df.set_index(ahp_df.columns[0])

edited_ahp = st.data_editor(ahp_df, use_container_width=True)

def calculate_ahp(matrix_df):
    cols = criteria if all(c in matrix_df.columns for c in criteria) else matrix_df.select_dtypes(include=[np.number]).columns[:len(criteria)]
    A = matrix_df[cols].apply(pd.to_numeric, errors="coerce").fillna(1.0).to_numpy(dtype=float)
    n = A.shape[0]
    weights = (A / A.sum(axis=0)).mean(axis=1)
    weights = weights / weights.sum()

    lambda_max = np.nanmean((A @ weights) / np.where((weights == 0) | np.isnan(weights), 1e-9, weights))
    ci = (lambda_max - n) / (n - 1) if n > 1 else 0.0
    ri = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12}.get(n, 1.12)
    cr = ci / ri if ri > 0 else 0.0
    return weights, cr

#Topsis Matrix
def calculate_topsis(data_df, crit_cols, weights, impacts):
    cols = crit_cols if all(c in data_df.columns for c in crit_cols) else data_df.select_dtypes(include=[np.number]).columns[:len(crit_cols)]
    X = data_df[cols].to_numpy(dtype=float)
    norm_df = np.sqrt(np.sum(X ** 2, axis=0))
    norm_df = np.where(norm_df== 0, 1e-9, norm_df)

    norm_X = X / norm_df
    weighted_X = norm_X * weights

    ideal_best = np.zeros(len(crit_cols))
    ideal_worst = np.zeros(len(crit_cols))
    for j, i in enumerate(impacts):
        if i == "benefit":
            ideal_best[j] = np.max(weighted_X[:, j])
            ideal_worst[j] = np.min(weighted_X[:, j])
        else:
            ideal_best[j] = np.min(weighted_X[:, j])
            ideal_worst[j] = np.max(weighted_X[:, j])

    d_best = np.sqrt(np.sum((weighted_X - ideal_best) ** 2, axis=1))
    d_worst = np.sqrt(np.sum((weighted_X - ideal_worst) ** 2, axis=1))
    scores = d_worst / (d_best + d_worst + 1e-9)

    result = data_df.copy()
    result["TOPSIS_Score"] = np.round(scores, 4)
    result = result.sort_values(by="TOPSIS_Score", ascending=False).reset_index(drop=True)
    result["Rank"] = result.index + 1
    return result

#Result and Chart
st.header("4. Results & Recommendation")
if st.button("Calculate"):
    weights, cr = calculate_ahp(edited_ahp)
    impacts = ["cost", "cost","cost", "benefit", "benefit"]

    st.subheader("Criteria Weights (AHP)")
    weights_table = pd.DataFrame(
        {
            "Criterion": criteria,
            "Weight": np.round(weights, 4),
            "Impact": impacts,
        }
    )
    st.dataframe(weights_table, use_container_width=True)
    st.write(f"**Consistency Ratio (CR):** {cr:.4f}")

    ranked = calculate_topsis(edited_df, criteria, weights, impacts)
    name_col = "Alternative" if "Alternative" in ranked.columns else ranked.columns[0]
    extra_cols = [c for c in ["Rank", name_col, "Type", "TOPSIS_Score"] + criteria if c in ranked.columns]

    st.subheader("Providers Ranking (TOPSIS)")
    st.dataframe(ranked[extra_cols] , use_container_width=True)

    top_provider = ranked.iloc[0]
    st.success(
        f"Best shipping option for {company}: **{top_provider[name_col]}** "
        f"(TOPSIS Score: **{top_provider['TOPSIS_Score']:.4f}**)"
    )

    st.subheader("Ranking Chart")
    st.bar_chart(ranked.set_index("name_col")["TOPSIS_Score"])


    ci = (lambda_max - n) / (n - 1) if n > 1 else 0.0
    ri = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12}.get(n, 1.12)
    cr = ci / ri if ri > 0 else 0.0
    return weights, cr

#Topsis Matrix
def calculate_topsis(data_df, crit_cols, weights, impacts):
    cols = crit_cols if all(c in data_df.columns for c in crit_cols) else data_df.select_dtypes(include=[np.number]).columns[:len(crit_cols)]
    X = data_df[cols].to_numpy(dtype=float)
    norm_df = np.sqrt(np.sum(X ** 2, axis=0))
    norm_df = np.where(norm_df== 0, 1e-9, norm_df)

    norm_X = X / norm_df
    weighted_X = norm_X * weights

    ideal_best = np.zeros(len(crit_cols))
    ideal_worst = np.zeros(len(crit_cols))
    for j, i in enumerate(impacts):
        if i == "benefit":
            ideal_best[j] = np.max(weighted_X[:, j])
            ideal_worst[j] = np.min(weighted_X[:, j])
        else:
            ideal_best[j] = np.min(weighted_X[:, j])
            ideal_worst[j] = np.max(weighted_X[:, j])

    d_best = np.sqrt(np.sum((weighted_X - ideal_best) ** 2, axis=1))
    d_worst = np.sqrt(np.sum((weighted_X - ideal_worst) ** 2, axis=1))
    scores = d_worst / (d_best + d_worst + 1e-9)

    result = data_df.copy()
    result["TOPSIS_Score"] = np.round(scores, 4)
    result = result.sort_values(by="TOPSIS_Score", ascending=False).reset_index(drop=True)
    result["Rank"] = result.index + 1
    return result

#Result and Chart
st.header("4. Results & Recommendation")
if st.button("Calculate"):
    weights, cr = calculate_ahp(edited_ahp)
    impacts = ["cost", "cost", "benefit", "benefit"]

    st.subheader("Criteria Weights (AHP)")
    weights_table = pd.DataFrame(
        {
            "Criterion": criteria,
            "Weight": np.round(weights, 4),
            "Impact": impacts,
        }
    )
    st.dataframe(weights_table, use_container_width=True)
    st.write(f"**Consistency Ratio (CR):** {cr:.4f}")

    ranked = calculate_topsis(edited_df, criteria, weights, impacts)
    name_col = "Alternative" if "Alternative" in ranked.columns else ranked.columns[0]
    extra_cols = [c for c in [name_col] + criteria if c in ranked.columns]

    st.subheader("Providers Ranking (TOPSIS)")
    st.dataframe(ranked[extra_cols] , use_container_width=True)

    top_provider = ranked.iloc[0]
    st.success(
        f"Best shipping option for {company}: **{top_provider[name_col]}** "
        f"(TOPSIS Score: **{top_provider['TOPSIS_Score']:.4f}**)"
    )

    st.subheader("Ranking Chart")
    st.bar_chart(ranked.set_index(name_col)["TOPSIS_Score"])




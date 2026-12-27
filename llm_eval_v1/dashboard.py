import json
import os

import pandas as pd
import plotly.express as px
import streamlit as st

from report import summarize

st.set_page_config(page_title="LLM Eval Dashboard", page_icon="🧪", layout="wide")
st.title("🧪 LLM Evaluation Benchmark")

if not os.path.exists("results_v1.json"):
    st.error("Run `python main.py` first.")
    st.stop()
with open("results_v1.json") as f:
    rows = json.load(f)

choice = st.sidebar.selectbox("Question type", ["all"] + sorted({r["category"] for r in rows}))
category = None if choice == "all" else choice
table = summarize(rows, category)
if table.empty:
    st.warning("No successful results for this selection.")
    st.stop()

table["plus"] = table["ci_high"] - table["accuracy"]
table["minus"] = table["accuracy"] - table["ci_low"]
st.subheader("Accuracy with 95% confidence intervals")
st.plotly_chart(px.bar(table, x="strategy", y="accuracy", color="model", barmode="group",
                       error_y="plus", error_y_minus="minus", range_y=[0, 1.05]))
st.subheader("Summary")
st.caption("Unsupported rate comes from the judge model and covers context strategies only.")
st.dataframe(table.drop(columns=["plus", "minus"]), hide_index=True, width="stretch")

st.subheader("Failures")
df = pd.DataFrame(rows)
bad = df[(df["correct"] == 0) | (df["unsupported"] == 1) | df["error"].notna()]
if category:
    bad = bad[bad["category"] == category]
st.dataframe(bad[["model", "strategy", "question", "answer", "correct", "unsupported", "error"]],
             hide_index=True, width="stretch")
st.download_button("Download failures (CSV)", bad.to_csv(index=False), "failures.csv")

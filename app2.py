import os
from flask import Flask, render_template
import pandas as pd
import matplotlib

# Use non-GUI backend for server/chart saving
matplotlib.use("Agg")
import matplotlib.pyplot as plt

app = Flask(__name__)

CHART_FOLDER = os.path.join("static", "charts")

def ensure_chart_folder():
    os.makedirs(CHART_FOLDER, exist_ok=True)

def load_data():
    df = pd.read_csv("survey_responses.csv")

    # Basic cleaning
    df["province"] = df["province"].astype(str).str.strip().str.title()
    # Fix specific inconsistent names
    df["province"] = df["province"].replace({
        "Siemreap": "Siem Reap",
        "Siem Reap ": "Siem Reap"
    })
    
    df["age_group"] = df["age_group"].astype(str).str.strip()
    df["device"] = df["device"].astype(str).str.strip().str.lower()
    df["recommend"] = df["recommend"].astype(str).str.strip().str.lower()
    
    # Handle text scores like 'five'
    text_to_num = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5}
    def clean_score(s):
        if pd.isna(s): return None
        s_str = str(s).strip().lower()
        if s_str in text_to_num:
            return text_to_num[s_str]
        try:
            val = float(s_str)
            # Clip values to 1-5 range if needed, but let's just keep them for now
            # unless they are clearly invalid (like -1)
            if val < 1: return 1.0
            if val > 5: return 5.0
            return val
        except:
            return None

    df["score"] = df["score"].apply(clean_score)
    df["submit_time"] = pd.to_datetime(df["submit_time"], errors="coerce")

    # Drop fully empty rows if any
    df = df.dropna(subset=["province", "score"], how="all")

    return df

def create_bar_chart(df):
    province_counts = df["province"].value_counts().sort_index()

    plt.figure(figsize=(10, 5))
    province_counts.plot(kind="bar")
    plt.title("Responses by Province")
    plt.xlabel("Province")
    plt.ylabel("Number of Responses")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_FOLDER, "responses_by_province.png"))
    plt.close()

def create_line_chart(df):
    device_avg = (
        df.groupby("device")["score"]
        .mean()
        .round(2)
        .sort_index()
    )

    plt.figure(figsize=(8, 5))
    plt.plot(device_avg.index, device_avg.values, marker="o")
    plt.title("Average Score by Device")
    plt.xlabel("Device")
    plt.ylabel("Average Score")
    plt.ylim(0, 5.5)
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_FOLDER, "avg_score_by_device.png"))
    plt.close()

def create_histogram(df):
    plt.figure(figsize=(8, 5))
    plt.hist(df["score"].dropna(), bins=5, edgecolor="black")
    plt.title("Score Distribution")
    plt.xlabel("Score")
    plt.ylabel("Frequency")
    plt.tight_layout()
    plt.savefig(os.path.join(CHART_FOLDER, "score_distribution.png"))
    plt.close()

def create_summary_tables(df):
    province_summary = (
        df.groupby("province")
        .agg(
            total_responses=("response_id", "count"),
            average_score=("score", "mean")
        )
        .reset_index()
    )
    province_summary["average_score"] = province_summary["average_score"].fillna(0).round(2)
    province_summary = province_summary.sort_values(
        by="total_responses", ascending=False
    )

    age_summary = (
        df.groupby("age_group")
        .agg(
            total_responses=("response_id", "count"),
            average_score=("score", "mean")
        )
        .reset_index()
    )
    age_summary["average_score"] = age_summary["average_score"].fillna(0).round(2)
    age_summary = age_summary.sort_values(by="age_group")

    return province_summary, age_summary

@app.route("/")
def index():
    ensure_chart_folder()
    df = load_data()

    # KPI values
    total_responses = len(df)
    average_score = round(df["score"].mean(), 2) if not df["score"].empty else 0
    min_score = df["score"].min() if not df["score"].empty else 0
    max_score = df["score"].max() if not df["score"].empty else 0

    # Create charts (keeping legacy for now, but focus is on JS)
    create_bar_chart(df)
    create_line_chart(df)
    create_histogram(df)

    # Tables
    province_summary, age_summary = create_summary_tables(df)

    province_table = province_summary.to_html(
        classes="table table-hover",
        index=False
    )

    age_table = age_summary.to_html(
        classes="table table-hover",
        index=False
    )

    # Chart Data for JS
    # 1. Responses by Province
    province_chart_data = {
        "labels": province_summary["province"].tolist(),
        "values": province_summary["total_responses"].tolist()
    }

    # 2. Avg Score by Device
    device_avg = (
        df.groupby("device")["score"]
        .mean()
        .round(2)
        .fillna(0)
        .sort_index()
    )
    device_chart_data = {
        "labels": device_avg.index.tolist(),
        "values": device_avg.values.tolist()
    }

    # 3. Score Distribution (Doughnut chart data)
    score_counts = df["score"].value_counts().sort_index()
    score_dist_data = {
        "labels": [f"Score {int(s) if s == int(s) else s}" for s in score_counts.index],
        "values": score_counts.values.tolist()
    }

    # --- Advanced Analytics ---
    # 1. Daily Trend
    df['date'] = pd.to_datetime(df['submit_time']).dt.date
    daily_trend = df.groupby('date').size().reset_index()
    daily_trend_data = {
        "labels": [d.strftime('%Y-%m-%d') for d in daily_trend['date']],
        "values": daily_trend[0].tolist()
    }

    # 2. Age vs Score Correlation
    age_score = df.groupby('age_group')['score'].mean().round(2).reset_index()
    age_score_data = {
        "labels": age_score['age_group'].tolist(),
        "values": age_score['score'].tolist()
    }

    # 3. Dynamic Insights (Automated Findings)
    if not province_summary.empty:
        top_province = province_summary.sort_values(by="average_score", ascending=False).iloc[0]["province"]
        top_score = province_summary["average_score"].max()
        low_device = device_avg.idxmin()
        insight = f"Analysis shows <strong>{top_province}</strong> is the top performing region with a <strong>{top_score:.1f}</strong> average. Conversely, <strong>{low_device}</strong> users reported the lowest satisfaction levels, suggesting UI improvements are needed for that platform."
    else:
        insight = "Data gathering in progress."

    # Sanitize data for JSON (convert NaNs to None and dates to strings)
    df_json = df.copy()
    if 'submit_time' in df_json.columns:
        df_json['submit_time'] = df_json['submit_time'].astype(str)
    
    full_data_json = df_json.where(pd.notnull(df_json), None).to_dict(orient="records")

    return render_template(
        "index_v2.html",
        total_responses=total_responses,
        average_score=average_score,
        min_score=min_score,
        max_score=max_score,
        province_table=province_table,
        age_table=age_table,
        insight=insight,
        # We send current totals for initial load, but the JS will take over for filtering
        province_chart_data=province_chart_data,
        device_chart_data=device_chart_data,
        score_dist_data=score_dist_data,
        daily_trend_data=daily_trend_data,
        age_score_data=age_score_data,
        full_data=full_data_json
    )

import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)

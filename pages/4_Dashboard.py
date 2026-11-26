# pages/4_Dashboard.py
import streamlit as st
import pandas as pd
import altair as alt
from database import (
    get_workout_history, get_body_metrics, get_current_streak,
)
from ui import inject_styles

st.set_page_config(page_title="Dashboard — FitMate", page_icon="📊", layout="wide")

if "user_id" not in st.session_state or st.session_state.user_id is None:
    st.warning("Please log in first.")
    st.stop()

inject_styles()
st.title("📊 Fitness Progress Dashboard")

history = get_workout_history(st.session_state.user_id, limit=500)
metrics = get_body_metrics(st.session_state.user_id)
streak = get_current_streak(st.session_state.user_id)

total = len(history)
completed = sum(1 for h in history if h["completed"])
rate = (completed / total * 100) if total else 0
volume = sum(h["sets"] * h["reps"] for h in history)

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("🔥 Streak", f"{streak} day{'s' if streak != 1 else ''}")
col2.metric("📋 Logged", total)
col3.metric("✅ Completed", completed)
col4.metric("📈 Completion", f"{rate:.0f}%")
col5.metric("💪 Volume", f"{volume:,}")

if metrics:
    st.subheader("⚖️ Body Weight Over Time")
    df_w = pd.DataFrame(metrics)
    df_w["date"] = pd.to_datetime(df_w["date"])
    df_w = df_w.sort_values("date")

    _weight_chart = (
        alt.Chart(df_w)
        .mark_line(point=True, color="#2E86AB")
        .encode(
            x=alt.X("date:T", title="Date"),
            y=alt.Y("weight_kg:Q", title="Weight (kg)"),
            tooltip=["date:T", "weight_kg:Q"],
        )
        .properties(height=300)
    )
    st.altair_chart(_weight_chart, use_container_width=True)
else:
    st.info("No body metrics yet. Go to **Tracker → Body Metrics**.")

if history:
    st.subheader("📅 Daily Workout Volume")
    df_h = pd.DataFrame(history)
    df_h["date"] = pd.to_datetime(df_h["date"])
    daily = df_h.groupby("date").size().reset_index(name="count")

    _volume_chart = (
        alt.Chart(daily)
        .mark_bar(color="#A23B72")
        .encode(
            x=alt.X("date:T", title="Date"),
            y=alt.Y("count:Q", title="Exercises"),
            tooltip=["date:T", "count:Q"],
        )
        .properties(height=300)
    )
    st.altair_chart(_volume_chart, use_container_width=True)

    st.subheader("🔥 Consistency Heatmap")
    _heat = (
        df_h.groupby(df_h["date"].dt.date)
        .agg(logged=("exercise_name", "size"), completed=("completed", "sum"))
        .reset_index()
    )
    _heat.columns = ["date", "logged", "completed"]
    _heat["date"] = pd.to_datetime(_heat["date"])
    _heat["week"] = _heat["date"].dt.isocalendar().week.astype(int)
    _heat["weekday"] = _heat["date"].dt.day_name()
    _wd_order = ["Monday", "Tuesday", "Wednesday", "Thursday",
                 "Friday", "Saturday", "Sunday"]
    _heat_chart = (
        alt.Chart(_heat)
        .mark_rect(cornerRadius=3)
        .encode(
            x=alt.X("week:O", title="Week #"),
            y=alt.Y("weekday:O", title="", sort=_wd_order),
            color=alt.Color(
                "logged:Q", title="Exercises",
                scale=alt.Scale(scheme="oranges"),
            ),
            tooltip=["date:T", "logged:Q", "completed:Q"],
        )
        .properties(height=250)
    )
    st.altair_chart(_heat_chart, use_container_width=True)

    st.subheader("🏋️ Top Exercises")
    top = df_h["exercise_name"].value_counts().head(10)
    st.bar_chart(top)
else:
    st.info("No workouts logged yet. Head to **Tracker** to begin.")
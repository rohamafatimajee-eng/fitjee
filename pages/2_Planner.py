# pages/2_Planner.py
import re
import streamlit as st
import json
from datetime import date
from recommender import recommend_exercises, get_image_urls
from database import get_profile, log_workout
from ui import inject_styles

st.set_page_config(page_title="Planner — FitMate", page_icon="📋")

if "user_id" not in st.session_state or st.session_state.user_id is None:
    st.warning("Please log in first.")
    st.stop()

inject_styles()
st.title("📋 Your Personalized Workout Plan")

profile = get_profile(st.session_state.user_id)
if not profile or not profile.get("goal"):
    st.info("Please complete your **Profile** first so we can recommend exercises.")
    st.stop()

sig = f"{profile.get('goal')}_{profile.get('fitness_level')}_" \
      f"{profile.get('target_body_parts')}_{profile.get('equipment')}"
if st.session_state.get("rec_sig") != sig or "recommendations" not in st.session_state:
    st.session_state.recommendations = recommend_exercises(st.session_state.user_id, top_n=24)
    st.session_state.rec_sig = sig

recommendations = st.session_state.recommendations

if not recommendations:
    st.warning("No exercises found. Run `python seed_exercises.py` first.")
    st.stop()

st.success(
    f"Showing **{len(recommendations)}** exercises tuned to: "
    f"**{profile['goal'].replace('_', ' ').title()}** • "
    f"{profile['fitness_level'].title()} • "
    f"{profile['target_body_parts'].replace(',', ', ').title()}"
)

SETS_REPS = {
    "muscle_gain":       ("3–4", "8–12"),
    "strength":          ("4–5", "3–6"),
    "weight_management": ("2–3", "12–15"),
    "flexibility":       ("Hold", "30–60s"),
}


def _first_int(text, fallback):
    match = re.search(r"\d+", text)
    return int(match.group()) if match else fallback


@st.dialog("Exercise details", width="large")
def _show_exercise(ex):
    urls = get_image_urls(ex)
    if urls:
        cols = st.columns(min(len(urls), 3))
        for col, url in zip(cols, urls):
            with col:
                st.image(url, width="stretch")
    else:
        st.caption("_(No demo images available.)_")

    primary = json.loads(ex["primary_muscles"]) if ex["primary_muscles"] else []
    secondary = json.loads(ex["secondary_muscles"]) if ex["secondary_muscles"] else []
    st.markdown(f"**Equipment:** {ex['equipment'] or 'Bodyweight'}")
    st.markdown(f"**Primary Muscles:** {', '.join(primary) or 'N/A'}")
    if secondary:
        st.markdown(f"**Secondary Muscles:** {', '.join(secondary)}")
    st.markdown(f"**Category:** {ex['category'] or 'N/A'}")
    st.markdown(f"**Mechanic:** {ex['mechanic'] or 'N/A'}")

    instructions = json.loads(ex["instructions"]) if ex["instructions"] else []
    st.markdown("**Step-by-Step Instructions:**")
    for i, step in enumerate(instructions, 1):
        st.markdown(f"{i}. {step}")

    sets, reps = SETS_REPS.get(profile["goal"], ("3", "10"))
    c1, c2 = st.columns(2)
    c1.metric("Suggested Sets", sets)
    c2.metric("Suggested Reps", reps)
    st.caption("Rest: 60–90s between sets")


_equip_options = ["All"] + sorted({ex["equipment"] or "body only" for ex in recommendations})
_choice = st.pills("Filter by equipment", _equip_options, default="All")
_filtered = (
    recommendations if _choice == "All"
    else [ex for ex in recommendations if (ex["equipment"] or "body only") == _choice]
)

for row_start in range(0, len(_filtered), 3):
    row = _filtered[row_start:row_start + 3]
    cols = st.columns(3)
    for col, ex in zip(cols, row):
        with col:
            with st.container(border=True):
                urls = get_image_urls(ex)
                if urls:
                    st.image(urls[0], width="stretch")
                st.markdown(f"**{ex['name']}**")
                st.caption(
                    f"{ex['level'].title() if ex['level'] else 'N/A'} • "
                    f"{ex['equipment'] or 'body only'}"
                )
                b1, b2 = st.columns(2)
                if b1.button("Details", key=f"det_{ex['id']}", width="stretch"):
                    _show_exercise(ex)
                if b2.button("➕ Add", key=f"add_{ex['id']}", width="stretch"):
                    sets, reps = SETS_REPS.get(profile["goal"], ("3", "10"))
                    log_workout(
                        st.session_state.user_id, ex["id"], str(date.today()),
                        _first_int(sets, 3), _first_int(reps, 10),
                    )
                    st.toast(f"Added {ex['name']} to today's plan")
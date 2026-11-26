import streamlit as st

STYLES = """
<style>
    .stApp { background: linear-gradient(135deg, #f5f7fa 0%, #e4e8ec 100%); }
    h1, h2 { color: #1a535c; }
    .stButton>button {
        background-color: #ff6b35; color: white;
        border-radius: 10px; font-weight: bold;
        transition: 0.2s ease;
    }
    .stButton>button:hover { background-color: #e55a2b; transform: translateY(-1px); }
    div[data-testid="stMetricValue"] { color: #1a535c; font-weight: bold; }
    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    .stTabs [data-baseweb="tab"] {
        background-color: #ffffff; border-radius: 8px 8px 0 0;
        padding: 8px 16px;
    }
    div[data-testid="stExpander"] {
        background-color: #ffffff;
        border-radius: 12px;
        border: 1px solid #e4e8ec;
        margin-bottom: 8px;
    }
</style>
"""


def inject_styles():
    st.markdown(STYLES, unsafe_allow_html=True)
# streamlit_app.py
import streamlit as st
import pandas as pd
import time

# Safe import of matplotlib (won't crash app if missing)
try:
    import matplotlib.pyplot as plt
    MATPLOTLIB_AVAILABLE = True
except Exception:
    plt = None
    MATPLOTLIB_AVAILABLE = False

# Try to import DB fetch function; handle ImportError gracefully
try:
    from Database_cennection import fetch_latest_posts
except Exception:
    # placeholder fallback if your module or function is named differently
    def fetch_latest_posts(limit=200, keyword=""):
        # return an empty dataframe with expected columns to keep app working
        cols = ['timestamp', 'user_id', 'post_text', 'hashtags', 'category', 'sentiment', 'likes', 'comments', 'shares']
        return pd.DataFrame(columns=cols)

st.set_page_config(page_title="HarmWatch — Dashboard", layout="wide")

st.title("HarmWatch — Live Feed Dashboard")

# Sidebar controls
with st.sidebar:
    st.header("Controls")
    query = st.text_input("Filter (keyword or user_id)", "")
    auto_refresh = st.checkbox("Auto-refresh every 10s", value=False)
    refresh_interval = st.number_input("Refresh interval (s)", min_value=5, value=10, step=5)
    manual_refresh = st.button("Refresh now")

# Data loading (cached to avoid DB overload)
@st.cache_data(ttl=5)
def load_data(q, limit=500):
    try:
        df = fetch_latest_posts(limit=limit, keyword=q)
        if not isinstance(df, pd.DataFrame):
            df = pd.DataFrame(df)
    except Exception as e:
        st.error(f"Error loading data: {e}")
        df = pd.DataFrame(columns=['timestamp','user_id','post_text','hashtags','category','sentiment','likes','comments','shares'])
    return df

df = load_data(query)

st.subheader(f"Latest posts (showing {len(df)} rows)")
if len(df) == 0:
    st.info("No posts found. Make sure your ingestion script is running and database connection details are correct.")
else:
    # Show a few columns
    display_cols = [c for c in ['timestamp','user_id','post_text','category','sentiment','likes','comments','shares','hashtags'] if c in df.columns]
    st.dataframe(df[display_cols].head(300), use_container_width=True)

# Sentiment distribution
if 'sentiment' in df.columns and len(df) > 0:
    st.subheader("Sentiment distribution")
    sent_counts = df['sentiment'].value_counts().rename_axis('sentiment').reset_index(name='count')
    sent_counts = sent_counts.set_index('sentiment')['count'].reindex(['positive','neutral','negative']).fillna(0)

    if MATPLOTLIB_AVAILABLE:
        fig, ax = plt.subplots()
        ax.bar(sent_counts.index, sent_counts.values)
        ax.set_ylabel("Count")
        ax.set_title("Sentiment counts")
        st.pyplot(fig)
    else:
        st.warning("matplotlib not available — showing Streamlit native chart instead.")
        st.bar_chart(sent_counts)

# Top hashtags
if 'hashtags' in df.columns:
    st.subheader("Top hashtags")
    # try to normalize hashtags column into lists
    try:
        tags_series = df['hashtags'].dropna().apply(lambda x: x if isinstance(x, list) else str(x).split(','))
        all_tags = pd.Series([t.strip().lower() for sub in tags_series for t in sub if t and str(t).strip() != ''])
        top_tags = all_tags.value_counts().head(20)
        st.table(top_tags)
    except Exception:
        st.info("Could not parse hashtags column. Ensure it's a list-like or comma-separated string.")

# Simple metrics
with st.expander("Key metrics"):
    cols = st.columns(3)
    total = len(df)
    pos = int((df['sentiment'] == 'positive').sum()) if 'sentiment' in df.columns else 0
    neg = int((df['sentiment'] == 'negative').sum()) if 'sentiment' in df.columns else 0
    cols[0].metric("Total posts", total)
    cols[1].metric("Positive", pos)
    cols[2].metric("Negative", neg)

# Auto refresh mechanism
if auto_refresh:
    st.experimental_rerun()

# Manual refresh
if manual_refresh:
    st.experimental_rerun()


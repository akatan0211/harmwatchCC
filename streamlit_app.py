

import streamlit as st
import pandas as pd
import time

# Try to import matplotlib; fall back gracefully if not available
try:
    import matplotlib.pyplot as plt
    MATPLOTLIB_AVAILABLE = True
except Exception:
    plt = None
    MATPLOTLIB_AVAILABLE = False
    st.warning("matplotlib not installed — using Streamlit native charts as fallback.")


from Database_cennection import fetch_latest_posts  # adjust to your actual function

st.set_page_config(page_title="HarmWatch — Dashboard", layout="wide")

st.title("HarmWatch — Live Feed Dashboard")

cols = st.columns([3,1])
with cols[0]:
    query = st.text_input("Search (keyword or user_id)", "")
with cols[1]:
    refresh = st.button("Refresh now")

auto_refresh = st.checkbox("Auto-refresh every 10s", value=False)

# function to load data from DB (wrapped so you can replace implementation)
@st.cache_data(ttl=5)
def load_data(q):
    df = fetch_latest_posts(limit=500, keyword=q)  # return a pandas DataFrame
    return df

# load data
df = load_data(query)

st.subheader("Latest posts")
st.write(f"Showing {len(df)} posts")
st.dataframe(df[['timestamp','user_id','post_text','category','sentiment','likes','comments','shares']].head(200))

st.subheader("Sentiment distribution")
sent_counts = df['sentiment'].value_counts().reindex(['positive','neutral','negative']).fillna(0)
fig, ax = plt.subplots()
ax.bar(sent_counts.index, sent_counts.values)
ax.set_ylabel("Count")
st.pyplot(fig)

st.subheader("Top hashtags")
if 'hashtags' in df.columns:
    # assuming hashtags column is list-like or a string of comma separated tags
    tags = df['hashtags'].dropna().apply(lambda x: x if isinstance(x, list) else str(x).split(','))
    all_tags = pd.Series([t.strip().lower() for sub in tags for t in sub if t])
    st.table(all_tags.value_counts().head(20))

# Autorefresh mechanism (simple)
if auto_refresh:
    st.experimental_rerun()

# manual refresh also possible via the button
if refresh:
    st.experimental_rerun()

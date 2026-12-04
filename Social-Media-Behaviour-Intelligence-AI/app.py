import time
import uuid

from database.db import (
    init_db,
    get_all_reels,
    save_interaction,
    get_user_activity,
    get_user_stats
)
import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Social Intelligence AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>
.stApp {
    background: #0b1020;
    color: #f1f5f9;
}

[data-testid="stSidebar"] {
    background: #11182b;
    border-right: 1px solid #26334d;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3 {
    color: #f8fafc;
}

.metric-card {
    background: linear-gradient(135deg, #18243c, #111a30);
    border: 1px solid #293956;
    padding: 22px;
    border-radius: 14px;
    min-height: 115px;
}

.metric-title {
    color: #94a3b8;
    font-size: 14px;
}

.metric-value {
    color: #ffffff;
    font-size: 29px;
    font-weight: 700;
    margin-top: 8px;
}

.metric-note {
    color: #34d399;
    font-size: 12px;
}

.section-card {
    background: #111a2e;
    border: 1px solid #26334d;
    padding: 20px;
    border-radius: 14px;
}

.stButton button {
    border-radius: 9px;
}
</style>
""", unsafe_allow_html=True)
# Initialize database
init_db()

# Create anonymous session ID
if "user_id" not in st.session_state:
    st.session_state.user_id = "USER-" + uuid.uuid4().hex[:8].upper()

if "reel_index" not in st.session_state:
    st.session_state.reel_index = 0

if "reel_start" not in st.session_state:
    st.session_state.reel_start = time.time()

# ---------------- SIDEBAR ----------------
st.sidebar.markdown("# 🧠 Social AI")
st.sidebar.caption("BEHAVIOUR INTELLIGENCE PLATFORM")
st.sidebar.divider()

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Dashboard",
        "Reel Simulator",
        "Instagram Import",
        "Interest Analysis",
        "Behaviour Analysis",
        "AI Recommendations",
        "Interest Evolution"
    ]
)

st.sidebar.divider()
st.sidebar.caption("AI ENGINE • DEVELOPMENT VERSION 1.0")
st.sidebar.success("System online")

# ---------------- DEMO DATA ----------------
# These are illustrative values, not real user activity.

categories = pd.DataFrame({
    "Category": [
        "Technology", "Education", "Fitness",
        "Comedy", "Gaming", "Motivation"
    ],
    "Interactions": [320, 260, 190, 140, 110, 170]
})

weekly = pd.DataFrame({
    "Day": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
    "Views": [120, 180, 150, 230, 210, 290, 260],
    "Likes": [45, 70, 60, 95, 85, 125, 110]
})

# ---------------- HEADER ----------------
st.markdown(
    "<h1>Social Media Intelligence</h1>",
    unsafe_allow_html=True
)

st.caption(
    "AI-powered content preference and engagement analytics"
)

st.markdown(
    '<span style="background:#123b34;color:#34d399;'
    'padding:6px 12px;border-radius:20px;font-size:12px;">'
    '● DEVELOPMENT MODE • DEMO DATA</span>',
    unsafe_allow_html=True
)

st.write("")

# ---------------- DASHBOARD ----------------
if page == "Dashboard":

    st.subheader("Platform Overview")
    st.caption("Illustrative metrics for the dashboard preview")

    col1, col2, col3, col4 = st.columns(4)

    metrics = [
        (col1, "TOTAL USERS", "120", "Demo profiles"),
        (col2, "REELS WATCHED", "2,450", "Demo interactions"),
        (col3, "TOTAL LIKES", "890", "Demo likes"),
        (col4, "TOTAL SAVES", "340", "Demo saves")
    ]

    for col, title, value, note in metrics:
        with col:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-title">{title}</div>
                <div class="metric-value">{value}</div>
                <div class="metric-note">{note}</div>
            </div>
            """, unsafe_allow_html=True)

    st.write("")

    # CHARTS
    left, right = st.columns(2)

    with left:
        st.markdown("### Engagement Overview")

        fig = px.line(
            weekly,
            x="Day",
            y=["Views", "Likes"],
            markers=True,
            template="plotly_dark"
        )

        fig.update_layout(
            paper_bgcolor="#111a2e",
            plot_bgcolor="#111a2e",
            legend_title_text="Activity",
            margin=dict(l=10, r=10, t=25, b=10)
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.markdown("### Content Interests")

        fig = px.bar(
            categories,
            x="Category",
            y="Interactions",
            color="Interactions",
            template="plotly_dark"
        )

        fig.update_layout(
            paper_bgcolor="#111a2e",
            plot_bgcolor="#111a2e",
            showlegend=False,
            margin=dict(l=10, r=10, t=25, b=10)
        )

        st.plotly_chart(fig, use_container_width=True)

    st.write("")

    st.markdown("### Category Performance")

    st.dataframe(
        categories.sort_values(
            "Interactions", ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )

    st.info(
        "These are sample dashboard values. "
        "We will replace them with actual SQLite activity data."
    )

# ---------------- OTHER PAGES ----------------


elif page == "Reel Simulator":

    st.subheader("🎬 Reel Simulator")
    st.caption("Watch, interact and let AI learn your content preferences.")

    reels = get_all_reels()

    if not reels:
        st.warning("No Reels available.")
        st.stop()

    # Keep index within available Reels
    st.session_state.reel_index %= len(reels)

    current_reel = reels[st.session_state.reel_index]

    # Anonymous user information
    st.caption(f"Anonymous Session: {st.session_state.user_id}")

    # Start timer if not already started
    if "reel_start" not in st.session_state:
        st.session_state.reel_start = time.time()

    # Progress indicator
    st.progress(
        (st.session_state.reel_index + 1) / len(reels)
    )

    st.caption(
        f"REEL {st.session_state.reel_index + 1} OF {len(reels)}"
    )

    # Reel display
    st.markdown(f"""
    <div style="
        background:linear-gradient(145deg,#182b49,#34265a);
        border:1px solid #455575;
        border-radius:20px;
        padding:45px 25px;
        text-align:center;
        min-height:300px;
        display:flex;
        flex-direction:column;
        justify-content:center;
    ">
        <div style="font-size:75px;">
            {current_reel['emoji']}
        </div>
        <h2 style="color:white;">
            {current_reel['title']}
        </h2>
        <p style="color:#cbd5e1;">
            {current_reel['caption']}
        </p>
        <p style="color:#93c5fd;">
            #{current_reel['category']}
        </p>
        <p style="color:#94a3b8;font-size:13px;">
            By {current_reel['creator']}
        </p>
        <p style="color:#94a3b8;font-size:12px;">
            Duration: {current_reel['duration']} seconds
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")

    # Interaction handler
    def record_action(action):

        watch_time = time.time() - st.session_state.reel_start

        save_interaction(
            user_id=st.session_state.user_id,
            reel_id=current_reel["reel_id"],
            action=action,
            watch_seconds=watch_time
        )

        st.session_state.reel_index += 1
        st.session_state.reel_start = time.time()

        st.rerun()

    # Interaction buttons
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        if st.button("❤️ Like", use_container_width=True):
            record_action("like")

    with col2:
        if st.button("👎 Dislike", use_container_width=True):
            record_action("dislike")

    with col3:
        if st.button("🔖 Save", use_container_width=True):
            record_action("save")

    with col4:
        if st.button("⏭️ Skip", use_container_width=True):
            record_action("skip")

    st.write("")

    # Finish watching
    if st.button("✅ Finished Watching", use_container_width=True):
        record_action("complete")

    st.divider()

    # User statistics
    st.subheader("📊 Your Activity Statistics")

    stats = get_user_stats(st.session_state.user_id)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Interactions", stats["interactions"])
    c2.metric("Likes", stats["likes"])
    c3.metric("Saves", stats["saves"])
    c4.metric("Avg Watch %", f"{stats['avg_watch']}%")

    st.caption(
        f"Dislikes: {stats['dislikes']} | "
        f"Skipped: {stats['skips']}"
    )

    # Activity history
    st.subheader("🕒 Your Recent Activity")

    history = get_user_activity(st.session_state.user_id)

    if history:
        history_df = pd.DataFrame(history)

        st.dataframe(
            history_df,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Your interactions will appear here.")

    # Restart feed
    if st.button("🔄 Restart Reel Feed"):
        st.session_state.reel_index = 0
        st.session_state.reel_start = time.time()
        st.rerun()

elif page == "Instagram Import":
    st.subheader("📥 Instagram Data Import")
    st.info("ZIP and JSON export processing will be implemented here.")

elif page == "Interest Analysis":
    st.subheader("🧠 Interest Analysis")
    st.info("The ML-based user interest analysis module is coming next.")

elif page == "Behaviour Analysis":
    st.subheader("📊 Behaviour Analysis")
    st.info("User engagement clustering will be implemented here.")

elif page == "AI Recommendations":
    st.subheader("✨ AI Recommendations")
    st.info("Our TF-IDF and cosine similarity recommendation engine will be built here.")

elif page == "Interest Evolution":
    st.subheader("📈 Interest Evolution")
    st.info("Time-based content preference analysis will be implemented here.")

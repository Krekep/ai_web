import streamlit as st
import api_client

st.set_page_config(page_title="History")

if not st.session_state.get("user_id"):
    st.warning("You need to log in first.")
    st.stop()

user_id = st.session_state["user_id"]
api_key = st.session_state["api_key"]

try:
    with st.spinner("Load sessions..."):
        sessions = api_client.list_sessions(user_id, api_key)
except RuntimeError as e:
    st.error(f"Service temporally unavailable.")
    st.stop()

if not sessions:
    st.info("There is no sessions")
    st.stop()

session_options = {
    f"#{s['id']} — {s['title']} ({s['created_at'][:10]})": s["id"] for s in sessions
}
selected_label = st.selectbox("Choose session:", list(session_options.keys()))
selected_session_id = session_options[selected_label]

st.divider()

try:
    with st.spinner("Load predictions..."):
        history = api_client.get_session_predictions(
            user_id, selected_session_id, api_key
        )
except RuntimeError as e:
    st.error(f"Fail to load session: {e}")
    st.stop()

if not history:
    st.info("There is no predictions in this session.")
    st.stop()

for entry in history:
    with st.container(border=True):
        col1, col2 = st.columns([2, 1])
        with col1:
            st.markdown(f"**{entry['top_label']}**")
            st.caption(f"File: `{entry['filename']}`")
        with col2:
            st.metric("Confidence", f"{entry['top_score']:.1%}")

        with st.expander("Top-K results"):
            for i, r in enumerate(entry["top_k"], 1):
                st.write(f"{i}. **{r['label']}** — {r['score']:.4f}")

        st.caption(f"{entry['created_at']}  |  Model: `{entry['model_name']}`")

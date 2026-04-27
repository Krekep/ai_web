import streamlit as st
import api_client

st.set_page_config(
    page_title="AI Chat",
)

with st.sidebar:
    st.header("AI Web Demo")

    if st.session_state.get("user_id"):
        st.success("Authorized")
        st.caption(f"User ID: `{str(st.session_state['user_id'])[:8]}...`")
        st.caption(f"Session: `{st.session_state.get('session_id', '—')}`")
    else:
        st.warning("Non authorized")

    st.divider()

    st.subheader("Backend")
    if st.button("Check backend health", use_container_width=True):
        try:
            health = api_client.health_check()
            st.success(f"API: {health['status']}")
            st.success(f"DB: {health['database']}")
            model_status = "ok" if health["model_loaded"] else "No ok"
            st.info(f"ML Model: {model_status}")
        except RuntimeError as e:
            st.error("Service temporally unavailable.")

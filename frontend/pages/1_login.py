import streamlit as st
import api_client

st.set_page_config(page_title="Login")

with st.form("login_form"):
    user_id = st.text_input("User ID")
    api_key = st.text_input("API key", type="password")
    submitted = st.form_submit_button("Login", type="primary", use_container_width=True)

if submitted:
    if not user_id or not api_key:
        st.error("Fill all fields.")
        st.stop()

    try:
        user = api_client.get_user(user_id)
        sessions = api_client.list_sessions(user_id, api_key)
        session = (
            sessions[0]
            if sessions
            else api_client.create_session(user_id, api_key, title="First chat")
        )

        st.session_state["user_id"] = user["id"]
        st.session_state["api_key"] = api_key
        st.session_state["session_id"] = session["id"]
        st.session_state["messages"] = []

        st.success("Logged in.")
        st.rerun()
    except Exception as e:
        st.error(f"Login failed.")

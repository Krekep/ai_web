import streamlit as st
import api_client

st.set_page_config(page_title="Setup")
st.caption("Sign up for use chat")

if st.session_state.get("user_id"):
    st.success("Already authorized")
    col1, col2 = st.columns(2)
    col1.metric("User ID", str(st.session_state["user_id"])[:8] + "...")
    col2.metric("Session ID", st.session_state.get("session_id", "—"))

    st.stop()


st.subheader("Sign up")
with st.form("register_form"):
    username = st.text_input("Username")
    email = st.text_input("Email")
    submitted = st.form_submit_button(
        "Sign up", type="primary", use_container_width=True
    )

if submitted:
    if not username or not email:
        st.error("Fill all fields.")
        st.stop()

    try:
        with st.spinner("Create user..."):
            user = api_client.create_user(username, email)

        with st.spinner("Create API-key..."):
            key_data = api_client.create_api_key(user["id"], key_name="frontend-key")

        with st.spinner("Create chat..."):
            session = api_client.create_session(
                user["id"],
                api_key=key_data["token"],
                title="First chat",
            )

        st.session_state["user_id"] = user["id"]
        st.session_state["api_key"] = key_data["token"]
        st.session_state["session_id"] = session["id"]
        st.session_state["messages"] = []

        st.success("Success registration.")

        with st.expander("Your credentials", expanded=True):
            st.code(f"User ID:\n{user['id']}\n\nAPI key:\n{key_data['token']}")
            st.download_button(
                "Download credentials",
                data=f'{{"user_id":"{user["id"]}","api_key":"{key_data["token"]}"}}',
                file_name="credentials.json",
                mime="application/json",
            )

    except RuntimeError as e:
        st.error(f"Service temporally unavailable.")

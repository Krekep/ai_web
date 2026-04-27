import streamlit as st
import api_client

st.set_page_config(page_title="Chat")

if not st.session_state.get("user_id"):
    st.warning("You need to log in first.")
    st.stop()

uploaded_file = st.file_uploader(
    "Upload an image",
    type=["jpg", "jpeg", "png", "webp"],
    help="Supported: JPEG, PNG. Max 10 MB.",
)
if uploaded_file:
    st.image(uploaded_file, caption=uploaded_file.name, use_container_width=True)

    if st.button("Classify", type="primary", use_container_width=True):
        with st.spinner("Running model..."):
            try:
                result = api_client.predict_image(
                    session_id=st.session_state["session_id"],
                    file_bytes=uploaded_file.getvalue(),
                    filename=uploaded_file.name,
                    content_type=uploaded_file.type,
                    api_key=st.session_state["api_key"],
                )
            except RuntimeError as e:
                st.error(f"Prediction failed.")
                st.stop()

        st.success(f"**{result['top_label']}** — {result['top_score']:.1%}")

        st.subheader("Top predictions")
        top_k = result["top_k"]
        labels = [r["label"] for r in top_k]
        scores = [round(r["score"] * 100, 2) for r in top_k]

        st.bar_chart(
            data={"Score (%)": scores},
            x_label="Class",
            y_label="Confidence (%)",
        )

        with st.expander("Full results"):
            for i, r in enumerate(top_k, 1):
                st.write(f"{i}. **{r['label']}** — {r['score']:.4f}")

        with st.expander("Metadata"):
            st.caption(f"Model: `{result['model_name']}`")
            st.caption(f"Session: `{result['session_id']}`")
            st.caption(f"Prediction ID: `{result['id']}`")
            st.caption(f"Time: {result['created_at']}")

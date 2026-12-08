import asyncio
import json
import streamlit as st

from client.rag_demo import ask_question


st.set_page_config(page_title="Secure Enterprise Assistant")
st.title("Secure Enterprise Assistant")

with st.form("enterprise_question"):
    question = st.text_area("Enterprise question", max_chars=2000)
    submitted = st.form_submit_button("Ask")

if submitted:
    if not question.strip():
        st.warning("Enter a question.")
        st.stop()

    try:
        with st.spinner("Checking access and looking for evidence…"):
            result = asyncio.run(ask_question(question.strip()))
    except Exception:
        st.error("The assistant could not complete this request.")
        st.stop()

    if result.is_error:
        st.error("The request was denied or could not be completed.")
        st.stop()

    payload = result.structured_content
    if payload is None and len(result.content) == 1:
        block = result.content[0]
        if block.type == "text":
            try:
                payload = json.loads(block.text)
            except json.JSONDecodeError:
                payload = None
    if not isinstance(payload, dict):
        st.error("The assistant returned an unexpected response.")
        st.stop()

    status = payload.get("status")
    if status == "answered":
        st.subheader("Answer")
        st.text(payload["answer"])
        st.subheader("Sources")
        for citation in payload["citations"]:
            st.text(f'{citation["source_id"]} · {citation["document_id"]}')
    elif status == "insufficient_evidence":
        st.info("There is insufficient authorized evidence to answer this question.")
    else:
        st.error("The assistant returned an unrecognized outcome.")

    if payload.get("request_id"):
        st.caption(f'Request ID · {payload["request_id"]}')
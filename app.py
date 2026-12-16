import os
import streamlit as st
from src.cloud_generate import ask

st.set_page_config(
    page_title="EvidenceIQ",
    page_icon="🔎",
    layout="wide"
)

st.title("EvidenceIQ")
st.subheader("Evidence-Grounded AI Research Assistant")
st.caption("Retrieval-Augmented Generation | NIST AI Risk Management")

with st.sidebar:
    st.header("Configuration")
    key = st.text_input("Groq API Key", type="password")
    st.info("Answers are grounded in indexed NIST documents.")
    st.caption("API key is not saved to disk.")

question = st.text_area(
    "Ask a question",
    placeholder="What are the four functions of the NIST AI RMF?"
)

if st.button("Generate Answer", type="primary"):
    if not question.strip():
        st.warning("Please enter a question.")
    elif not key.strip():
        st.warning("Please enter your Groq API key.")
    else:
        previous_key = os.environ.get("GROQ_API_KEY")
        os.environ["GROQ_API_KEY"] = key.strip()

        try:
            with st.spinner("Retrieving evidence and analysing..."):
                result = ask(question.strip())

            if result["status"] == "insufficient_evidence":
                st.warning("Insufficient evidence")
            else:
                st.success("Answer available")

            st.markdown("### Answer")
            st.write(result["answer"])

            st.markdown("### Source Citations")
            for i, ref in enumerate(result.get("citations", []), 1):
                with st.expander(f"Source {i}: {ref['document']}"):
                    st.write("PDF page:", ref["page"])
                    st.write("Similarity:", ref.get("similarity"))
                    st.write("Chunk ID:", ref.get("chunk_id"))
                    st.link_button("View original source", ref["url"])

            st.caption(f"Status: {result['status']}")
            st.caption(f"LLM used: {result.get('llm_used', False)}")

        except Exception:
            st.error("Unable to complete the request. Check API access and local index.")

        finally:
            if previous_key is None:
                os.environ.pop("GROQ_API_KEY", None)
            else:
                os.environ["GROQ_API_KEY"] = previous_key

st.divider()
st.caption("EvidenceIQ | AI Risk and Governance Research | Research Prototype")

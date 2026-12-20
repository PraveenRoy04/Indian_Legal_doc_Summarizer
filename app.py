"""Streamlit UI for the Indian Legal Document Summarizer."""

from pathlib import Path

import streamlit as st

import summarizer

SAMPLE_PDF = Path(__file__).parent / "samples" / "sample_rental_agreement.pdf"

st.set_page_config(page_title="Indian Legal Document Summarizer", page_icon="📜", layout="centered")
st.title("📜 Indian Legal Document Summarizer")
st.write(
    "Upload a legal document (judgment, agreement, notice, act) as a PDF and get a short, "
    "readable summary. Long documents are summarised section by section."
)
st.caption("For understanding documents faster, not legal advice. Always read the original.")

uploaded = st.file_uploader("PDF document", type="pdf")
use_sample = st.toggle("Try the sample rental agreement", value=False, disabled=uploaded is not None)
length = st.radio("Summary length", list(summarizer.LENGTHS), index=1, horizontal=True)

source = uploaded if uploaded is not None else (SAMPLE_PDF if use_sample else None)
if source is None:
    st.info("Upload a PDF or switch on the sample to begin.")
    st.stop()

with st.spinner("Extracting text…"):
    text = summarizer.extract_text(source)
if not text:
    st.error("No text found in this PDF. It may be a scanned image; run OCR on it first.")
    st.stop()

words = len(text.split())
st.success(f"Extracted {words:,} words.")
with st.expander("Show extracted text"):
    st.text(text[:20_000] + ("\n…" if len(text) > 20_000 else ""))

if st.button("Summarise", type="primary"):
    bar = st.progress(0.0, text="Loading model (the first run downloads it)…")
    try:
        result = summarizer.summarize(text, length, progress=lambda p: bar.progress(p, text="Summarising…"))
    except Exception as err:
        bar.empty()
        st.error(f"Summarisation failed: {err}")
        st.stop()
    bar.empty()
    st.subheader("📝 Summary")
    st.write(result.text)
    st.caption(f"{result.input_tokens:,} tokens in {result.chunks} section(s) → {len(result.text.split())} words")
    name = Path(getattr(source, "name", str(source))).stem
    st.download_button("📥 Download summary", result.text, file_name=f"{name}_summary.txt", mime="text/plain")

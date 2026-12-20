# Indian Legal Document Summarizer

A Streamlit web app that reads a legal PDF (a judgment, agreement, legal notice or act) and writes a short, readable summary with the **BART** summarisation model. It runs locally and needs no API key.

![Screenshot](docs/screenshot.jpg)

> For understanding documents faster. It is not legal advice: always read the original document.

## Features

- Upload a PDF, or try the included **fictional sample rental agreement**
- **Handles long documents:** text is split into sections that fit the model, each is summarised, then the section summaries are combined (map-reduce)
- Three summary lengths: Short, Medium, Detailed
- Shows the extracted text and the document size in tokens
- One-click download of the summary as a `.txt` file
- Clear messages for scanned PDFs without a text layer
- Runs on CPU, and uses a GPU automatically if available

## Quick start

```bash
git clone https://github.com/PraveenRoy04/Indian_Legal_doc_Summarizer.git
cd Indian_Legal_doc_Summarizer
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open <http://localhost:8501>. The first summary downloads the model (about 1.6 GB) and is slower. After that, a 2–3 page document takes under a minute on a typical laptop CPU.

### Optional settings

Copy `.env.example` to `.env` only if you want to change something:

| Variable | Default | Meaning |
|---|---|---|
| `SUMMARY_MODEL` | `facebook/bart-large-cnn` | any Hugging Face seq2seq summarisation model, e.g. `sshleifer/distilbart-cnn-12-6` (smaller, faster) |
| `HF_TOKEN` | not set | only for higher Hugging Face download rate limits |

## How it works

1. **Extract:** `pdfplumber` reads the text of every page. Broken lines and hyphenated words are joined.
2. **Split:** the text is tokenised and cut into sections of 900 tokens, because BART reads at most 1,024 tokens at a time.
3. **Summarise each section** with beam search.
4. **Combine:** if there was more than one section, the section summaries are summarised again into one final summary.

The logic is in `summarizer.py` and the interface in `app.py`.

## Run the tests

```bash
pip install -r requirements-dev.txt
pytest
```

The tests cover text cleaning, chunking, PDF extraction and the two-pass logic. They use a fake model, so they need no download.

## Project structure

```
app.py                         # Streamlit UI
summarizer.py                  # PDF text extraction + chunked BART summarisation
samples/sample_rental_agreement.pdf   # fictional demo document
scripts/make_sample_pdf.py     # regenerates the sample
tests/                         # pytest tests
```

## Limitations

- BART was trained on news articles. It picks out the key sentences well, but it does not understand legal reasoning and can miss important clauses. Check anything that matters in the original.
- Scanned PDFs need OCR before they can be summarised.
- English documents only.

## Tech stack

Python · Hugging Face Transformers · BART (facebook/bart-large-cnn) · PyTorch · pdfplumber · Streamlit · pytest

## License

[PolyForm Noncommercial 1.0.0](LICENSE). Free to use, study and modify for learning and other non-commercial purposes. Commercial use is not allowed without permission. The BART model is provided by Meta/Hugging Face under its own license.

Made by [Praveen Roy](https://github.com/PraveenRoy04).

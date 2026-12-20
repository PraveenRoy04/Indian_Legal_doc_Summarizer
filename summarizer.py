"""Summarise long documents with BART.

BART reads at most 1,024 tokens at a time, so long documents are summarised in
two passes ("map-reduce"): each chunk is summarised, then the chunk summaries
are summarised again into one final summary.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from functools import lru_cache
from typing import BinaryIO, Callable

import pdfplumber

MODEL_NAME = os.getenv("SUMMARY_MODEL", "facebook/bart-large-cnn")
CHUNK_TOKENS = 900  # stay safely below BART's 1,024-token limit

LENGTHS = {  # (min, max) tokens per summary
    "Short": (40, 120),
    "Medium": (80, 220),
    "Detailed": (150, 380),
}


@dataclass
class Summary:
    text: str
    chunks: int
    input_tokens: int


def extract_text(pdf: str | BinaryIO) -> str:
    """Text of all pages. Pages without a text layer (scans) are skipped."""
    with pdfplumber.open(pdf) as doc:
        pages = [(page.extract_text() or "") for page in doc.pages]
    return clean_text("\n".join(pages))


def clean_text(text: str) -> str:
    text = re.sub(r"-\n(\w)", r"\1", text)      # join words hyphenated across lines
    text = re.sub(r"(?<!\n)\n(?!\n)", " ", text)  # single line breaks inside a paragraph -> space
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def split_into_chunks(token_ids: list[int], size: int = CHUNK_TOKENS) -> list[list[int]]:
    return [token_ids[i:i + size] for i in range(0, len(token_ids), size)]


@lru_cache(maxsize=1)
def load_model(model_name: str = MODEL_NAME):
    """Download (first run, ~1.6 GB for bart-large-cnn) and load the model once."""
    import torch
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    return tokenizer, model.to(device).eval(), device


def _generate(tokenizer, model, device, token_ids: list[int], min_len: int, max_len: int) -> str:
    import torch

    inputs = torch.tensor([token_ids], device=device)
    with torch.inference_mode():
        output = model.generate(
            inputs, attention_mask=torch.ones_like(inputs), num_beams=4,
            min_length=min_len, max_length=max_len, no_repeat_ngram_size=3, early_stopping=True,
        )
    return tokenizer.decode(output[0], skip_special_tokens=True).strip()


def summarize(
    text: str,
    length: str = "Medium",
    progress: Callable[[float], None] | None = None,
) -> Summary:
    if not text.strip():
        raise ValueError("The document has no extractable text (it may be a scanned image).")
    tokenizer, model, device = load_model()
    min_len, max_len = LENGTHS[length]

    ids = tokenizer.encode(text, add_special_tokens=False)
    chunks = split_into_chunks(ids)
    partial = []
    for i, chunk in enumerate(chunks):
        # Short chunks can't produce a summary longer than themselves.
        chunk_min = min(min_len, max(10, len(chunk) // 4))
        partial.append(_generate(tokenizer, model, device, chunk, chunk_min, max_len))
        if progress:
            progress((i + 1) / (len(chunks) + 1))

    combined = " ".join(partial)
    if len(chunks) > 1:
        combined_ids = tokenizer.encode(combined, add_special_tokens=False)[: CHUNK_TOKENS]
        combined = _generate(tokenizer, model, device, combined_ids, min_len, max_len)
    if progress:
        progress(1.0)
    return Summary(text=combined, chunks=len(chunks), input_tokens=len(ids))

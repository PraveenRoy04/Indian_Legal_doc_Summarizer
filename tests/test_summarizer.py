from pathlib import Path

import pytest

import summarizer

SAMPLE = Path(__file__).resolve().parent.parent / "samples" / "sample_rental_agreement.pdf"


def test_clean_text_joins_broken_lines():
    assert summarizer.clean_text("inflam-\nmable goods\nare not\n\n\n\nallowed") == "inflammable goods are not\n\nallowed"


def test_chunks_cover_every_token():
    chunks = summarizer.split_into_chunks(list(range(2000)), size=900)
    assert [len(c) for c in chunks] == [900, 900, 200]
    assert sum(chunks, []) == list(range(2000))


def test_extract_text_from_sample_pdf():
    text = summarizer.extract_text(SAMPLE)
    assert "security deposit" in text.lower()
    assert len(text.split()) > 500


def test_empty_text_is_rejected():
    with pytest.raises(ValueError):
        summarizer.summarize("   ")


class FakeTokenizer:
    def encode(self, text, add_special_tokens=False):
        return list(range(len(text.split())))


def test_long_text_is_summarised_in_two_passes(monkeypatch):
    calls = []
    monkeypatch.setattr(summarizer, "load_model", lambda: (FakeTokenizer(), None, "cpu"))
    monkeypatch.setattr(summarizer, "_generate", lambda tok, model, dev, ids, lo, hi: calls.append(len(ids)) or "part")
    result = summarizer.summarize("word " * 2000, "Short")
    assert result.chunks == 3                     # 900 + 900 + 200 tokens
    assert calls == [900, 900, 200, 3]            # three chunk summaries, then one final pass
    assert result.text == "part"

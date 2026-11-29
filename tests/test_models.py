"""Opt-in, synthetic smoke tests for the real document and embedding adapters."""

import math
from pathlib import Path

import pytest
from agent_bucket.config import Settings
from agent_bucket.embeddings import FastEmbedder
from agent_bucket.parsing import DocumentParser

pytestmark = pytest.mark.models


def test_docling_extracts_text_from_synthetic_pdf() -> None:
    pdf = Path(__file__).parent / "fixtures" / "synthetic-layout.pdf"
    text = DocumentParser().parse(pdf.name, pdf.read_bytes())
    assert "Synthetic document adapter smoke test" in text


def test_fastembed_returns_finite_vectors_at_configured_dimensions(tmp_path: Path) -> None:
    settings = Settings(_env_file=None, data_dir=tmp_path, embedding_provider="fastembed")
    vectors = FastEmbedder(settings).embed(["Synthetic document on local backups", "Find backups"])
    assert len(vectors) == 2
    assert all(len(v) == settings.embedding_dimensions for v in vectors)
    assert all(math.isfinite(value) for v in vectors for value in v)
    assert all(any(value != 0 for value in v) for v in vectors)

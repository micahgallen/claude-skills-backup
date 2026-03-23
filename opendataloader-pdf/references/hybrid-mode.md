# Hybrid Mode — AI-Powered Extraction for Complex Documents

Hybrid mode routes complex pages (scanned content, complex tables, formulas, charts) to an AI backend while keeping simple pages on the fast Java path.

## When to Use Hybrid Mode

- Scanned PDFs or images of text (OCR needed)
- Complex tables with merged cells, no borders, or nested structures
- Mathematical formulas
- Charts that need description
- Mixed documents where some pages are simple and others are complex

## Setup

Install with hybrid dependencies:
```bash
pip install "opendataloader-pdf[hybrid]"
```

Start the backend server:
```bash
opendataloader-pdf-hybrid --port 5002
```

### Server Options

| Flag | Description |
|------|-------------|
| `--port 5002` | Server port |
| `--force-ocr` | Enable OCR for scanned documents |
| `--ocr-lang "en,ko,ja"` | OCR languages |
| `--enrich-formula` | Extract mathematical formulas |
| `--enrich-picture-description` | Generate descriptions for charts/images |

Combined example:
```bash
opendataloader-pdf-hybrid --port 5002 --force-ocr --ocr-lang "en" --enrich-formula --enrich-picture-description
```

## Using Hybrid Mode

```python
import opendataloader_pdf

opendataloader_pdf.convert(
    input_path="complex_document.pdf",
    output_dir="output/",
    format="markdown",
    hybrid="docling-fast",
    quiet=True
)
```

### Important: Full Mode for Enrichments

When using `--enrich-formula` or `--enrich-picture-description` on the server, the client **must** use `hybrid_mode="full"`. Otherwise enrichments are silently skipped:

```python
opendataloader_pdf.convert(
    input_path="math_paper.pdf",
    output_dir="output/",
    format="markdown",
    hybrid="docling-fast",
    hybrid_mode="full",  # Required for enrichments!
    quiet=True
)
```

### Auto vs Full Mode

- **`auto`** (default): Triages each page — simple pages stay on Java, complex pages go to backend. Faster for mixed documents.
- **`full`**: Sends every page to the backend. Required when using enrichments. Slower but more thorough.

### Fallback

Use `hybrid_fallback=True` to fall back to Java-only if the backend is unavailable:

```python
opendataloader_pdf.convert(
    input_path="document.pdf",
    output_dir="output/",
    format="markdown",
    hybrid="docling-fast",
    hybrid_fallback=True,
    quiet=True
)
```

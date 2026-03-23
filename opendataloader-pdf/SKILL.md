---
name: opendataloader-pdf
description: Convert PDFs to clean Markdown, JSON, HTML, or plain text using OpenDataLoader PDF — a high-accuracy, deterministic PDF extraction tool. Use this skill whenever the user wants to extract content from a PDF, convert a PDF to markdown, load a PDF for context, prepare PDFs for RAG pipelines, parse tables or structured data from PDFs, or process batches of PDF files. Also trigger when users mention PDF extraction, PDF parsing, PDF to text, reading PDFs, or loading document context from PDF files — even if they don't explicitly say "opendataloader".
---

# OpenDataLoader PDF — PDF to Markdown Conversion

Convert PDFs into clean, structured Markdown (or JSON/HTML/text) using the `opendataloader-pdf` Python package. This tool uses deterministic layout analysis (no GPU needed) and is ranked #1 in PDF extraction benchmarks with 0.90 overall accuracy.

## Prerequisites

Before first use, ensure the following are installed:

1. **Java 11+** — Required by the underlying extraction engine
   - Check: `java -version`
   - Install if missing: download from https://adoptium.net/ or `winget install EclipseAdoptium.Temurin.21.JDK`
2. **Python package** — Install with:
   ```bash
   pip install opendataloader-pdf
   ```

If either is missing, tell the user what needs to be installed before proceeding.

## Quick Start — Converting a PDF

The fastest path to markdown output:

```python
import opendataloader_pdf

opendataloader_pdf.convert(
    input_path="document.pdf",
    output_dir="output/",
    format="markdown",
    quiet=True
)
```

This produces `output/document.md`. For multiple files, pass a list to avoid repeated JVM startup overhead:

```python
opendataloader_pdf.convert(
    input_path=["file1.pdf", "file2.pdf"],
    output_dir="output/",
    format="markdown",
    quiet=True
)
```

**CLI alternative** (when a quick one-liner is easier):
```bash
opendataloader-pdf --format markdown --output-dir output/ --quiet document.pdf
```

## Choosing the Right Format

| Goal | Format | Notes |
|------|--------|-------|
| Feed into LLM context | `markdown` | Clean, readable, best for most use cases |
| Preserve images inline | `markdown-with-images` | Base64-embedded images in markdown |
| Complex table layouts | `markdown-with-html` | Uses HTML tables where markdown tables break |
| Structured data / RAG | `json` | Every element has type, page number, bounding box |
| Plain text extraction | `text` | No formatting, just text content |
| Multiple formats at once | `"markdown,json"` | Comma-separated list |

For LLM context files, `markdown` is almost always the right choice. Use `json` when you need to chunk by semantic element for RAG, or when bounding-box positions matter.

## Common Options

Use these parameters to handle real-world PDF quirks:

```python
opendataloader_pdf.convert(
    input_path="document.pdf",
    output_dir="output/",
    format="markdown",
    pages="1,3,5-10",              # Specific pages only
    password="secret",              # Encrypted PDFs
    include_header_footer=False,    # Skip headers/footers (default)
    keep_line_breaks=False,         # Let the tool reflow text (default)
    image_output="off",             # Skip image extraction
    reading_order="xycut",          # XY-Cut++ for multi-column layouts (default)
    table_method="cluster",         # Better for borderless tables
    sanitize=True,                  # Replace PII (emails, phones, IPs)
    quiet=True,
)
```

For the full list of options, read `references/options.md` in this skill directory.

## Workflow: PDF to Context File

When a user asks you to convert a PDF for use as context, follow this pattern:

1. **Write a small Python script** that calls `opendataloader_pdf.convert()` with `format="markdown"` and an output directory
2. **Run the script** to produce the `.md` file
3. **Read the output markdown** to verify it looks correct
4. **Report back** with a summary of what was extracted (page count, sections found, any issues)

If the PDF has complex tables or is a scanned document and the basic conversion looks poor, suggest the user install hybrid mode (`pip install "opendataloader-pdf[hybrid]"`) and start the backend server. See `references/hybrid-mode.md` for details.

## Batch Processing

For directories of PDFs, pass the folder path directly — this uses a single JVM instance:

```python
opendataloader_pdf.convert(
    input_path="/path/to/pdf/folder/",
    output_dir="output/",
    format="markdown",
    quiet=True
)
```

**Important**: Never call `convert()` in a loop for individual files. Always pass a list or directory to avoid JVM startup overhead per file.

## JSON Output for RAG

When the user needs structured chunks for a RAG pipeline, use `format="json"`. The output contains an array of elements, each with:
- `type`: heading, paragraph, table, list, image, formula, etc.
- `content`: the text content
- `page number`: source page
- `bounding box`: `[x0, y0, x1, y1]` coordinates for citation
- `heading level`: 1-6 for headings

This enables semantic chunking — group paragraphs under their parent heading, merge small elements, or split by page. See `references/json-schema.md` for the full structure.

## Page Separators in Markdown

To insert page markers in the markdown output (useful for long documents):

```python
opendataloader_pdf.convert(
    input_path="document.pdf",
    output_dir="output/",
    format="markdown",
    markdown_page_separator="\n\n---\n*Page %page-number%*\n\n",
    quiet=True
)
```

The `%page-number%` placeholder gets replaced with the actual page number.

## Troubleshooting

- **"java: command not found"** — Java 11+ must be installed and on PATH
- **Poor table extraction** — Try `table_method="cluster"` for borderless tables
- **Scanned PDF / images of text** — Requires hybrid mode with OCR
- **Multi-column layout reads wrong** — `reading_order="xycut"` is on by default; if still wrong, try hybrid mode
- **Garbled characters** — Try `replace_invalid_chars=" "` to clean up encoding issues

## Reference Files

Read these for deeper details when needed:
- `references/options.md` — Complete parameter reference
- `references/hybrid-mode.md` — Hybrid AI mode for complex documents (OCR, formulas, charts)
- `references/json-schema.md` — Full JSON output schema for RAG use cases

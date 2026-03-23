# OpenDataLoader PDF — Complete Options Reference

## Python API: `opendataloader_pdf.convert()`

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `input_path` | `str` or `list[str]` | required | Single PDF path, list of paths, or directory |
| `output_dir` | `str` | input dir | Output directory |
| `password` | `str` | None | Password for encrypted PDFs |
| `format` | `str` or `list[str]` | `"json"` | Output format(s): `json`, `text`, `html`, `pdf`, `markdown`, `markdown-with-html`, `markdown-with-images` |
| `quiet` | `bool` | `False` | Suppress logging output |
| `pages` | `str` | None | Page range, e.g. `"1,3,5-7"` |
| `keep_line_breaks` | `bool` | `False` | Preserve original line breaks |
| `replace_invalid_chars` | `str` | None | Character to replace invalid Unicode chars |
| `use_struct_tree` | `bool` | `False` | Use PDF structure tags (for tagged PDFs) |
| `table_method` | `str` | `"default"` | `"default"` (border-based) or `"cluster"` (border + cluster analysis) |
| `reading_order` | `str` | `"xycut"` | `"off"` or `"xycut"` (XY-Cut++ algorithm) |
| `include_header_footer` | `bool` | `False` | Include headers and footers in output |
| `detect_strikethrough` | `bool` | `False` | Detect strikethrough text (experimental) |
| `sanitize` | `bool` | `False` | Replace PII: emails, phones, IPs, credit cards, URLs |
| `content_safety_off` | `str` or `list[str]` | None | Disable safety filters: `all`, `hidden-text`, `off-page`, `tiny`, `hidden-ocg` |

### Image Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `image_output` | `str` | `"external"` | `"off"`, `"embedded"` (Base64), `"external"` (file refs) |
| `image_format` | `str` | `"png"` | `"png"` or `"jpeg"` |
| `image_dir` | `str` | None | Custom directory for extracted images |

### Page Separator Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `markdown_page_separator` | `str` | None | Separator between pages in markdown. Use `%page-number%` placeholder |
| `text_page_separator` | `str` | None | Separator between pages in text output |
| `html_page_separator` | `str` | None | Separator between pages in HTML output |

### Hybrid Mode Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `hybrid` | `str` | `"off"` | Backend: `"off"` or `"docling-fast"` |
| `hybrid_mode` | `str` | `"auto"` | `"auto"` (dynamic triage) or `"full"` (all pages to backend) |
| `hybrid_url` | `str` | None | Custom hybrid server URL |
| `hybrid_timeout` | `str` | `"30000"` | Request timeout in milliseconds |
| `hybrid_fallback` | `bool` | `False` | Fallback to Java-only on backend error |

## CLI Equivalents

CLI flags use kebab-case. Python underscores become hyphens:

```bash
opendataloader-pdf input.pdf \
  --output-dir output/ \
  --format markdown \
  --pages "1,3,5-10" \
  --password mypass \
  --table-method cluster \
  --reading-order xycut \
  --image-output off \
  --sanitize \
  --quiet
```

Multiple input files:
```bash
opendataloader-pdf file1.pdf file2.pdf /path/to/folder/
```

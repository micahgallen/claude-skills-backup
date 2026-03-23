# JSON Output Schema

When using `format="json"`, the output is a structured document with metadata and a flat array of content elements.

## Top-Level Structure

```json
{
  "file name": "document.pdf",
  "number of pages": 10,
  "author": "Author Name",
  "title": "Document Title",
  "creation date": "2024-01-01T00:00:00Z",
  "modification date": "2024-01-01T00:00:00Z",
  "kids": [ ... ]
}
```

## Element Types

Every element in the `kids` array has at minimum:
- `type` — Element type (see below)
- `id` — Unique element ID
- `page number` — Source page (1-indexed)
- `bounding box` — `[x0, y0, x1, y1]` coordinates

### Paragraph
```json
{
  "type": "paragraph",
  "id": 2,
  "page number": 1,
  "bounding box": [72.0, 650.0, 540.0, 700.0],
  "font": "Helvetica",
  "font size": 12.0,
  "text color": "[0.0]",
  "content": "Paragraph text..."
}
```

### Heading
```json
{
  "type": "heading",
  "id": 1,
  "heading level": 1,
  "page number": 1,
  "bounding box": [72.0, 700.0, 540.0, 730.0],
  "font": "Helvetica-Bold",
  "font size": 24.0,
  "content": "Document Title"
}
```

### Table
```json
{
  "type": "table",
  "id": 3,
  "page number": 2,
  "bounding box": [72.0, 400.0, 540.0, 600.0],
  "number of rows": 3,
  "number of columns": 4,
  "rows": [
    {
      "type": "table row",
      "row number": 1,
      "cells": [
        {
          "type": "table cell",
          "row number": 1,
          "column number": 1,
          "row span": 1,
          "column span": 1,
          "kids": [{"type": "paragraph", "content": "Cell text"}]
        }
      ]
    }
  ]
}
```

### List
```json
{
  "type": "list",
  "id": 5,
  "page number": 4,
  "numbering style": "bullet",
  "number of list items": 3,
  "list items": [
    {
      "type": "list item",
      "page number": 4,
      "bounding box": [72.0, 500.0, 540.0, 520.0],
      "content": "List item text"
    }
  ]
}
```

### Image
```json
{
  "type": "image",
  "id": 4,
  "page number": 3,
  "bounding box": [72.0, 400.0, 540.0, 650.0],
  "source": "image_0001.png"
}
```

### Other Types

- `caption` — Figure/table captions
- `formula` — Mathematical formulas (hybrid mode)
- `picture` — Embedded pictures
- `header` — Page headers (only with `include_header_footer=True`)
- `footer` — Page footers (only with `include_header_footer=True`)
- `text block` — Generic text blocks

## RAG Chunking Strategies

### By semantic element
Each paragraph/heading/list becomes its own chunk with page + bbox metadata.

### By section
Group elements under their parent heading. Walk the kids array and start a new chunk at each heading.

### With minimum size
Merge adjacent elements until reaching a minimum character threshold (e.g., 200 chars).

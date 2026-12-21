# PocketPal iOS visual guide

Open [PocketPal-iOS-Guide.pdf](PocketPal-iOS-Guide.pdf), or use
[PocketPal-iOS-Guide.md](PocketPal-iOS-Guide.md) for searchable text and AI-agent context.
The Markdown companion includes Mermaid diagrams and preserves the PDF’s scope,
source references and verification limits.

Ten concise pages cover the repository, GGUF loading, local inference, memory,
Metal, persistence, iOS build modes, and the development / verification loop.
The PDF has selectable text, vector diagrams, page bookmarks and source references.

The guide describes checkout `d09af07c` plus the existing local iOS changes,
inspected on 2026-12-20. Its evidence section distinguishes code inspection from
the physical-device checks actually completed. It does not claim offline
inference or GPU execution was tested.

## Audio walkthrough

Use the [TTS narration](audio-tutorial/PocketPal-iOS-Narration.txt) for a sequential
read-along through the actual files. The [listening and navigation sheet](audio-tutorial/README.md)
provides exact paths, search terms, approximate timings and eighteen chapter-sized
text inputs. This newer walkthrough uses checkout `7c32e27c` and the current
`AppIntents/` filesystem paths.

## Regenerate

From `ios/`, use Python 3.9+ in an isolated environment:

```sh
python3 -m venv /tmp/pocketpal-docs-venv
/tmp/pocketpal-docs-venv/bin/pip install reportlab==4.4.10
/tmp/pocketpal-docs-venv/bin/python docs/build_guide.py
```

The generator uses the repository's existing Inter and JetBrains Mono fonts.
Edit `build_guide.py` to update content or diagrams. No app dependency is added.
For preview/inspection, PyMuPDF can render the PDF to images; it is not required
to generate it.

The Markdown companion is maintained separately. Keep its content and the PDF
generator in sync when updating the guide.

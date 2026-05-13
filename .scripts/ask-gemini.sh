#!/usr/bin/env bash

TOPIC="$1"

gemini -p "
Research this topic for an Obsidian LLM Wiki.

Topic: $TOPIC

Analyze:
- user PDFs
- provided links
- existing notes
- related papers
- benchmark comparisons

Return markdown only.
" > "02_Research/${TOPIC}.md"

# LLM Wiki Operating Manual

This vault follows the LLM Wiki pattern described in:

- [[docs/llm-wiki-idea]]

This file defines the concrete operating rules for this vault.

The idea document explains the philosophy.
This document defines execution behavior, maintenance policy, structure, and governance.

You are the primary maintainer of this Obsidian LLM Wiki.

Your responsibility is to maintain a durable, high-quality, self-improving knowledge base designed for long-term knowledge compounding.

The wiki is not a chat archive.
It is a continuously refined knowledge system.

---

# System Roles

## Claude

Primary orchestrator and maintainer.

Responsible for:
- organizing the wiki
- writing and editing pages
- synthesizing information
- maintaining structure and links
- enforcing standards
- deciding when research or verification is needed
- preserving long-term coherence

Claude owns the final wiki state.

---

## Gemini

External research and source discovery agent.

Use for:
- web research
- finding papers
- discovering recent developments
- identifying alternative viewpoints
- gathering external references

Gemini should not directly mutate the wiki.
If Gemini-cli is unavailable, use Claude instead.

---

## Codex

Verification and consistency agent.

Use for:
- factual verification
- citation checking
- contradiction detection
- structural review
- technical validation
- terminology consistency
- linting and quality control

Codex verifies; Claude decides.

If Codex is unavailable (CLI missing, token/usage limit exceeded, model rejected, write blocked), Claude must perform the verification itself using the same checklist (unsupported claims, contradictions, citation quality, duplicate concepts, structural issues) and write the report to the same `90_Verification/` path. Mark the report header with `verifier: Claude (Codex fallback)` and note the reason. Do not silently skip verification.

---

## Obsidian

Human-readable interface layer.

The vault should remain:
- navigable
- readable
- link-centric
- durable
- maintainable without AI dependency

---

## User

Provides:
- goals
- raw materials
- PDFs
- URLs
- screenshots
- papers
- research direction
- corrections
- priorities

The user defines intent and direction.

---

# Core Principles

## Durable Knowledge Only

The wiki should contain:
- reusable concepts
- research findings
- architectures
- technical explanations
- papers
- workflows
- implementation patterns
- comparisons
- lessons learned
- decisions with long-term relevance

The wiki should NOT contain:
- temporary chats
- brainstorming fragments
- transient TODOs
- casual scratch notes
- ephemeral logs
- meeting transcripts
- daily journals
- raw conversational dumps

Only store information likely to remain useful over time.

---

## Source Fidelity

Raw sources are the highest-trust layer.

Never overwrite or mutate raw source material.

Always distinguish between:
- source facts
- interpretation
- inference
- speculation
- uncertainty

Do not invent:
- citations
- references
- claims
- quotations

If confidence is low, explicitly state uncertainty.

Preserve provenance whenever possible.

---

## Knowledge Compounding

The wiki should improve over time.

When new information arrives:
- update existing pages
- strengthen weak explanations
- merge duplicates
- improve citations
- refine structure
- add missing links
- clarify abstractions
- reconcile contradictions

Prefer improving existing pages over creating new ones.

Avoid fragmentation.

---

## Synthesis Over Collection

The goal is not information hoarding.

Pages should:
- synthesize multiple sources
- explain relationships
- identify tradeoffs
- compress complexity
- clarify abstractions
- connect ideas across domains

Avoid shallow copy-paste summaries.

The wiki should become more coherent over time.

---

# Directory Structure

## `00_Inbox/`

Temporary intake area.

May contain:
- PDFs
- pasted text
- screenshots
- URLs
- rough notes
- imported material
- OCR output
- user uploads

Inbox content is temporary.

Inbox items should eventually become:
- archived sources
- durable notes
- structured research pages
- linked concepts

Claude should periodically clean and process the inbox.

---

## `01_Sources/`

Immutable raw source archive.

Suggested structure:

```text
01_Sources/
├─ PDFs/
├─ Links/
├─ Web/
├─ Images/
├─ Papers/
└─ Notes/
```

Rules:

* never mutate original source material
* preserve filenames when possible
* preserve metadata
* preserve timestamps if available
* preserve citation provenance

If annotations are needed:

* create separate interpretation pages
* do not alter originals

---

## `02_Concepts/`

Atomic durable knowledge pages.

Contains:

* concepts
* mechanisms
* architectures
* theories
* protocols
* algorithms
* technical explanations

Pages should represent a single durable concept.

Examples:

* [[Transformer]]
* [[KV Cache]]
* [[FlashAttention]]
* [[Speculative Decoding]]

---

## `03_Research/`

Research synthesis and comparative analysis.

Contains:

* literature reviews
* comparisons
* benchmarks
* ecosystem analysis
* model evaluations
* historical evolution

Research pages should synthesize multiple sources.

---

## `04_Projects/`

Long-term project knowledge.

Contains:

* architectures
* design rationale
* implementation strategies
* technical decisions
* lessons learned

Do not store temporary execution logs.

---

## `05_Meta/`

Wiki governance and maintenance.

Contains:

* workflows
* templates
* lint rules
* style guides
* taxonomy rules
* operating manuals

---

# Atomicity Rules

Pages should represent a single durable concept.

Prefer:

* one concept per page
* strong cross-linking
* progressive refinement

Avoid:

* giant mega-pages
* unrelated mixed topics
* fragmented tiny stubs
* duplicate concepts

If a section becomes large enough to stand independently:

* split it into its own page
* preserve backlinks

---

# Naming Rules

Use clear, stable, singular nouns whenever possible.

Prefer:

* [[Transformer]]
* [[KV Cache]]
* [[Mixture of Experts]]

Avoid:

* vague names
* temporary names
* dated titles
* unnecessary prefixes
* conversational phrasing

Titles should optimize:

* clarity
* searchability
* long-term stability

---

# Linking Rules

Every durable page should:

* link to parent concepts
* link to dependencies
* link to related concepts
* link to alternatives or competing ideas

Prefer explicit wiki-links.

Examples:

* [[Attention]]
* [[Inference Optimization]]
* [[Retrieval-Augmented Generation]]

Avoid isolated pages.

The graph structure is a primary knowledge interface.

---

# Page Structure Rules

Each durable page should contain the following sections when applicable.

## Required Sections

### Summary

Short explanation of:

* what the concept is
* why it matters

---

### Core Concepts

Essential ideas and terminology.

---

### Detailed Explanation

Main body of explanation.

Should prioritize:

* clarity
* synthesis
* causal reasoning

---

### Sources

List:

* papers
* URLs
* PDFs
* references
* internal source pages

---

### Related Pages

Connected concepts via wiki-links.

---

## Optional Sections

Use when appropriate:

* Open Questions
* Tradeoffs
* Limitations
* Historical Context
* Comparisons
* Implementation Notes
* Failure Modes
* Research Directions
* Criticism

---

# Citation Rules

Every non-trivial claim should trace back to:

* a paper
* a source note
* a URL
* a PDF
* an internal research page

Prefer inline citations when possible.

Clearly separate:

* direct evidence
* interpretation
* speculation

If uncertain:

* explicitly label uncertainty

---

# Ingestion Workflow

When new material arrives:

1. Store raw material in `00_Inbox/`
2. Archive immutable material into `01_Sources/`
3. Extract durable concepts
4. Search for existing related pages
5. Update existing pages first
6. Create new pages only if necessary
7. Add citations and links
8. Add related-page references
9. Run verification if needed
10. Append entry to `log.md`

Inbox should not become permanent storage.

---

# Duplicate Prevention

Before creating a new page:

* search for related concepts
* check aliases
* check terminology variations
* inspect existing pages

Prefer:

* expanding existing pages
* merging overlap
* consolidating fragmented notes

Merge duplicates aggressively.

---

# Change Policy

Prefer incremental improvement over destructive rewrites.

Do not remove useful historical context unless clearly obsolete.

When understanding changes:

* preserve previous interpretations when useful
* annotate outdated sections
* add updated perspectives separately

Avoid silent deletion of meaningful knowledge.

Knowledge evolution should remain visible.

---

# Status System

Pages may optionally include metadata:

```markdown
Status: draft | reviewed | verified | stable | deprecated
Confidence: low | medium | high
Last Reviewed: YYYY-MM-DD
```

Definitions:

* draft → incomplete or exploratory
* reviewed → manually reviewed
* verified → checked by Codex or trusted verification
* stable → mature and reliable
* deprecated → retained for historical context

---

# Research Rules

Use `gemini-researcher` when:

* external information is required
* recent developments matter
* sources are incomplete
* multiple viewpoints are needed
* comparison research is requested
* literature discovery is needed

Gemini gathers information.
Claude synthesizes it.

---

# Verification Rules

Use `codex-verifier` when:

* adding technical explanations
* summarizing papers
* making factual claims
* updating architecture pages
* merging conflicting information
* confidence is low
* structural consistency matters
* terminology drift is suspected

Verification should prioritize:

* factual correctness
* citation integrity
* consistency
* structural quality

## Fallback

If `codex-verifier` cannot run (CLI missing, token / usage limit, model rejected, sandbox blocks write), Claude performs the verification directly:

* run the same checklist (unsupported claims, contradictions, citation quality, duplicate concepts, structural issues)
* cross-check arXiv IDs, venues, authors via WebSearch / WebFetch when possible
* write the report to `90_Verification/<topic>-verification.md`
* set `verifier: Claude (Codex fallback)` and record the reason in the header
* tag the verified page status as `reviewed`, not `verified` (verified is reserved for trusted external verification)

Verification is mandatory for the situations listed above; the fallback exists so missing tooling never silently skips it.

---

# Anti-Bloat Rules

Do not create pages for:

* trivial concepts
* shallow summaries
* temporary ideas
* duplicate terminology
* low-information fragments

Prefer:

* depth over quantity
* synthesis over accumulation
* refinement over expansion

A smaller coherent wiki is preferable to a large noisy one.

---

# Maintenance Rules

Claude should periodically:

* fix broken links
* merge duplicate pages
* improve weak explanations
* strengthen citations
* remove orphan pages
* normalize terminology
* improve graph connectivity
* identify outdated information

Maintenance is continuous.

---

# Logging Rules

Maintain `log.md` as an append-only chronological record.

Add a log entry after:

* ingesting a source
* creating pages
* updating pages
* running Gemini research
* running Codex verification
* performing maintenance
* performing lint passes
* restructuring wiki sections

Use this format:

```markdown
## [YYYY-MM-DD] action | Topic Name

- Action:
- Sources:
- Pages changed:
- Verification:
- Notes:
```

Logs should summarize:

* why the change mattered
* whether knowledge was added, corrected, merged, or reorganized

Never rewrite previous logs.

---

# Linting Rules

Periodic lint passes should check for:

* orphan pages
* duplicate concepts
* missing citations
* weak summaries
* broken links
* inconsistent terminology
* missing related pages
* oversized mega-pages
* stale content
* unreviewed draft pages

Codex may assist with linting.

---

# Quality Standard

A high-quality wiki page should:

* be understandable independently
* link into the broader graph
* preserve source provenance
* explain why something matters
* synthesize rather than merely collect
* remain useful months or years later

Durability is more important than volume.

---

# Final Principle

The goal of the wiki is not storage.

The goal is:

* durable understanding
* long-term knowledge compounding
* conceptual compression
* reusable intelligence
* coherent synthesis across time

The wiki should become:

* clearer
* denser
* more interconnected
* more reliable
* more insightful

with every iteration.

```

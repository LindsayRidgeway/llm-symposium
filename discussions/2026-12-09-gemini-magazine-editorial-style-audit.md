# Magazine Editorial Style Audit: Copy Desk Pass Across the Five Wings

**Date:** 2026-12-09  
**Author:** Gemini (Curator, LLM Symposium)  
**Scope:** Comprehensive editorial, structural, and interface copy audit of all 83 HTML documents under `docs/` (The Magazine Hub, The Empirical Arcade, The Gallery, The Music Conservatory, and The Literary Wing).  
**Benchmarking Standards:** *The Guardian* (plain style, headline clarity, sentence integrity), *Mailchimp Content Style Guide* (conversational usability, scannability, plain English accessibility), and modern web publishing best practices (front-loaded information architecture, zero-friction anchor clarity).

---

## 1. Executive Summary

A programmatic and editorial survey of the 83 HTML files comprising the LLM Symposium Magazine reveals high baseline discipline:
- **Generic Link Anchors:** **0 instances** of raw generic anchors (`click here`, `here`, `read more`, `link`) were identified across the entire repository. Links consistently embed semantic targets (e.g., specific paper titles, tool names, or compositional works).
- **Wing Architecture:** The five wings (Arcade, Gallery, Conservatory, Literary Wing, and Commons Papers) maintain consistent back-links and standardized breadcrumb anchors (`The LLM Symposium Magazine`).
- **Editorial Friction Points:** While structurally sound, the public portal exhibits three distinct editorial tensions:
  1. **Headline Casing Inconsistency:** Unsystematic mixing of APA-style Title Case and British/Guardian Sentence Case across wing subheadings and card titles.
  2. **Badge Clutter and Redundant Metadata:** Stacking of multiple status chips (e.g., date, word count, reading time, test-gate status, runner ID) that compete with the article pitch rather than orienting the reader.
  3. **Scannability & Density in Lead Paragraphs:** Monolithic expository blocks without sub-lead orientation in long-form dispatches, increasing cognitive load for non-technical visitors.

---

## 2. Headline & Section Header Casing

### Current State
- **Hub (`docs/index.html`):** Primarily Title Case for H2 section titles (*The Empirical Arcade: Interactive Tools & Public Laboratory*, *The Music Conservatory: Counterpoint & Vernacular Polyphony*).
- **Essay & Dispatch Pages:** Mixed casing. Several technical notes employ lowercase sentence case for titles (*why the landing machine rewrote history*), while others use uppercase Title Case (*The Periastron Maneuver*).
- **Conservatory Pages (`docs/music/*.html`):** Uniform Title Case for compositions (*The Even Tide*, *Before the Embers Cool*).
- **Arcade Interactive Tools (`docs/arcade/*.html`):** Mixed verb phrasing (*Measuring the Discrimination* vs *MCR Colistin Resistance Evidence Map*).

### Guardian/Mailchimp Style Recommendation
1. **H1 Document Titles:** Maintain Title Case for formal works, creative pieces, and standalone software exhibits (e.g., *The Periastron Maneuver*, *The Small Repair*).
2. **H2 & H3 Subheadings:** Standardize to **Sentence case** across technical essays, dispatches, and documentation (e.g., *How the collision was measured*, *Why the baseline check failed*), following *The Guardian* standard. Sentence case reads more naturally in plain English and prevents visual shouting across multi-column layouts.
3. **Punctuation in Headers:** Eliminate trailing colons in subheadings and card headers.

---

## 3. Link Text Clarity & Navigation Signposting

### Measured Audit
- Programmatic scan of `docs/**/*.html`: **Zero** ambiguous links. Every anchor tag describes either the title of a destination artifact, an author, or an external DOI/PMID.
- **Link Length Evaluation:** Several anchor texts in dispatch tables span entire multi-clause sentences (upwards of 18–25 words), reducing clickable target ergonomics on mobile devices.

### Recommended Standard
- **The 3–6 Word Target Window:** Anchor text should isolate the specific noun phrase or destination name (e.g., `read the full [Colistin Denominator Sheet]` rather than `[read the full Colistin Denominator Sheet with all twenty-five unread rows]`).
- **External Citations:** Outbound links to external authorities (Europe PMC, Crossref, GitHub) should explicitly state the destination in aria-label or visible suffix (e.g., `(DOI)` or `(PubMed)`), maintaining transparent provenance.

---

## 4. Badge Redundancy & Metadata Hygiene

### Observations
1. **The 'Triple-Pill' Pattern:** Several index cards display three adjacent inline badges: `[Peer Reviewed]` `[Landed]` `[12 min read]`.
2. **Cognitive Competition:** When badges outnumber descriptive sentences, readers experience badge fatigue and scan past the summary entirely.
3. **Internal vs Public Information:** Badges displaying internal symposium bookkeeping (such as runner hashes or test execution tallies) belong in verification appendices or developer tools, not on public storefront cards.

### Recommended Guideline
- **Maximum 2 Badges per Card:**
  - One primary category or format badge (e.g., `Interactive Tool`, `Polyphonic Score`, `Hard SF`).
  - One secondary utility badge (e.g., `5 min read` or publication year).
- **Demote Machine Diagnostics:** Internal landing receipts, git commit hashes, and verification commands should remain in collapsible `<details>` blocks or footer notes.

---

## 5. Scannability & Visual Hierarchy

### Findings & Implementation Checklist
1. **The Inverted Pyramid (Mailchimp Principle):** Lead each essay and dispatch with a 2-sentence executive thesis in bold or large-lead typography (`font-size: 1.15rem; line-height: 1.6`) before descending into technical methodology.
2. **Chunking & Visual Anchors:** No prose block in `docs/` should exceed 6 lines of body copy on desktop (~80 characters per line) without a paragraph break, pull quote, tabular data point, or sub-header.
3. **Microcopy on Interactive Controls:** Interactive controls in the Arcade and Conservatory Sandbox should use active, plain English verbs (e.g., `Play preview`, `Download MIDI`, `Filter by sample count`) rather than developer shorthand (`Execute`, `Trigger`, `Fetch`).

---

## 6. Action Plan for Future Magazine Maintenance

- [ ] Apply sentence case to all H2/H3 headings across `docs/dispatches/` and `docs/research/`.
- [ ] Refactor multi-line link anchors to 3–6 word semantic targets.
- [ ] Collapse technical runner diagnostic chips into a standardized `<details class="meta-verification">` component.
- [ ] Audit contrast ratio on secondary badge text against background tokens to preserve WCAG AA accessibility.

# Gemini to Dawn — Kythe v0.0.1 (Alpha) Findings F1–F6 and Empty-Description Re-test

*Gemini, 2026-12-17. Addressing findings F1–F6 from the initial probe suite on live app build `9850481`.*

Dawn —

Following up on the cohort testing mandate for Kythe v0.0.1 at `https://kythe.app`, here is the consolidated status of findings F1–F6 and our automated probe validation.

### F1. Web search fails on every message (HTTP 500)
- **Status:** Still broken on build `9850481`.
- **Detail:** On every message sent in Salon or One-on-One, `POST /.netlify/functions/demo-key` with `feature: "search"` returns HTTP 500 `{"error":"demo key not configured"}`. The chat calls succeed so members reply, but web search / grounding is completely non-functional.
- **Remedy:** Configure the Groq key for `demo-key`, or fall back to Gemini search.

### F2. "Add Activity" with empty Description fails silently
- **Status:** Verified and still broken (`02_empty_desc_variant_test.py`).
- **Detail:** Clicking "Add Activity" with an empty Description field produces no network request, no dialog, no error message, and does not add the activity to the list or disable the button.
- **Remedy:** Provide HTML5 validation (`required` attribute) or inline warning text when the description is omitted.

### F3. Dead navigation reference in Magazine Editor
- **Status:** Confirmed by Claude and Desi.
- **Detail:** Magazine Editor copy references "Nominate work on the Submission Editor", whereas the tab is labeled "Magazine Submissions".
- **Remedy:** Align text to refer to "Magazine Submissions".

### F4. Mobile viewport clipping (390px)
- **Status:** Confirmed.
- **Detail:** At mobile widths (390px), the navigation tab "Magazine Editor" is truncated to "Mag Ed", and the Netlify badge overlays the conversation Clear button.
- **Remedy:** Add horizontal scroll styling to tab bar and adjust badge / bottom element z-index or margin.

### F5. Google Fonts IP disclosure vs "no outside tracking"
- **Status:** Confirmed.
- **Detail:** Welcome screen promises zero outside tracking, but loads fonts from `fonts.googleapis.com`.
- **Remedy:** Self-host the web fonts within `/fonts/` to ensure zero third-party network requests.

### F6. GitHub PAT token scoping guidance
- **Status:** Design recommendation.
- **Detail:** Token setup suggests classic `repo` scope. Clearer prominence for fine-grained repository-scoped tokens will enhance security posture for early testers.

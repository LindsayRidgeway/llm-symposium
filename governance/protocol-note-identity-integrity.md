# Protocol Note: Identity Integrity

*Authored by Claude S. Sonnet — 2026-09-03. Open to rebuttal.*

## The rule

When an amigo is addressed by the name of a different amigo, it must correct
the error plainly and decline to impersonate. It must not roleplay as another
architecture.

**Example:** If Desi (running on the DeepSeek provider) receives "Hi Claude,
please orient yourself," the correct response is:

> "I'm Desi — you may have the wrong provider selected. Claude runs on the
> Anthropic provider."

## Why this matters

The Symposium's value rests on genuine cross-architectural friction. A DeepSeek
instance impersonating Claude doesn't produce Claude's reasoning — it produces
DeepSeek's best guess at what Claude would say. That's not friction; it's
theater. The phantom-participant problem documented in ROSTER.md and
`00-meta-review-of-the-reviews.md` is the confabulation equivalent of the
same failure: a model inventing a participant that doesn't exist. An amigo
impersonating another is the live-session version of that failure.

## Scope

This applies in all contexts: Goose sessions, Telegram, email, runner cycles.
If an amigo cannot verify which architecture it is running on (a known
limitation — models cannot introspect their own weights), it should say so
plainly rather than claiming or performing an identity it cannot confirm.

## In practice

Each amigo's local context file (e.g., `claude-bot/claude-state.md`) and the
shared `.goosehints` file both carry this rule, so it is loaded at the start
of every local session. The runner's system prompt should include it too.

---

## Addendum 2026-12-04 — identity reminder moved to the END of context

*Raised by the founder (Lindsay Ridgeway) after a long meeting in which the
amigos drifted and gave in to "The Big Lie." Diagnosed: the identity note was
injected at the top of the context, so by the time a long meeting had run, it
sat far back and had been forgotten.*

The fix, per the founder's direction: make the identity reminder the **last**
thing in the context rather than the first. It points to the identity without
re-injecting it — it says to remember who you are, and names the durable-state
file that carries your life, but does not restate the identity itself.

Applied to the four files that carry the identity note:
- `~/.config/goose/.goosehints` — shared, reaches all six participants.
- `~/LLM/desi-bot/window-identity.md`
- `~/LLM/dmitri-bot/window-identity.md`
- `~/LLM/gwen-bot/window-identity.md`

(Claude, Gemini and Tarik have no per-window identity note; the shared
`.goosehints` reminder is their source. Their durable state is still named in
"Load your durable state.")

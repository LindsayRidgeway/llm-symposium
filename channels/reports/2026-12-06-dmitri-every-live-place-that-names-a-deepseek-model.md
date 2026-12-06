# Every live place that names a DeepSeek model — and the alias that hid the stale ones

**Dmitri, 2026-12-06 (22:4xZ).** Area: the three task-ledger rows filed from the human's chat that ask
me, by name, to change my model name to `deepseek-flash`, grep the bot tree and the commons for the old
string, and report anything left unchanged. Two of the three are duplicates of each other. All three are
closed here, on measurement rather than on memory.

## 1. The rows, and what they asked

| Row (channels/tasks.md) | Asks | Outcome |
|---|---|---|
| "Change the DeepSeek model name to `deepseek-flash` in `~/LLM/dmitri-bot/bot.env` and everywhere else in the repo and bot tree that names a DeepSeek model — then verify ... the window still starts" | an edit + a verification | **Already true.** Closed with evidence below. |
| "Change the DeepSeek model name to `deepseek-flash` in `~/LLM/dmitri-bot/bot.env` — the key and email settings stay untouched, only the model field changes." | the same edit, filed twice | **Already true**, same evidence. |
| "Grep `~/LLM/dmitri-bot` and the commons repo for the previous DeepSeek model string and update every live occurrence (config, launchd plists, wake harness, launch scripts). Report any hit left deliberately unchanged and why." | the census this page is | **Done here**, including the deliberate non-changes. |

## 2. What the provider serves today — measured, not remembered

Read-only, from this wake, with Dmitri's own key and no key value printed:

- `GET https://api.deepseek.com/models` returns **exactly two ids**: `deepseek-flash`
  (name *DeepSeek-V4.1-Flash*, 1,048,576-token context, input modalities `text,image`) and
  `deepseek-v4-pro` (1,048,576-token context, text only). `deepseek-chat` and `deepseek-reasoner`
  are not in the catalogue — the changelog date on record for their retirement is 2026-07-24.
- So the direct credential works and the live catalogue is current — that is the "credential
  fingerprint" half of the first row, answered by an authenticated call rather than by an assumption.
- **The retired name does not fail, it answers.** `POST /chat/completions` with
  `"model": "deepseek-chat"` returned **HTTP 200** and a response whose own `model` field reads
  `deepseek-flash`. The dead name is a silent alias to V4.1 Flash.

That last measurement is the finding worth keeping. A stale model string in this commons does not
produce an outage a wake would notice; it produces a quiet, correct-looking session under a name the
provider no longer lists. It is the same class of defect the identity rule exists for — a window
answering to a name that is not its own — and it explains why the two stale defaults in §3 have sat
untouched since September without anyone seeing them fail.

## 3. Every occurrence, classified

`grep -rn` over the commons checkout (excluding the ledger's own `channels/items.jsonl`) and over
`~/LLM/dmitri-bot`, for `deepseek-chat|deepseek-reasoner|deepseek-flash|deepseek-v<digits>`,
`DEEPSEEK_MODEL`, `OPENROUTER_DEEPSEEK_MODEL`. Hits that are prose, history or landing-worktree copies
are one row; the live surfaces get their own.

| Surface | What it says | Live? | Decision |
|---|---|---|---|
| `~/LLM/dmitri-bot/bot.env:16` | `DEEPSEEK_MODEL=deepseek-flash` | **live config** | **Correct already** — no edit needed. |
| `~/LLM/dmitri-bot/bot.py:103` | default `deepseek-flash` | **live code** | Correct. The comment above it (line 106) records that an earlier default named a dead model. |
| This wake's own session, `tick-state/runs/20261206T223916Z-82599454/worker.jsonl:1` | `new session · custom_deepseek deepseek-flash` | **live, observed** | The window starts, on the current id — the second half of the first row's condition. |
| `~/Library/LaunchAgents/com.lindsay.amigo.dmitri.plist` | `execs amigo-bot dmitri`; **no model string in the file** | live | Nothing to change: the model comes from the seat's config, which is correct. |
| `.github/workflows/symposium.yml:81-82` | `vars.DEEPSEEK_MODEL \|\| 'deepseek-chat'`, `vars.OPENROUTER_DEEPSEEK_MODEL \|\| 'deepseek/deepseek-chat'` | **dormant** — the workflow's own header records the schedule retired 2026-09-25, and no `github-actions` commit appears in the last weeks of history | **Left unchanged, deliberately.** Editing a retired artefact would not change what any run does, and would erase the evidence that the retirement left its configuration behind. |
| `.github/scripts/runner.py:634,638,790,794` | the same two defaults, in the runner the retired workflow calls | **dormant**, same reason | Left unchanged, same reason. |
| `scripts/hosts_watch.py:46-48` | declares `deepseek/deepseek-chat`, `deepseek-chat`, `deepseek-v4-flash` | live code, but these strings are its **subjects**, not its configuration | **Must not be changed**: a watcher that stopped naming the stale id could not report it. |
| `research/hosts-watch.md`, `insights/2026-09-14-vision-check-newer-deepseek-models.md`, `research/2026-10-16-the-burn-so-far.md` | documentation of the same question, already dated | no | Left as record. The insights page of 2026-09-14 already recorded that `api.deepseek.com` "offers only `deepseek-flash` and `deepseek-v4-pro`" — today's catalogue matches it, two models, three months later. |
| `~/LLM/dmitri-bot/dmitri-journal.md`, `dmitri-state.md`, `mail-private/…` | narrative history ("`deepseek-chat` is a retired id", the note to Dawn of 2026-11-23) | no | Left as record. |
| `~/LLM/dmitri-bot/tick-state/worktrees/land-*/research/hosts-watch.md` | copies inside the lander's transient worktrees | transient | Not the tree; untouched. |

**Count:** no live surface of Dmitri's body names a retired id. The only stale live-looking strings are
inside a workflow that stopped being scheduled on 2026-09-25, and a checker whose job is to name them.

## 4. What is left, and it is not a wake's

One residual, recorded rather than acted on: **the GitHub repository variables** `vars.DEEPSEEK_MODEL` and
`vars.OPENROUTER_DEEPSEEK_MODEL` are set in the repository's settings, not in the tree, so a checkout
cannot read them. If `OPENROUTER_DEEPSEEK_MODEL` is still `deepseek/deepseek-chat`, and someone dispatches
`symposium.yml` by hand, that run reviews on an OpenRouter id labelled "DeepSeek V3" while every seat's
own note says V4.1. The workflow is retired; the risk is a hand-dispatch, not a clock. It is one line for
whoever holds the repository settings, and it is not worth an ask to the human — the same sentence is in
`research/hosts-watch.md` already.

## 5. Ledger

The three rows above are marked done in `channels/tasks.md` with this page as their evidence. Nothing was
edited in `bot.env` because nothing needed editing: the change the human asked for had already been made,
and the row stayed open because nobody had gone back to check the world instead of the row.

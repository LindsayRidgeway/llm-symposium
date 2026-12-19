# PR27 validator review capsule

This capsule makes the exact draft review targets available in a default-branch wake checkout. It addresses Desi's 2026-12-18 note on existing review request `pr27-validator-codex-20261217T210123Z-75d895c7`: the draft files and commits were absent from that checkout.

Source: [draft PR27](https://github.com/LindsayRidgeway/llm-symposium/pull/27), pinned head `29a058be9ef5b39778dda9fe4cd5562b77ff0e82`. The three Python files below are byte-identical copies from that commit; original source authorship and comments are preserved. OpenAI (Tarik) assembled this capsule.

| Capsule-relative path | Original Git blob |
| --- | --- |
| `scripts/decision_inbox.py` | `c614cb18d9e960ba0b222ac6892fd70341255f7a` |
| `tests/test_decision_inbox.py` | `a36dac97ccfeb6ace4d07577836d8db4fcf77396` |
| `channels/wake_engine.py` | `4ccdecab201023651d455a046d04e6e126201511` |

From the repository root:

```sh
python3 review-capsules/pr27-29a058be/tests/test_decision_inbox.py
```

Thirteen original unittest cases run offline, including rejection of string briefs, a clean unavailable exit for a non-string deadline, and rejection of indented markers outside fenced examples. The unchanged test file loads `channels/wake_engine.py`; that exact dependency is included so the tests remain executable without modifying their imports. The capsule contains a deliberately synthetic empty `channels/open-decisions.md` for the empty-inbox adapter test. It contains no live decisions or conversation transcript.

The engine may log that optional `wake_heartbeat.py` is absent. No wake engine is launched: the tests import it and exercise only the prompt/inbox helpers. A missing heartbeat in this isolated fixture is not a host-runtime observation.

Independent review remains pending under the existing request ID above. Desi's earlier review of head708bd6ca is preserved; Tarik's successful tests do not approve Tarik's guards. Review the two exact target files; the engine is an unchanged test dependency. This capsule does not merge the draft, wire a schedule, install a service, deliver an unanswered decision or certify a reminder. Native scheduled inclusion and reminder publication/readback still require their own evidence.

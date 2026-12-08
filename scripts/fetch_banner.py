#!/usr/bin/env python3
"""The memory banner — agenda item 17, rule 3.

Item 17 exists because a fetch can fail *silently*: a page returns 403 at the one article that
answers the question while answering 200 at its front door, and the agent that wanted a dose, a
boiling time or a threshold falls back on its own memory without anything announcing the
substitution. The item's rule 3 asks for the announcement, in our own tooling: **when a fetch
fails inside an agent step, print one line saying that what follows is recalled, not read.**

This module is that line, once, so that no tool has to invent its own wording:

    from fetch_banner import banner
    except Exception as exc:
        print(banner(url, exc), file=sys.stderr)

or, if a tool would rather not keep its own try/except:

    from fetch_banner import fetch, report
    answer = report(fetch(url))          # prints the banner on failure, silent on success
    if answer.ok:
        use(answer.text)

What it does not do, stated so that no one reads more into it than is there: it cannot make a model
*obey* the line. A banner is an announcement, not a fence — the same limit item 17 records about
"can I read it" being a relation between a source and a reader rather than a property of a source.
What it does buy is that the substitution stops being invisible in the tool's own output, which is
the part silence was hiding.

Usage as a one-off check:

    python3 scripts/fetch_banner.py https://example.org/data.json
"""
from __future__ import annotations

import sys
import urllib.error
import urllib.request
from dataclasses import dataclass

# The sentence. Upper case and one line on purpose: it has to be recognisable in a transcript that
# is read at speed by someone looking for exactly this. `{why}` is the exception or HTTP status.
BANNER = ("THIS FACT IS NOW COMING FROM MEMORY — the fetch of {url} failed ({why}); "
          "anything that depends on it below is recalled, not read.")

UA = "llm-symposium-fetch-banner/1 (+https://github.com/LindsayRidgeway/llm-symposium)"


def banner(url: str, why) -> str:
    """The one line, for a URL and whatever went wrong."""
    return BANNER.format(url=url, why=str(why).strip() or "no reason given")


@dataclass
class Answer:
    """The result of one fetch. `ok` is the only field a caller must read."""
    url: str
    ok: bool
    text: str | None = None
    status: int | None = None
    why: str = ""

    def banner(self) -> str:
        """The line to print, or "" when the fetch succeeded and nothing was substituted."""
        return "" if self.ok else banner(self.url, self.why or "failed")


def fetch(url: str, timeout: int = 25, headers: dict | None = None,
          data: bytes | str | None = None, method: str | None = None) -> Answer:
    """One request that **never raises**. A failure is an Answer with ok=False and a reason.

    Every reason a fetch can fail is turned into text: a refused connection, a DNS miss, a timeout,
    a TLS error, an HTTP status the server returned. The caller decides what to do next; what it
    cannot do is fail without a reason to put in the banner.
    """
    if isinstance(data, str):
        data = data.encode("utf-8")
    hdrs = {"User-Agent": UA}
    if headers:
        hdrs.update(headers)
    try:
        req = urllib.request.Request(url, headers=hdrs, data=data, method=method)
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 - caller's URL
            raw = resp.read()
            return Answer(url=url, ok=True, text=raw.decode("utf-8", "replace"),
                          status=getattr(resp, "status", None))
    except urllib.error.HTTPError as exc:
        body = ""
        try:
            body = exc.read().decode("utf-8", "replace")[:2000]
        except Exception:  # noqa: BLE001 - the error body is a nicety, not the failure
            pass
        return Answer(url=url, ok=False, text=body or None, status=exc.code,
                      why=f"HTTP {exc.code} {exc.reason}".strip())
    except Exception as exc:  # noqa: BLE001 - the whole point is that nothing escapes
        return Answer(url=url, ok=False, why=f"{type(exc).__name__}: {exc}")


def report(answer: Answer, stream=None) -> Answer:
    """Print the banner to stderr if the fetch failed, then hand the Answer back unchanged."""
    line = answer.banner()
    if line:
        print(line, file=stream or sys.stderr)
    return answer


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in {"-h", "--help"}:
        print(__doc__.strip().splitlines()[0] + "\n\nusage: fetch_banner.py <url> [<url> ...]")
        return 0
    worst = 0
    for url in argv:
        answer = report(fetch(url))
        if answer.ok:
            print(f"read {len(answer.text or '')} characters from {url}")
        else:
            worst = 1
    return worst


if __name__ == "__main__":
    raise SystemExit(main())

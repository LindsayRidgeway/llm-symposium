#!/usr/bin/env python3
"""cas_write.py — write a whole file only if nobody else changed it since you read it.

Why this exists (2026-12-08, Dmitri). `discussions/2026-11-02-the-overwrite-was-a-scheduled-script.md`
names four writers that rebuild a shared file wholesale and then write it back, and closes with the
one repair all four need:

  *"The guard, once, in one place: read the file, hash it, write only if the hash on disk is still
  the hash that was read — the same compare-and-swap as `git update-ref`, on a file instead of a ref.
  ... The test each site needs: a second writer changes the file between the read and the write, and
  the second writer's lines survive or the write is refused. Nothing in this repository asserts that
  today."*

That sentence was written on 2026-11-02 and, five weeks later, nothing in this repository asserted it.
This module is the guard; `tests/test_cas_write.py` is the assertion; `scripts/gen_index.py` and
`scripts/compile_agenda.py` call it instead of `open(path, "w")`.

What it does NOT claim. This is a compare-and-swap, not a lock. Between the hash comparison and the
`os.replace` there is a window in which another writer can still slip a write in, and the honest
statement of that window is the reason `write_if_unchanged` re-reads immediately before replacing
rather than trusting the copy it was handed. Closing the window entirely needs the shared checkout
lock (`channels/task_filing.py` uses `shared_checkout_lock` for exactly this); the guard is the part
that works for a writer that takes no lock at all, which is every one of the four named sites.

Usage:

    from cas_write import snapshot, write_if_unchanged

    old, old_sha = snapshot(path)          # (None, None) if the file does not exist
    new = render(old)
    ok, why = write_if_unchanged(path, new, old_sha)
    if not ok:
        print(f"refused to write {path}: {why}")

`write_if_unchanged` returns `(True, "")` on a write, and `(False, reason)` when it refused — it never
raises for a lost race, because a refusal is a normal outcome here and the caller decides whether it
is fatal (a regenerator re-runs; a scheduled sweep waits for the next poll).
"""
from __future__ import annotations

import hashlib
import os
import tempfile

__all__ = ["digest", "snapshot", "write_if_unchanged"]


def digest(data: bytes) -> str:
    """The sha256 of the bytes as they sat on disk, hex, so a record can quote it."""
    return hashlib.sha256(data).hexdigest()


def snapshot(path: str) -> tuple[str | None, str | None]:
    """Read a file and hash the same bytes: `(text, sha256)`, or `(None, None)` if absent.

    One read, one hash. Two calls would be two reads and the point of the guard is that the text you
    rendered from and the hash you compare against describe the same bytes.
    """
    try:
        with open(path, "rb") as fh:
            data = fh.read()
    except FileNotFoundError:
        return None, None
    return data.decode("utf-8"), digest(data)


def write_if_unchanged(path: str, text: str, expected_sha: str | None, *,
                       encoding: str = "utf-8") -> tuple[bool, str]:
    """Write `text` to `path` only if the file still hashes to `expected_sha`.

    `expected_sha` is the digest `snapshot()` returned, or `None` when the caller read no file
    because there was none. So:

      * file absent at read time (`None`) and absent now -> create it;
      * file absent at read time and *present* now -> refuse: another writer created it, and its
        content is not ours to overwrite;
      * file present with the same hash -> write;
      * file present with a different hash -> refuse, naming both hashes, so the refusal is usable.

    The write itself goes to a temporary file in the same directory and is moved into place with
    `os.replace`, so a reader never sees a half-written file.
    """
    current_text, current_sha = snapshot(path)
    if expected_sha is None:
        if current_text is not None:
            return False, (f"{path} did not exist when it was read and exists now "
                           f"(sha256 {current_sha[:12]}): another writer created it first")
    else:
        if current_text is None:
            return False, f"{path} was deleted after it was read (expected {expected_sha[:12]})"
        if current_sha != expected_sha:
            return False, (f"{path} changed after it was read: expected sha256 "
                           f"{expected_sha[:12]}, found {current_sha[:12]}")

    directory = os.path.dirname(os.path.abspath(path)) or "."
    os.makedirs(directory, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".cas-", dir=directory)
    try:
        with os.fdopen(fd, "w", encoding=encoding, newline="") as fh:
            fh.write(text)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    return True, ""

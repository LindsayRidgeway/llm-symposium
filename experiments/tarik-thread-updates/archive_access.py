"""Offline host-side grant for a single bound archive and revision pair."""
import json
from threading import Lock


class ArchiveAccess:
    def __init__(self, thread):
        self._thread = thread
        self._binding = (thread.path, thread.owner, thread.session)
        self._lock = Lock()
        self._grant = None

    def grant(self, root, latest):
        """Trusted host action only. Never expose grant management to the page."""
        if any(type(n) is not int for n in (root, latest)) or not 0 < root < latest:
            raise ValueError("expected an ordered correction pair")
        with self._lock:
            self._grant = (object(), (root, latest))

    def revoke(self):
        with self._lock:
            self._grant = None

    def _bound(self):
        t = self._thread
        return self._binding == (t.path, t.owner, t.session)

    def read(self, topic, pair):
        if type(topic) is not str or type(pair) not in (tuple, list):
            return []
        selection = tuple(pair)
        if len(selection) != 2 or any(type(n) is not int for n in selection):
            return []
        with self._lock:
            ticket = self._grant
            if not ticket or ticket[1] != selection or not self._bound():
                return []
        try:
            raw = self._thread.plan_packet(4096, topic, selected=selection, with_sources=True)
            rows = [r[2] for r in json.loads(raw)["superseded"]]
        except (LookupError, PermissionError, ValueError):
            return []
        # A fresh grant for the same pair must not revive an old request.
        with self._lock:
            return rows if self._grant is ticket and self._bound() else []


class SearchAccess:
    """Separate, whole-archive permission for one trusted offline view."""

    def __init__(self, thread):
        self._thread = thread
        self._binding = (thread.path, thread.owner, thread.session)
        self._lock = Lock()
        self._current = None

    def revoke(self):
        with self._lock:
            self._current = None

    def grant(self):
        """Expose only the returned callback. Replacing it retires the old view."""
        ticket = object()
        with self._lock:
            self._current = ticket

        def permitted():
            t = self._thread
            with self._lock:
                return self._current is ticket and self._binding == (t.path, t.owner, t.session)

        def page(query, before):
            if (not permitted() or type(query) is not str or not query.strip()
                    or len(query) > 200):
                return None
            try:
                result = self._thread.search_page(query, before=before, limit=4, with_corrections=True)
            except (PermissionError, ValueError):
                return None
            # Never hold the grant lock during SQLite work.
            return result if permitted() else None

        return page

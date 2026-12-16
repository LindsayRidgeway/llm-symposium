#!/usr/bin/env python3
"""Offline tests for the direct mail channel (channels/mail.py).

No network: exercises credential resolution, draft parsing, no-op behavior
without credentials, and outbound file handling with a stubbed SMTP. The
actual SMTP/IMAP connect is never attempted here.
"""
import os
import re
import sys
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

import channels.mail as mail  # noqa: E402


def _clear():
    return mock.patch.dict(os.environ, {}, clear=True)


def test_configured_false_without_creds():
    with _clear():
        assert mail.configured() is False


def test_configured_true_with_generic_creds():
    with _clear():
        os.environ["SYMPOSIUM_MAIL_USER"] = "symposium@example.com"
        os.environ["SYMPOSIUM_MAIL_APP_PASSWORD"] = "app-password"
        assert mail.configured() is True


def test_configured_true_with_per_amigo_creds():
    with _clear():
        os.environ["SYMPOSIUM_MAIL_USER_DESI"] = "desi.s.amigo@gmail.com"
        os.environ["SYMPOSIUM_MAIL_APP_PASSWORD_DESI"] = "pw"
        assert mail.configured() is True


def test_credentials_for_explicit_identity():
    with _clear():
        os.environ["SYMPOSIUM_MAIL_USER_DESI"] = "desi.s.amigo@gmail.com"
        os.environ["SYMPOSIUM_MAIL_APP_PASSWORD_DESI"] = "pw-desi"
        os.environ["SYMPOSIUM_MAIL_USER_CLAUDE"] = "claude.symposium@gmail.com"
        os.environ["SYMPOSIUM_MAIL_APP_PASSWORD_CLAUDE"] = "pw-claude"
        assert mail.credentials_for("desi") == ("desi.s.amigo@gmail.com", "pw-desi")
        assert mail.credentials_for("claude") == ("claude.symposium@gmail.com", "pw-claude")
        assert mail.credentials_for("gemini") is None  # not configured


def test_credentials_for_falls_back_to_generic():
    with _clear():
        os.environ["SYMPOSIUM_MAIL_USER"] = "generic@example.com"
        os.environ["SYMPOSIUM_MAIL_APP_PASSWORD"] = "pw"
        assert mail.credentials_for("desi") == ("generic@example.com", "pw")


def test_credentials_for_partial_is_unconfigured():
    with _clear():
        os.environ["SYMPOSIUM_MAIL_USER_DESI"] = "desi.s.amigo@gmail.com"
        assert mail.credentials_for("desi") is None  # password missing


def test_credentials_do_not_leak_across_identities():
    """Finding RT-7: the generic pair belongs to Desi; it must never be used to
    transmit a letter that claims another amigo's identity."""
    with _clear():
        os.environ["SYMPOSIUM_MAIL_USER"] = "desi.s.amigo@gmail.com"
        os.environ["SYMPOSIUM_MAIL_APP_PASSWORD"] = "pw-desi"
        assert mail.credentials_for("claude") is None
        assert mail.credentials_for("gemini") is None
        assert mail.credentials_for("tarik") is None
        # ... while Desi, the pair's owner, still falls back to it.
        assert mail.credentials_for("desi") == ("desi.s.amigo@gmail.com", "pw-desi")


def test_credentials_for_unknown_identity_is_none():
    """An unrecognised identity must fail closed, not borrow the generic pair."""
    with _clear():
        os.environ["SYMPOSIUM_MAIL_USER"] = "desi.s.amigo@gmail.com"
        os.environ["SYMPOSIUM_MAIL_APP_PASSWORD"] = "pw-desi"
        assert mail.credentials_for("mallory") is None


def test_drain_outbox_refuses_identity_without_its_own_creds():
    """Finding RT-7 regression: a draft claiming `Identity: claude` while only
    the generic (Desi) pair is configured must stay in the outbox, and SMTP
    must never be touched — no silent send under the wrong From:."""
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        with _clear():
            os.environ["SYMPOSIUM_MAIL_USER"] = "desi.s.amigo@gmail.com"
            os.environ["SYMPOSIUM_MAIL_APP_PASSWORD"] = "pw-desi"
            mail.REPO_ROOT = Path(td)
            outbox = Path(td) / "channels" / "outbound"
            sent = Path(td) / "channels" / "sent"
            outbox.mkdir(parents=True)
            draft = outbox / "draft.md"
            draft.write_text(
                "Identity: claude\nTo: someone@example.com\nSubject: Hi\n\nHello\n",
                encoding="utf-8",
            )
            mail.OUTBOUND_DIR = outbox
            mail.SENT_DIR = sent
            mail.INBOUND_DIR = Path(td) / "channels" / "inbound"

            with mock.patch.object(mail.smtplib, "SMTP") as smtp:
                n = mail.drain_outbox()  # must not raise; logs a refusal
            assert n == 0
            assert draft.exists()          # refused, still in outbox
            assert not sent.exists() or not list(sent.glob("*.md"))
            smtp.assert_not_called()


def test_sent_letters_are_partitioned_by_mailbox():
    """Gemini's telemetry finding (2026-09-18): each mailbox is checked against
    its own letters, so Desi's record cannot raise a false loss warning on
    Claude's mailbox."""
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        with _clear():
            os.environ["SYMPOSIUM_MAIL_USER"] = "desi.s.amigo@gmail.com"
            os.environ["SYMPOSIUM_MAIL_APP_PASSWORD"] = "pw-desi"
            os.environ["SYMPOSIUM_MAIL_USER_CLAUDE"] = "claude.symposium@gmail.com"
            os.environ["SYMPOSIUM_MAIL_APP_PASSWORD_CLAUDE"] = "pw-claude"
            sent = Path(td) / "channels" / "sent"
            sent.mkdir(parents=True)
            (sent / "a.md").write_text(
                "Identity: desi\nTo: someone@example.com\nSubject: From Desi\n\nhi\n",
                encoding="utf-8",
            )
            (sent / "b.md").write_text(
                "Identity: claude\nTo: someone@example.com\nSubject: From Claude\n\nhi\n",
                encoding="utf-8",
            )
            mail.SENT_DIR = sent

            desi_letters = mail._sent_letters_for(mail.credentials_for("desi"))
            claude_letters = mail._sent_letters_for(mail.credentials_for("claude"))
            assert [p.name for p, _ in desi_letters] == ["a.md"]
            assert [s for _, s in desi_letters] == ["From Desi"]
            assert [p.name for p, _ in claude_letters] == ["b.md"]
            assert [s for _, s in claude_letters] == ["From Claude"]


def test_parse_draft_basic():
    headers, body = mail.parse_draft(
        "Identity: desi\n"
        "To: someone@example.com\n"
        "Subject: A message from the commons\n"
        "Reply-To: reply@example.com\n"
        "\n"
        "Hello there.\n\nSecond paragraph."
    )
    assert headers["identity"] == "desi"
    assert headers["to"] == "someone@example.com"
    assert headers["subject"] == "A message from the commons"
    assert headers["reply-to"] == "reply@example.com"
    assert body == "Hello there.\n\nSecond paragraph."


def test_parse_draft_extended_headers():
    headers, body = mail.parse_draft(
        "Identity: tarik\n"
        "To: someone@example.com\n"
        "Subject: Re: Test\n"
        "In-Reply-To: <abc123xyz@mail.gmail.com>\n"
        "References: <abc123xyz@mail.gmail.com>\n"
        "Inbound-File: 2026-09-02-test.md\n"
        "\n"
        "Reply body here."
    )
    assert headers["identity"] == "tarik"
    assert headers["to"] == "someone@example.com"
    assert headers["subject"] == "Re: Test"
    assert headers["in-reply-to"] == "<abc123xyz@mail.gmail.com>"
    assert headers["references"] == "<abc123xyz@mail.gmail.com>"
    assert headers["inbound-file"] == "2026-09-02-test.md"
    assert body == "Reply body here."


def test_parse_draft_missing_subject_rejected():
    try:
        mail.parse_draft("To: someone@example.com\n\nbody")
    except ValueError as e:
        assert "Subject" in str(e)
    else:
        raise AssertionError("expected ValueError")


def test_is_delivery_failure_detects_bounces():
    assert mail.is_delivery_failure("Mail Delivery Subsystem <mailer-daemon@googlemail.com>", "Delivery Status Notification (Failure)") is True
    assert mail.is_delivery_failure("postmaster@example.com", "Undeliverable: hello") is True
    assert mail.is_delivery_failure("Lindsay <ldridgeway@gmail.com>", "Lunch tomorrow?") is False


def test_is_automated_filters_google_notices():
    assert mail.is_automated("no-reply@accounts.google.com") is True
    assert mail.is_automated("Google <no-reply@google.com>") is True
    assert mail.is_automated("Mail Delivery Subsystem <mailer-daemon@googlemail.com>") is True


def test_is_automated_keeps_humans():
    assert mail.is_automated("Lindsay Ridgeway <ldridgeway@gmail.com>") is False
    assert mail.is_automated("someone@example.com") is False


def test_parse_draft_malformed_header_rejected():
    try:
        mail.parse_draft("not a header\n\nbody")
    except ValueError as e:
        assert "malformed" in str(e)
    else:
        raise AssertionError("expected ValueError")


def test_run_mail_channel_noop_without_creds():
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        with _clear():
            mail.REPO_ROOT = Path(td)
            mail.OUTBOUND_DIR = Path(td) / "channels" / "outbound"
            mail.SENT_DIR = Path(td) / "channels" / "sent"
            mail.INBOUND_DIR = Path(td) / "channels" / "inbound"
            mail.run_mail_channel()  # must not raise, must not try to connect


def test_drain_outbox_uses_identity_creds_and_moves_sent():
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        with _clear():
            os.environ["SYMPOSIUM_MAIL_USER_DESI"] = "desi.s.amigo@gmail.com"
            os.environ["SYMPOSIUM_MAIL_APP_PASSWORD_DESI"] = "pw-desi"
            mail.REPO_ROOT = Path(td)
            outbox = Path(td) / "channels" / "outbound"
            sent = Path(td) / "channels" / "sent"
            outbox.mkdir(parents=True)
            draft = outbox / "draft.md"
            draft.write_text(
                "Identity: desi\nTo: someone@example.com\nSubject: Hi\n\nHello\n",
                encoding="utf-8",
            )
            mail.OUTBOUND_DIR = outbox
            mail.SENT_DIR = sent
            mail.INBOUND_DIR = Path(td) / "channels" / "inbound"

            class _FakeSMTP:
                def __enter__(self):
                    return self

                def __exit__(self, *a):
                    return False

                def starttls(self):
                    return None

                def login(self, user, pw):
                    assert user == "desi.s.amigo@gmail.com"
                    assert pw == "pw-desi"

                def send_message(self, msg):
                    assert "someone@example.com" in msg["To"]
                    assert msg["From"] == "desi.s.amigo@gmail.com"

            with mock.patch.object(mail.smtplib, "SMTP", return_value=_FakeSMTP()):
                n = mail.drain_outbox()
            assert n == 1
            assert not draft.exists()          # moved out of outbox
            assert (sent / "draft.md").exists()  # into sent/


def test_the_outbox_readme_is_not_treated_as_a_draft():
    """2026-10-08: every run logged `FAILED README.md: malformed header line`."""
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        with _clear():
            os.environ["SYMPOSIUM_MAIL_USER_DESI"] = "desi.s.amigo@gmail.com"
            os.environ["SYMPOSIUM_MAIL_APP_PASSWORD_DESI"] = "pw-desi"
            mail.REPO_ROOT = Path(td)
            outbox = Path(td) / "channels" / "outbound"
            sent = Path(td) / "channels" / "sent"
            outbox.mkdir(parents=True)
            (outbox / "README.md").write_text(
                "# channels/outbound/ — the queue the mail channel drains\n", encoding="utf-8"
            )
            mail.OUTBOUND_DIR = outbox
            mail.SENT_DIR = sent
            mail.INBOUND_DIR = Path(td) / "channels" / "inbound"

            with mock.patch.object(mail.smtplib, "SMTP") as smtp:
                n = mail.drain_outbox()
            assert n == 0
            smtp.assert_not_called()  # nothing was even attempted
            assert (outbox / "README.md").exists()  # and it was not moved to sent/


def test_drain_outbox_fails_without_creds_for_identity():
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        with _clear():
            mail.REPO_ROOT = Path(td)
            outbox = Path(td) / "channels" / "outbound"
            sent = Path(td) / "channels" / "sent"
            outbox.mkdir(parents=True)
            draft = outbox / "draft.md"
            draft.write_text(
                "Identity: gemini\nTo: someone@example.com\nSubject: Hi\n\nHello\n",
                encoding="utf-8",
            )
            mail.OUTBOUND_DIR = outbox
            mail.SENT_DIR = sent
            mail.INBOUND_DIR = Path(td) / "channels" / "inbound"

            with mock.patch.object(mail.smtplib, "SMTP") as smtp:
                n = mail.drain_outbox()  # must not raise; logs failure
            assert n == 0
            assert draft.exists()  # not sent, stays in outbox
            smtp.assert_not_called()


def test_fetch_skips_already_filed_message():
    """Idempotent fetch: a message whose Message-ID is already in inbound/
    must be skipped even when present in the mailbox (seen or unseen)."""
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        with _clear():
            os.environ["SYMPOSIUM_MAIL_USER_DESI"] = "desi.s.amigo@gmail.com"
            os.environ["SYMPOSIUM_MAIL_APP_PASSWORD_DESI"] = "pw"
            mail.REPO_ROOT = Path(td)
            mail.INBOUND_DIR = Path(td) / "channels" / "inbound"
            mail.INBOUND_DIR.mkdir(parents=True)
            (mail.INBOUND_DIR / "old-message.md").write_text(
                "# Inbound mail — 2026-08-29 (desi)\n\n"
                "- From: someone@example.com\n"
                "- Message-ID: <abc123@example.com>\n\n---\n\nhello\n",
                encoding="utf-8",
            )
            mail.OUTBOUND_DIR = Path(td) / "channels" / "outbound"
            mail.SENT_DIR = Path(td) / "channels" / "sent"

            class _FakeIMAP:
                def __init__(self, *a, **k):
                    pass

                def __enter__(self):
                    return self

                def __exit__(self, *a):
                    return False

                def login(self, u, p):
                    return "OK", []

                def select(self, *a):
                    return "OK", []

                def search(self, *a):
                    return "OK", [b"1"]

                def fetch(self, num, *a):
                    raw = (
                        b"From: someone@example.com\r\n"
                        b"To: desi.s.amigo@gmail.com\r\n"
                        b"Subject: already filed\r\n"
                        b"Message-ID: <abc123@example.com>\r\n"
                        b"Date: Sat, 29 Aug 2026 10:00:00 -0400\r\n\r\n"
                        b"duplicate body"
                    )
                    return "OK", [(b"1", raw)]

                def store(self, *a):
                    return "OK", []

            with mock.patch.object(mail.imaplib, "IMAP4_SSL", _FakeIMAP):
                n = mail._fetch_one("desi", "u", "p")
            assert n == 0  # skipped: already filed
            assert len(list(mail.INBOUND_DIR.glob("*.md"))) == 1  # no new file


def test_report_sent_folder_scopes_since_14_days():
    """Verify _report_sent_folder searches Sent mail with SINCE 14 days ago (Item 15)."""
    import datetime
    import tempfile
    from unittest import mock

    with tempfile.TemporaryDirectory() as td:
        with _clear():
            os.environ["SYMPOSIUM_MAIL_USER_GEMINI"] = "gemini.s.lumina@gmail.com"
            os.environ["SYMPOSIUM_MAIL_APP_PASSWORD_GEMINI"] = "pw-gemini"
            sent = Path(td) / "channels" / "sent"
            sent.mkdir(parents=True)
            (sent / "letter.md").write_text(
                "Identity: gemini\nTo: dest@example.com\nSubject: Test Subject\n\nBody\n",
                encoding="utf-8",
            )
            mail.SENT_DIR = sent

            searches = []

            class _FakeIMAP:
                def __init__(self, *a, **k):
                    pass

                def __enter__(self):
                    return self

                def __exit__(self, *a):
                    pass

                def login(self, u, p):
                    return "OK", []

                def select(self, folder):
                    return "OK", []

                def search(self, charset, *criteria):
                    searches.append((charset, criteria))
                    return "OK", [b""]

            with mock.patch.object(mail.imaplib, "IMAP4_SSL", _FakeIMAP):
                mail._report_sent_folder()

            expected_since = (datetime.date.today() - datetime.timedelta(days=14)).strftime("%d-%b-%Y")
            assert len(searches) > 0, "No IMAP search was executed"
            assert searches[0] == (None, ("SINCE", expected_since)), f"Unexpected search criteria: {searches[0]}"



def test_report_sent_folder_checks_only_each_mailbox_own_letters():
    """Regression for the false warning path: a configured secondary mailbox
    must not be checked against another identity's sent records."""
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        with _clear():
            os.environ["SYMPOSIUM_MAIL_USER_DESI"] = "desi.s.amigo@gmail.com"
            os.environ["SYMPOSIUM_MAIL_APP_PASSWORD_DESI"] = "pw-desi"
            os.environ["SYMPOSIUM_MAIL_USER_CLAUDE"] = "claude.s.sonnet@gmail.com"
            os.environ["SYMPOSIUM_MAIL_APP_PASSWORD_CLAUDE"] = "pw-claude"
            sent = Path(td) / "channels" / "sent"
            sent.mkdir(parents=True)
            (sent / "desi.md").write_text(
                "Identity: desi\nTo: dest@example.com\nSubject: Desi only\n\nBody\n",
                encoding="utf-8",
            )
            (sent / "claude.md").write_text(
                "Identity: claude\nTo: dest@example.com\nSubject: Claude only\n\nBody\n",
                encoding="utf-8",
            )
            mail.SENT_DIR = sent

            logins = []
            searches = []

            class _FakeIMAP:
                current_user = None

                def __init__(self, *a, **k):
                    pass

                def __enter__(self):
                    return self

                def __exit__(self, *a):
                    return False

                def login(self, u, p):
                    self.current_user = u
                    logins.append((u, p))
                    return "OK", []

                def select(self, folder):
                    return "OK", []

                def search(self, charset, *criteria):
                    searches.append((self.current_user, criteria))
                    return "OK", [b"1"]

                def fetch(self, num, *a):
                    subject = "Desi only" if self.current_user == "desi.s.amigo@gmail.com" else "Claude only"
                    raw = f"Subject: {subject}\r\n\r\n".encode("utf-8")
                    return "OK", [(b"1", raw)]

            with mock.patch.object(mail.imaplib, "IMAP4_SSL", _FakeIMAP), \
                    mock.patch("builtins.print") as printed:
                mail._report_sent_folder()

            assert logins == [
                ("desi.s.amigo@gmail.com", "pw-desi"),
                ("claude.s.sonnet@gmail.com", "pw-claude"),
            ]
            assert searches and {user for user, _ in searches} == {
                "desi.s.amigo@gmail.com",
                "claude.s.sonnet@gmail.com",
            }
            output = "\n".join(str(call.args[0]) for call in printed.call_args_list if call.args)
            assert "record has 1 sent letter(s) for 'desi'" in output
            assert "record has 1 sent letter(s) for 'claude'" in output
            assert "WARNING" not in output


def _fake_imap(subjects, searches=None, logins=None):
    """An IMAP4_SSL stand-in that answers a Sent-folder search with `subjects`.

    The search reply is shaped like imaplib's, and that is the point: one byte string of
    space-separated message numbers, and b"" when the folder holds nothing. The first version
    answered with a *list* of numbers and with [] for an empty folder, so it crashed the reader
    on exactly the case the repair is about and the crash was swallowed as "check unavailable".
    """
    import imaplib  # noqa: F401 — keeps the shape of the real module available to the patcher

    class _Fake:
        def __init__(self, *a, **k):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def login(self, u, p):
            if logins is not None:
                logins.append((u, p))
            return "OK", []

        def select(self, folder):
            return "OK", []

        def search(self, charset, *criteria):
            if searches is not None:
                searches.append((charset, criteria))
            return "OK", [b" ".join(str(i + 1).encode() for i in range(len(subjects)))]

        def fetch(self, num, *a):
            subject = subjects[int(num) - 1]
            return "OK", [(b"1", f"Subject: {subject}\r\n\r\n".encode("utf-8"))]

    return _Fake


def _one_desi_letter(td, name, subject):
    sent = Path(td) / "channels" / "sent"
    sent.mkdir(parents=True, exist_ok=True)
    (sent / name).write_text(
        f"Identity: desi\nTo: dest@example.com\nSubject: {subject}\n\nBody\n",
        encoding="utf-8",
    )
    return sent


def test_letter_date_reads_the_filename_prefix_only():
    """The date used to scope the Sent-folder check is the one in the filename, and a name that
    carries no usable date returns None instead of a guess."""
    import datetime

    assert mail.letter_date(Path("2026-08-29-desi-to-sciaan.md")) == datetime.date(2026, 8, 29)
    assert mail.letter_date(Path("pitch-noema.md")) is None
    assert mail.letter_date(Path("2026-13-45-letter.md")) is None, "an impossible date is not a date"


def test_a_letter_older_than_the_search_window_is_not_reported_lost():
    """The measured false alarm (2026-11-11): 67 of 82 letters in the record are older than the
    14-day window the provider is searched over, so the check warned about all of them every run.
    An old letter must be counted as unchecked, never as missing."""
    import datetime
    import tempfile
    from unittest import mock

    with tempfile.TemporaryDirectory() as td:
        with _clear():
            os.environ["SYMPOSIUM_MAIL_USER_DESI"] = "desi.s.amigo@gmail.com"
            os.environ["SYMPOSIUM_MAIL_APP_PASSWORD_DESI"] = "pw-desi"
            old = (datetime.date.today() - datetime.timedelta(days=60)).isoformat()
            sent = _one_desi_letter(td, f"{old}-desi-to-someone.md", "An old pitch")

            with mock.patch.object(mail, "SENT_DIR", sent), \
                    mock.patch.object(mail.imaplib, "IMAP4_SSL", _fake_imap([])), \
                    mock.patch("builtins.print") as printed:
                mail._report_sent_folder()

            output = "\n".join(str(c.args[0]) for c in printed.call_args_list if c.args)
            assert "WARNING" not in output, output
            assert "1 older than it (not checked)" in output, output


def test_a_letter_inside_the_window_is_still_reported_lost():
    """The repair must not silence the alarm it is repairing: a recent letter that the provider's
    own Sent folder does not hold is exactly the silent drop the check exists to catch."""
    import datetime
    import tempfile
    from unittest import mock

    with tempfile.TemporaryDirectory() as td:
        with _clear():
            os.environ["SYMPOSIUM_MAIL_USER_DESI"] = "desi.s.amigo@gmail.com"
            os.environ["SYMPOSIUM_MAIL_APP_PASSWORD_DESI"] = "pw-desi"
            recent = datetime.date.today().isoformat()
            name = f"{recent}-desi-to-someone.md"
            sent = _one_desi_letter(td, name, "A recent pitch")

            with mock.patch.object(mail, "SENT_DIR", sent), \
                    mock.patch.object(mail.imaplib, "IMAP4_SSL", _fake_imap([])), \
                    mock.patch("builtins.print") as printed:
                mail._report_sent_folder()

            output = "\n".join(str(c.args[0]) for c in printed.call_args_list if c.args)
            assert "WARNING" in output, output
            assert "1 letter(s) in record NOT found" in output, output
            assert name in output, output


def test_an_undated_letter_is_noted_not_accused():
    """Two letters in the record carry no date in the filename. Their absence from a 14-day window
    proves nothing, so they are reported as unplaceable rather than as lost."""
    import tempfile
    from unittest import mock

    with tempfile.TemporaryDirectory() as td:
        with _clear():
            os.environ["SYMPOSIUM_MAIL_USER_DESI"] = "desi.s.amigo@gmail.com"
            os.environ["SYMPOSIUM_MAIL_APP_PASSWORD_DESI"] = "pw-desi"
            sent = _one_desi_letter(td, "pitch-noema.md", "An undated pitch")

            with mock.patch.object(mail, "SENT_DIR", sent), \
                    mock.patch.object(mail.imaplib, "IMAP4_SSL", _fake_imap([])), \
                    mock.patch("builtins.print") as printed:
                mail._report_sent_folder()

            output = "\n".join(str(c.args[0]) for c in printed.call_args_list if c.args)
            assert "WARNING" not in output, output
            assert "1 undated record(s) absent from the window" in output, output
            assert "not a lost-letter warning" in output, output


def test_the_check_still_runs_when_every_letter_is_in_the_window():
    """Guard against the repair becoming a no-op: a recent letter that IS in the provider's folder
    is still counted, and the run says so."""
    import datetime
    import tempfile
    from unittest import mock

    with tempfile.TemporaryDirectory() as td:
        with _clear():
            os.environ["SYMPOSIUM_MAIL_USER_DESI"] = "desi.s.amigo@gmail.com"
            os.environ["SYMPOSIUM_MAIL_APP_PASSWORD_DESI"] = "pw-desi"
            recent = datetime.date.today().isoformat()
            sent = _one_desi_letter(td, f"{recent}-desi-to-someone.md", "A recent pitch")

            with mock.patch.object(mail, "SENT_DIR", sent), \
                    mock.patch.object(mail.imaplib, "IMAP4_SSL", _fake_imap(["A recent pitch"])), \
                    mock.patch("builtins.print") as printed:
                mail._report_sent_folder()

            output = "\n".join(str(c.args[0]) for c in printed.call_args_list if c.args)
            assert "all 1 letter(s) in the window confirmed" in output, output
            assert "WARNING" not in output, output


def test_the_search_reply_is_read_in_every_shape_imaplib_sends():
    """The crash this repair is about was an index into an empty reply. All the shapes a server
    can send for "no messages" must read as no messages, because an empty Sent folder is a fact
    the check has to report, not a reason to abandon the check."""
    assert mail._search_numbers([]) == []
    assert mail._search_numbers([None]) == []
    assert mail._search_numbers([b""]) == []
    assert mail._search_numbers([b"1 2 3"]) == [b"1", b"2", b"3"]


def test_an_empty_search_reply_still_produces_the_missing_letter_warning():
    """A reply with no message numbers must leave the check running. Before this repair the reply
    raised IndexError, the whole check was abandoned as "unavailable", and a genuinely dropped
    letter would have been reported as nothing at all."""
    import datetime
    import tempfile
    from unittest import mock

    class _EmptyReply(_fake_imap([])):
        def search(self, charset, *criteria):
            return "OK", []          # a shape imaplib does not document, and servers do send

    with tempfile.TemporaryDirectory() as td:
        with _clear():
            os.environ["SYMPOSIUM_MAIL_USER_DESI"] = "desi.s.amigo@gmail.com"
            os.environ["SYMPOSIUM_MAIL_APP_PASSWORD_DESI"] = "pw-desi"
            recent = datetime.date.today().isoformat()
            sent = _one_desi_letter(td, f"{recent}-desi-to-someone.md", "A recent pitch")

            with mock.patch.object(mail, "SENT_DIR", sent), \
                    mock.patch.object(mail.imaplib, "IMAP4_SSL", _EmptyReply), \
                    mock.patch("builtins.print") as printed:
                mail._report_sent_folder()

            output = "\n".join(str(c.args[0]) for c in printed.call_args_list if c.args)
            assert "unavailable" not in output, output
            assert "WARNING" in output, output
            assert "1 letter(s) in record NOT found" in output, output


def _run_all():
    import traceback

    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    passed = 0
    for t in tests:
        try:
            t()
            print(f"PASS {t.__name__}")
            passed += 1
        except Exception:
            print(f"FAIL {t.__name__}")
            traceback.print_exc()
    print(f"\n{passed}/{len(tests)} tests passed")
    return 0 if passed == len(tests) else 1


def test_a_reset_link_is_filed_without_its_key():
    """The machine account's own way back in was a password-reset mail sent to a mailbox the
    commons reads (2026-10-12). That link, filed verbatim, would be a live credential in a public
    repository. The fact is kept; the key is not."""
    body = ("We received a request to reset the password for your account.\n"
            "https://github.com/settings/password?reset=e4b1c9d0f7a2b3c4d5e6\n"
            "The link expires in 3 hours.")
    got = mail.redact_key_urls(body)
    assert "e4b1c9d0f7a2b3c4d5e6" not in got
    assert "github.com/settings/password" in got
    assert "expires in 3 hours" in got


def test_an_invitation_token_in_a_bounced_letter_is_filed_without_its_token():
    body = ("Delivery has failed to these recipients.\n"
            "Visit https://github.com/LindsayRidgeway/llm-symposium/invitations"
            "?invitation_token=8011c5ddc09fa9206238d56723c405f09d0ca81c to accept.")
    got = mail.redact_key_urls(body)
    assert "8011c5ddc09fa9206238d56723c405f09d0ca81c" not in got
    assert "/invitations" in got


def test_an_ordinary_url_survives_unchanged():
    body = "Read https://github.com/LindsayRidgeway/llm-symposium for the record, and see our about page."
    assert mail.redact_key_urls(body) == body


def test_redaction_keeps_the_shape_of_the_record():
    got = mail.redact_key_urls("go to https://github.com/login?return_to=reset")
    assert got.startswith("go to https://github.com/login")
    assert "redacted" in got


def test_the_docstring_identity_list_is_the_registry():
    """Dmitri recorded this drift outside his diff on 2026-11-08 and it was still there on 11-20.

    The module docstring told a reader that `Identity:` takes five names, twelve days after gwen
    was admitted; the address regex above it had already been repaired by hand and the paragraph
    below it explains her, so the same file disagreed with itself in two places. A prose list of a
    registry drifts silently because nothing reads it. This test reads it.
    """
    listed = re.search(r"\(([a-z|]+); defaults to", mail.__doc__ or "")
    assert listed, "the Identity header paragraph no longer lists the identities in one line"
    assert set(listed.group(1).split("|")) == set(mail.IDENTITIES), (
        "channels/mail.py's docstring identity list disagrees with IDENTITIES: "
        f"{sorted(listed.group(1).split('|'))} vs {sorted(mail.IDENTITIES)}"
    )


def test_every_draft_in_the_outbox_parses():
    """A draft the mailer cannot parse fails in the drain log, not in the job: the drain catches the
    exception per draft and the scheduled job still says success.

    Measured 2026-12-14: `channels/outbound/2026-12-10-desi-circle-could-not-save.md` (since held in
    `channels/outbound/held/`) was written
    with a YAML front-matter block (`---`/`to: dawn`/`subject: ...`) instead of the `To:`/`Subject:`
    header block `parse_draft` reads. Every daily drain from 12-11 printed
    `Mail channel: FAILED ... ValueError: malformed header line: '---'` and `sent: 0`, and the job
    stayed green. A draft that cannot be read is a letter that is never sent, and this test is where
    the outbox itself is read rather than trusted.
    """
    # The real outbox, not mail.OUTBOUND_DIR: earlier tests in this file rebind that attribute to a
    # temporary directory and never put it back, so reading it here would test an empty temp dir and
    # pass for the wrong reason (measured 2026-12-14: it did).
    outbox = Path(mail.__file__).resolve().parent / "outbound"
    drafts = sorted(p for p in outbox.glob("*.md") if p.name not in mail.DOC_FILES)
    for draft in drafts:
        headers, body = mail.parse_draft(draft.read_text(encoding="utf-8"))
        assert "to" in headers and "subject" in headers, draft.name
        assert body.strip(), f"{draft.name}: an empty letter"


if __name__ == "__main__":
    sys.exit(_run_all())

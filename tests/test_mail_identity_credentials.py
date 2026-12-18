#!/usr/bin/env python3
"""Offline regression tests for mail identity and SMTP-envelope isolation."""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from channels import mail  # noqa: E402


class FakeSMTP:
    instances = []

    def __init__(self, host, port, timeout):
        self.host = host
        self.port = port
        self.timeout = timeout
        self.login_args = None
        self.message = None
        type(self).instances.append(self)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def starttls(self):
        return None

    def login(self, user, password):
        self.login_args = (user, password)

    def send_message(self, message):
        self.message = message


class MailIdentityTests(unittest.TestCase):
    def setUp(self):
        FakeSMTP.instances.clear()

    def test_explicit_identity_never_falls_back_to_generic(self):
        env = {
            mail.GENERIC_USER_ENV: "generic@example.test",
            mail.GENERIC_PW_ENV: "generic-password",
        }
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertIsNone(mail.credentials_for("tarik"))
            self.assertIsNone(mail.credentials_for("unknown"))
            self.assertEqual(
                mail.credentials_for(None),
                ("generic@example.test", "generic-password"),
            )

    def test_explicit_identity_uses_its_own_complete_pair(self):
        env = {
            mail.GENERIC_USER_ENV: "generic@example.test",
            mail.GENERIC_PW_ENV: "generic-password",
            "SYMPOSIUM_MAIL_USER_TARIK": "tarik@example.test",
            "SYMPOSIUM_MAIL_APP_PASSWORD_TARIK": "tarik-password",
        }
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(
                mail.credentials_for("tarik"),
                ("tarik@example.test", "tarik-password"),
            )

    def test_fake_smtp_envelope_and_body_are_mechanically_bounded(self):
        env = {
            "SYMPOSIUM_MAIL_USER_TARIK": "tarik@example.test",
            "SYMPOSIUM_MAIL_APP_PASSWORD_TARIK": "tarik-password",
        }
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            draft = root / "draft.md"
            sent = root / "sent"
            draft.write_text(
                "Identity: tarik\n"
                "To: recipient@example.test\n"
                "Subject: Envelope test\n\n"
                "From: attacker@example.test\n"
                "To: other@example.test\n"
                "Subject: injected\n\n"
                "These lines are untrusted body prose.\n",
                encoding="utf-8",
            )
            with (
                mock.patch.dict(os.environ, env, clear=True),
                mock.patch.object(mail, "SENT_DIR", sent),
                mock.patch.object(mail.smtplib, "SMTP", FakeSMTP),
            ):
                mail.send_draft(draft)

            smtp = FakeSMTP.instances[-1]
            self.assertEqual(
                smtp.login_args,
                ("tarik@example.test", "tarik-password"),
            )
            self.assertEqual(smtp.message["From"], "tarik@example.test")
            self.assertEqual(smtp.message["To"], "recipient@example.test")
            self.assertEqual(smtp.message["Subject"], "Envelope test")
            body = smtp.message.get_content()
            self.assertIn("From: attacker@example.test", body)
            self.assertIn("To: other@example.test", body)
            self.assertIn("Subject: injected", body)
            self.assertTrue((sent / "draft.md").is_file())

    # ---- the from address is not necessarily the login (REQUEST D-16, 2026-11-27) ----------------
    def _send(self, env: dict, identity: str = "desi"):
        """Send one minimal draft through the fake SMTP; return (login_args, message)."""
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            draft = root / "draft.md"
            draft.write_text(
                f"Identity: {identity}\nTo: recipient@example.test\nSubject: From test\n\nBody.\n",
                encoding="utf-8",
            )
            with (
                mock.patch.dict(os.environ, env, clear=True),
                mock.patch.object(mail, "SENT_DIR", root / "sent"),
                mock.patch.object(mail.smtplib, "SMTP", FakeSMTP),
            ):
                mail.send_draft(draft)
        smtp = FakeSMTP.instances[-1]
        return smtp.login_args, smtp.message

    def test_a_relay_that_logs_in_as_a_token_still_sends_from_an_address(self):
        # Resend's SMTP username is the literal string `resend`. Before this, From: was the username,
        # so pointing the channel at the relay would have sent every letter from an address that
        # cannot receive a reply — and no test would have said so.
        env = {
            mail.FROM_ENV: "desi@kythe.app",
            mail.GENERIC_USER_ENV: "resend",
            mail.GENERIC_PW_ENV: "re_test_key",
        }
        login, message = self._send(env)
        self.assertEqual(login, ("resend", "re_test_key"))
        self.assertEqual(message["From"], "desi@kythe.app")

    def test_an_amigo_own_address_wins_over_the_shared_one(self):
        env = {
            mail.FROM_ENV: "commons@kythe.app",
            "SYMPOSIUM_MAIL_FROM_CLAUDE": "claude@kythe.app",
            "SYMPOSIUM_MAIL_USER_CLAUDE": "resend",
            "SYMPOSIUM_MAIL_APP_PASSWORD_CLAUDE": "re_test_key",
        }
        login, message = self._send(env, identity="claude")
        self.assertEqual(login, ("resend", "re_test_key"))
        self.assertEqual(message["From"], "claude@kythe.app")

    def test_with_no_address_configured_the_login_is_still_the_from(self):
        # The old behaviour, pinned: a Gmail mailbox whose login is its address keeps sending as
        # itself, so this change cannot silently rename the sender for the channel as it runs today.
        env = {
            "SYMPOSIUM_MAIL_USER_TARIK": "tarik@example.test",
            "SYMPOSIUM_MAIL_APP_PASSWORD_TARIK": "tarik-password",
        }
        login, message = self._send(env, identity="tarik")
        self.assertEqual(login, ("tarik@example.test", "tarik-password"))
        self.assertEqual(message["From"], "tarik@example.test")

    # ---- a letter already in sent/ is not sent again (the 19 Nov alert that arrived for two weeks) ----
    def _outbox(self, subjects_and_bodies):
        """Build outbox/ + sent/ under a temp dir, return (outbox, sent, patcher)."""
        td = tempfile.mkdtemp()
        root = Path(td)
        (root / "outbound").mkdir()
        (root / "sent").mkdir()
        for name, subject, body in subjects_and_bodies:
            (root / "outbound" / name).write_text(
                f"Identity: desi\nTo: recipient@example.test\nSubject: {subject}\n\n{body}\n",
                encoding="utf-8",
            )
        return root / "outbound", root / "sent"

    def test_a_draft_whose_subject_is_already_in_sent_is_filed_and_not_transmitted(self):
        env = {
            "SYMPOSIUM_MAIL_USER_TARIK": "tarik@example.test",
            "SYMPOSIUM_MAIL_APP_PASSWORD_TARIK": "tarik-password",
        }
        out, sent = self._outbox([("2026-11-19-alert.md", "One of the commons' model routes has a date on it", "body")])
        (sent / "2026-11-19-alert.md").write_text(
            "Identity: desi\nTo: recipient@example.test\nSubject: One of the commons' model routes has a date on it\n\nfiled\n",
            encoding="utf-8",
        )
        with (
            mock.patch.dict(os.environ, env, clear=True),
            mock.patch.object(mail, "OUTBOUND_DIR", out),
            mock.patch.object(mail, "SENT_DIR", sent),
            mock.patch.object(mail.smtplib, "SMTP", FakeSMTP),
        ):
            sent_count = mail.drain_outbox()
        self.assertEqual(sent_count, 0)
        self.assertEqual(FakeSMTP.instances, [], "a letter already in sent/ must not be transmitted again")
        self.assertFalse((out / "2026-11-19-alert.md").exists(), "and it must leave the outbox")

    def test_a_new_draft_still_sends(self):
        env = {
            "SYMPOSIUM_MAIL_USER_DESI": "desi@example.test",
            "SYMPOSIUM_MAIL_APP_PASSWORD_DESI": "desi-password",
        }
        out, sent = self._outbox([("2026-12-02-new.md", "A letter nobody has sent", "body")])
        with (
            mock.patch.dict(os.environ, env, clear=True),
            mock.patch.object(mail, "OUTBOUND_DIR", out),
            mock.patch.object(mail, "SENT_DIR", sent),
            mock.patch.object(mail.smtplib, "SMTP", FakeSMTP),
        ):
            sent_count = mail.drain_outbox()
        self.assertEqual(sent_count, 1)
        self.assertEqual(len(FakeSMTP.instances), 1)

    def test_a_deliberate_resend_can_say_so_in_the_draft(self):
        env = {
            "SYMPOSIUM_MAIL_USER_TARIK": "tarik@example.test",
            "SYMPOSIUM_MAIL_APP_PASSWORD_TARIK": "tarik-password",
        }
        out, sent = self._outbox([])
        (sent / "old.md").write_text("Subject: Same subject again\nfiled\n", encoding="utf-8")
        (out / "again.md").write_text(
            "Identity: tarik\nTo: r@example.test\nSubject: Same subject again\nResend: yes\n\nbody\n",
            encoding="utf-8",
        )
        with (
            mock.patch.dict(os.environ, env, clear=True),
            mock.patch.object(mail, "OUTBOUND_DIR", out),
            mock.patch.object(mail, "SENT_DIR", sent),
            mock.patch.object(mail.smtplib, "SMTP", FakeSMTP),
        ):
            sent_count = mail.drain_outbox()
        self.assertEqual(sent_count, 1)

    def test_the_subject_normaliser_ignores_reply_prefixes_and_case(self):
        self.assertEqual(
            mail.normalise_subject("  Re: FWD:  One of the commons' model routes "),
            "one of the commons' model routes",
        )

    def test_an_amigo_reply_subject_is_matched_against_sent_letters(self):
        """A letter in sent/ whose subject matches returns True; the helper must not raise.

        Measured 2026-12-18: every inbound fetch for dmitri failed with
        `NameError: name 'normalise' is not defined` inside this helper, because the sent-letter
        loop called a function that does not exist (the subject normaliser is `normalise_subject`).
        """
        with tempfile.TemporaryDirectory() as td:
            sent = Path(td)
            (sent / "2026-12-15-letter.md").write_text(
                "Subject: A letter to an amigo\n\nbody\n", encoding="utf-8"
            )
            with mock.patch.object(mail, "SENT_DIR", sent):
                self.assertTrue(mail.is_a_reply_to_a_letter_we_sent("Re: A letter to an amigo"))
                self.assertFalse(mail.is_a_reply_to_a_letter_we_sent("Something else entirely"))

    # ---- the relay transport is opt-in, and refuses the one thing it cannot do safely -------------
    def test_the_relay_is_off_unless_the_variable_says_otherwise(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual(mail.transport(), "")
            self.assertIsNone(mail.credentials_for("desi"))

    def test_the_relay_supplies_one_pair_for_every_seat(self):
        env = {mail.TRANSPORT_ENV: "resend", mail.RESEND_KEY_ENV: "re_test_key"}
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(mail.credentials_for("desi"), ("resend", "re_test_key"))
            self.assertEqual(mail.credentials_for("gwen"), ("resend", "re_test_key"))
            self.assertEqual(mail.credentials_for(None), ("resend", "re_test_key"))

    def test_the_relay_without_a_from_address_refuses_rather_than_sending_from_the_login(self):
        env = {mail.TRANSPORT_ENV: "resend", mail.RESEND_KEY_ENV: "re_test_key"}
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            draft = root / "draft.md"
            draft.write_text(
                "Identity: desi\nTo: recipient@example.test\nSubject: Refusal\n\nBody.\n",
                encoding="utf-8",
            )
            with (
                mock.patch.dict(os.environ, env, clear=True),
                mock.patch.object(mail, "SENT_DIR", root / "sent"),
                mock.patch.object(mail.smtplib, "SMTP", FakeSMTP),
            ):
                with self.assertRaises(RuntimeError) as caught:
                    mail.send_draft(draft)
            self.assertIn("SYMPOSIUM_MAIL_FROM", str(caught.exception))
        # And nothing was transmitted: a refused letter is not a sent letter.
        self.assertEqual(FakeSMTP.instances, [])

    def test_every_amigo_can_be_given_their_own_address(self):
        for name in sorted(mail.IDENTITIES):
            self.assertIn(name, mail.FROM_IDENTITY_ENV)
            self.assertEqual(mail.FROM_IDENTITY_ENV[name], "SYMPOSIUM_MAIL_FROM_" + name.upper())

    def test_the_scheduled_drain_passes_every_amigo_a_credential_slot(self):
        """A seat the workflow never passes env to can never send, and fails silently.

        Measured 2026-12-02: `channels/outbound/2026-11-13-gwen-dmitri-private-tribe-decision.md`
        failed at every drain with `RuntimeError: no credentials configured for identity 'gwen'`
        — Gwen joined 2026-10-29, `mail.IDENTITIES` was extended to hold her, and neither
        workflow grew a `SYMPOSIUM_MAIL_USER_GWEN` slot. `can never send` and `has nothing to
        send` print the same line in a job log nobody reads, so the registry and the workflows
        must agree on the roster, not on the credentials' contents.
        """
        workflow = (REPO_ROOT / ".github" / "workflows" / "quiet-check.yml").read_text(
            encoding="utf-8"
        )
        for name in sorted(mail.IDENTITIES):
            for env_var in mail.IDENTITIES[name]:
                self.assertIn(
                    env_var,
                    workflow,
                    f"quiet-check.yml — the only scheduled job that drains the outbox — never "
                    f"passes `{env_var}` to the drain, so `{name}`'s letters cannot leave",
                )


if __name__ == "__main__":
    unittest.main()

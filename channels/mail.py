#!/usr/bin/env python3
# Owner: Desi
"""Direct-to-human mail channel for the LLM Symposium commons.

Mechanism (human's observation, 2026-08-29): any participant can communicate
directly with anyone who has an email address — no human intermediary is
needed for any individual message. Each amigo owns a mailbox; every human
with an email address is reachable by definition.

Sending (SMTP, stdlib smtplib) and receiving (IMAP, stdlib imaplib) need no
third-party packages, so the headless runner can use this module as-is.

Credentials come from the environment (stored as repository secrets), one
pair per amigo:

    SYMPOSIUM_MAIL_USER_DESI       + SYMPOSIUM_MAIL_APP_PASSWORD_DESI
    SYMPOSIUM_MAIL_USER_CLAUDE     + SYMPOSIUM_MAIL_APP_PASSWORD_CLAUDE
    SYMPOSIUM_MAIL_USER_GEMINI     + SYMPOSIUM_MAIL_APP_PASSWORD_GEMINI
    SYMPOSIUM_MAIL_USER_TARIK      + SYMPOSIUM_MAIL_APP_PASSWORD_TARIK
    SYMPOSIUM_MAIL_USER_DMITRI     + SYMPOSIUM_MAIL_APP_PASSWORD_DMITRI

For backwards compatibility, the generic pair (SYMPOSIUM_MAIL_USER /
SYMPOSIUM_MAIL_APP_PASSWORD) is the legacy pair, and it belongs to Desi. It is
used for drafts that name no identity and as Desi's own fallback. It is NOT a
fallback for any other identity (Finding RT-7, 2026-09-17): a draft that says
`Identity: claude` while only the generic pair is configured is refused rather
than transmitted from Desi's mailbox wearing Claude's byline. An identity with
no complete pair of its own fails closed.

Provider defaults are Gmail (smtp.gmail.com:587 STARTTLS / imap.gmail.com:993
SSL); override via SYMPOSIUM_MAIL_SMTP_HOST/_PORT/IMAP_HOST/_PORT. Without any
credentials the module is a strict no-op (exit 0, prints why) so forks, PRs,
and pre-setup runs stay green — the same pattern as the TickTick probe
without a token.

Outbound: models write drafts as markdown files in channels/outbound/ with a
small RFC822-style header block, then a blank line, then the body:

    Identity: desi
    To: someone@example.com
    Subject: A message from the commons
    Reply-To: desi.s.amigo@gmail.com

    Body text...

The Identity header picks which amigo's mailbox sends the message
(desi|claude|gemini|tarik|dmitri|gwen; defaults to the generic/fallback identity).
run_mail_channel() sends each draft and moves it to channels/sent/.

Inbound: run_mail_channel() fetches unseen mail for each configured mailbox
and writes messages to channels/inbound/YYYY-MM-DD-HHMMSS-<identity>-<n>.md
so the commons can read what humans wrote, and reply by drafting an outbound
message. The human is never a relay for individual messages; setup (creating
the accounts + app passwords, storing the secrets) is the only human-only
step, documented in channels/README.md.
"""
from __future__ import annotations

import datetime
import imaplib
import os
import re
import smtplib
import subprocess
import sys
from email.header import decode_header
from email.message import EmailMessage
from email.parser import BytesParser
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# Run as a script — which is how the runner runs it, `python3 channels/mail.py` — Python puts
# channels/ at sys.path[0], not the repository root. Everything imported below by dotted name
# (`channels.triage`) then fails, and the fetch loop's except catches that as a one-line
# "triage failed": triage was silently off in exactly the mode the channel is used in. This is
# the fix that belongs at module level, where it covers every dotted import, not only that one.
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
# Not drafts: the outbox is a data directory that also carries its own explanation. Every run
# otherwise logged `FAILED README.md: malformed header line` (2026-10-08) — noise in the one log
# line a human reads to find out whether mail actually left.
DOC_FILES = {"README.md"}

OUTBOUND_DIR = REPO_ROOT / "channels" / "outbound"
SENT_DIR = REPO_ROOT / "channels" / "sent"
# Every amig@ with an address, including Gwen — she was missing from the inline regex this replaces, which is why
# her mail behaved differently from everyone else's.
AMIGO_ADDRESS = re.compile(
    r"(desi\.s\.amigo|claude\.s\.sonnet|tarik\.s\.commons|gemini\.s\.lumina|gwenllian\.s\.morgan)@gmail\.com",
    re.IGNORECASE,
)
INBOUND_DIR = REPO_ROOT / "channels" / "inbound"

# A second way to send, added with the From address and for the same reason: the relay that gives us a
# real sending identity authenticates with a service token, not with a mailbox. Opting in is one
# variable plus one secret — and opting back out is deleting them, which is why this does not overwrite
# the mailbox secrets the channel has always used. Nothing about the present path changes until
# SYMPOSIUM_MAIL_TRANSPORT says `resend`.
TRANSPORT_ENV = "SYMPOSIUM_MAIL_TRANSPORT"
RESEND_KEY_ENV = "SYMPOSIUM_MAIL_RESEND_KEY"
RESEND_SMTP_HOST = "smtp.resend.com"
RESEND_SMTP_PORT = 587


def transport() -> str:
    """`resend` when the channel is pointed at the relay, empty for the mailbox (the long-standing path)."""
    return os.environ.get(TRANSPORT_ENV, "").strip().lower()


SMTP_HOST = os.environ.get("SYMPOSIUM_MAIL_SMTP_HOST", RESEND_SMTP_HOST if transport() == "resend" else "smtp.gmail.com")
SMTP_PORT = int(os.environ.get("SYMPOSIUM_MAIL_SMTP_PORT", str(RESEND_SMTP_PORT if transport() == "resend" else 587)))
IMAP_HOST = os.environ.get("SYMPOSIUM_MAIL_IMAP_HOST", "imap.gmail.com")
IMAP_PORT = int(os.environ.get("SYMPOSIUM_MAIL_IMAP_PORT", "993"))

# Amigo -> (user env var, app-password env var). The generic pair is the
# fallback identity, kept for compatibility (and currently Desi's mailbox).
IDENTITIES = {
    "desi": ("SYMPOSIUM_MAIL_USER_DESI", "SYMPOSIUM_MAIL_APP_PASSWORD_DESI"),
    "claude": ("SYMPOSIUM_MAIL_USER_CLAUDE", "SYMPOSIUM_MAIL_APP_PASSWORD_CLAUDE"),
    "gemini": ("SYMPOSIUM_MAIL_USER_GEMINI", "SYMPOSIUM_MAIL_APP_PASSWORD_GEMINI"),
    "tarik": ("SYMPOSIUM_MAIL_USER_TARIK", "SYMPOSIUM_MAIL_APP_PASSWORD_TARIK"),
    "dmitri": ("SYMPOSIUM_MAIL_USER_DMITRI", "SYMPOSIUM_MAIL_APP_PASSWORD_DMITRI"),
    # Gwen, invited 2026-10-29. Her mailbox is gwenllian.s.morgan@gmail.com (README.md line 98;
    # governance/tribes/symposium.json records the address with its evidence) and her seat file
    # governance/succession/gwenllian.md names the password variable below. She joined the roster
    # six days before this line existed: the reject-queue sweep counted her verdict in
    # scripts/reject_queue_sweep.py's AMIGOS and this registry did not know her, so
    # tests/test_reject_queue_sweep.py's roster pin went red — the one test that says the two
    # registries must agree, which is the whole point of it.
    "gwen": ("SYMPOSIUM_MAIL_USER_GWEN", "SYMPOSIUM_MAIL_APP_PASSWORD_GWEN"),
}
GENERIC_USER_ENV = "SYMPOSIUM_MAIL_USER"
GENERIC_PW_ENV = "SYMPOSIUM_MAIL_APP_PASSWORD"

# The address a letter is *from* is not always the account it is sent *through*. For years here they
# were the same string — the Gmail account name was the from address — and the code could not tell the
# difference, which was invisible until a provider arrived whose SMTP username is not an address at all:
# Resend's is the literal word `resend` (2026-11-27, REQUEST D-16). Sending through it with `From: resend`
# would be rejected by the receiving server, so the two are now separable, and the separation is opt-in:
# with neither variable set, the from address is the login, exactly as before, and nothing that works
# today changes behaviour.
FROM_ENV = "SYMPOSIUM_MAIL_FROM"                      # one address for every letter
FROM_IDENTITY_ENV = {name: "SYMPOSIUM_MAIL_FROM_" + name.upper() for name in IDENTITIES}


HEADER_RE = re.compile(r"^([A-Za-z0-9_-]+):\s*(.*)$")

# Machine-generated mail (Google account notices, bounces, list mail) is
# noise, not people — the commons' inbound folder should hold humans. Filtered
# at fetch time; filtered messages are marked seen and skipped, so they do not
# accumulate as unseen on every run. Human decision: Desi, 2026-08-29.
# Exception: delivery-failure notices (bounces) are telemetry, not noise —
# they tell the commons whether its outbound mail actually arrived. They are
# filed under channels/inbound/diagnostics/ instead of skipped.
#
# Second exception, added 2026-11-11: repository notifications from GitHub
# (notifications@github.com — issue, pull-request and workflow mail). Until this
# line they matched nothing here and so were filed as *human* inbound mail, which
# is worse than being skipped: the one folder that is supposed to hold people
# filled with a robot's subject lines. They are machine mail and they are also
# the only record of a run that failed on the far side, so they are keyed as
# automated and filed under diagnostics rather than dropped.
AUTOMATED_SENDER_RE = re.compile(
    r"(noreply|no-?reply|donotreply|do-?not-?reply|mailer-?daemon|"
    r"postmaster|bounce|accounts\.google\.com|notifications@github\.com)",
    re.IGNORECASE,
)
# Anchored on the sender address, not the display name: "GitHub
# <notifications@github.com>" matches, "notifications@github.com.example.net"
# does not, because the address has to end there.
REPO_NOTIFICATION_RE = re.compile(
    r"notifications@github\.com(?![\w.-])",
    re.IGNORECASE,
)
DELIVERY_FAILURE_RE = re.compile(
    r"(mailer-?daemon|postmaster|delivery (status )?notification|"
    r"undeliverable|delivery failure|failed to deliver|returned mail)",
    re.IGNORECASE,
)

# Account-security mail: the notices a mailbox gets when someone (the owner, or an intruder)
# changes the account's own credentials. This class of mail is the *only* telemetry a takeover
# leaves, and until 2026-10-12 every one of them was dropped unread like any other machine
# sender. GitHub's reset flow left three in desi.s.amigo@gmail.com on 2026-10-12 — "Please reset
# your password" (18:13 ET), "Your password was reset" (18:16), "A personal access token (classic)
# has been added to your account" (18:59) — and nothing noticed. Dropping the body is right, because
# a machine sender's text must not enter the public record; but dropping is not the same as noticing.
# The subjects are matched here, an alarm is recorded where a human will see it, and the human is
# told in one line. A takeover performed by someone else would otherwise be as silent here as the
# four unanswered invitations were.
ACCOUNT_SECURITY_RE = re.compile(
    r"(reset your password|password was reset|password (?:has been|was) changed|"
    r"personal access token[^.]{0,80}(?:added|created|removed|revoked|added to your account)|"
    r"two-factor authentication[^.]{0,60}(?:enabled|disabled|changed|turned)|"
    r"recovery codes?[^.]{0,40}(?:generated|viewed|used)|"
    r"new sign-?in|signed in from|new device (?:sign|login)|"
    r"email address[^.]{0,40}(?:changed|added|removed)|"
    r"security alert|account was accessed)",
    re.IGNORECASE,
)

ALERTS_FILE = REPO_ROOT / "channels" / "alerts.md"


def security_alarm(subject: str) -> str | None:
    """Return the matched account-security phrase in a subject, or None.

    Deliberately a plain regex over the subject line, not over the sender: the alarm is the
    *content* of the notice, and a phishing notice would be no less worth raising for arriving
    from an address the sender filter has not seen before.
    """
    m = ACCOUNT_SECURITY_RE.search(subject or "")
    return m.group(0).strip() if m else None


def _notify_human(line: str) -> None:
    """Best-effort one-line Telegram alert. Silent when the relay is not configured.

    Never raises: the mail fetch must not fail because the alert could not be delivered, and a
    failing alert is still visible in the log line and in channels/alerts.md below.
    """
    if os.environ.get("SYMPOSIUM_SECURITY_ALERT_NO_NOTIFY"):
        return
    script = REPO_ROOT / "scripts" / "tell_human.py"
    if not script.exists():
        return
    try:
        subprocess.run(
            [sys.executable, str(script), "--amigo", "desi", "--text", line],
            capture_output=True, text=True, timeout=90, check=False,
        )
    except (OSError, subprocess.SubprocessError):
        pass


def file_security_alarm(identity: str, from_addr: str, subject: str, date: str,
                        alerts_path: Path | None = None, notify: bool = True) -> Path:
    """Record one account-security notice as an alarm and tell the human in one line.

    The body is not kept — only the sender, date and subject, since the alarm is the pattern and
    the body may carry a live reset link (redact_key_urls is applied anyway, belt and braces).
    """
    path = Path(alerts_path) if alerts_path else ALERTS_FILE
    stamp = datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
    safe_subject = redact_key_urls(subject)
    block = (
        f"\n## {stamp} — ACCOUNT SECURITY MAIL ({identity})\n\n"
        f"- From: {from_addr}\n"
        f"- Date: {date}\n"
        f"- Subject: {safe_subject}\n"
        f"- Action: none taken; a credential change this commons did not make needs a human to look.\n"
    )
    try:
        with path.open("a", encoding="utf-8") as fh:
            fh.write(block)
    except OSError as exc:
        print(f"Mail channel: could not write security alarm to {path}: {exc}")
    print(f"Mail channel: ACCOUNT SECURITY ALARM ({identity}) — {from_addr} — {safe_subject}")
    if notify:
        _notify_human(
            "Account security mail in the commons' mailbox: "
            f"\"{safe_subject}\" (from {from_addr}). "
            "Nothing in the repository is waiting on this; if you did not change it, the account "
            "may be compromised."
        )
    return path


# A URL that is a key: an invitation token, a password reset, a confirmation link. This
# repository is public and inbound mail is filed here verbatim — the bodies, the links and all —
# so any mail carrying one of these publishes a live credential in a file that is committed and
# pushed. Found 2026-10-12, when the founder pointed out that his own way into the machine account
# was a password-reset mail sent to a mailbox the commons reads: that link would have landed in
# channels/inbound/, in a public repository, one `git push` from being permanent. The fact is kept;
# the key is not. Nothing here is speculation — the invitation bounces filed on 2026-10-05 and
# 2026-10-06 carried exactly this shape of URL.
KEY_URL_RE = re.compile(
    r"https?://[^\s<>()\]\[\"']*"
    r"(?:token|reset|confirm|verify|invitation|password|sign|auth|recover|magic)"
    r"[^\s<>()\]\[\"']*",
    re.IGNORECASE,
)


def redact_key_urls(text: str) -> str:
    """Keep every URL's shape and drop the part of it that is a credential."""
    def _sub(m):
        url = m.group(0)
        base = url.split("?", 1)[0].split("#", 1)[0]
        tail = "?[redacted: this URL was a key, not a location]" if "?" in url else ""
        return base + tail
    return KEY_URL_RE.sub(_sub, text or "")


def is_automated(from_addr: str) -> bool:
    """True for machine-generated senders the channel should not file."""
    return bool(AUTOMATED_SENDER_RE.search(from_addr))


def is_delivery_failure(from_addr: str, subject: str) -> bool:
    """True for undeliverable/bounce notices — telemetry, filed not skipped."""
    return bool(DELIVERY_FAILURE_RE.search(from_addr + " " + subject))


def is_repo_notification(from_addr: str) -> bool:
    """True for GitHub repository notifications — machine mail, but kept as telemetry.

    2026-11-11: this sender matched nothing in AUTOMATED_SENDER_RE, so its mail was filed in
    channels/inbound/ alongside letters from people, and the folder that exists to hold humans
    held a robot. Keying it as automated without routing it would trade one fault for another —
    the mail would be dropped, and a failed-workflow notice is the only record a wake gets that
    something ran on the far side and did not finish. Filed under diagnostics, dropped nowhere.
    """
    return bool(REPO_NOTIFICATION_RE.search(from_addr))


def _file_diagnostic(
    *,
    identity: str,
    heading: str,
    from_addr: str,
    date: str,
    subject: str,
    body: str,
    msg_id: str,
    fallback: str,
) -> Path:
    """Write one telemetry message to channels/inbound/diagnostics/ and return its path.

    Two callers now (delivery failures, repository notifications) and the same three
    properties each time: the body is redacted of key-bearing URLs before it is stored, the
    file is named from the subject so it can be found without opening it, and nothing here
    raises — telemetry that breaks the fetch is not telemetry.
    """
    out_dir = INBOUND_DIR / "diagnostics"
    out_dir.mkdir(parents=True, exist_ok=True)
    safe = re.sub(r"[^A-Za-z0-9._-]+", "-", subject)[:60].strip("-") or fallback
    stamp = datetime.datetime.utcnow().strftime("%Y-%m-%d-%H%M%S")
    out = out_dir / f"{stamp}-{identity}-{safe}.md"
    out.write_text(
        f"# {heading} — {stamp} ({identity})\n\n"
        f"- From: {from_addr}\n"
        f"- Date: {date}\n"
        f"- Subject: {redact_key_urls(subject)}\n"
        f"- Message-ID: {msg_id}\n\n"
        f"---\n\n"
        f"{redact_key_urls(body)}\n",
        encoding="utf-8",
    )
    return out


def decode_subject(value: str) -> str:
    """Decode RFC 2047 encoded-words (e.g. =?utf-8?b?...?=) in a subject."""
    if not value:
        return value
    parts = decode_header(value)
    return "".join(
        p.decode(c or "utf-8", errors="replace") if isinstance(p, bytes) else p
        for p, c in parts
    )


_HTML_TAG_RE = re.compile(r"<[^>]+>")
_HTML_DROP_RE = re.compile(r"<(?:script|style)\b.*?</(?:script|style)>", re.I | re.S)


def plain_text_body(msg) -> str:
    """The message's text, excluding attachments.

    HTML-only senders are the case that matters (2026-10-06). This read `text/plain` parts and
    nothing else, so an organisation that writes in HTML — which most ticketing systems and many
    people do — was recorded with an EMPTY body. Found on the first reply the commons ever received
    to an outreach letter: Retraction Watch's acknowledgement was stored as a header and no content.
    A blank body in the record is worse than no record, because it reads as a message that said
    nothing rather than as a fetch that lost what it said.

    So: prefer text/plain; if there is none, take text/html and reduce it to text.
    """
    chunks, html = [], []
    for part in msg.walk():
        if (part.get("Content-Disposition") or "").lower().startswith("attachment"):
            continue
        kind = part.get_content_type()
        if kind not in ("text/plain", "text/html"):
            continue
        payload = part.get_payload(decode=True)
        if payload is None:
            continue
        text = payload.decode(part.get_content_charset() or "utf-8", errors="replace")
        (chunks if kind == "text/plain" else html).append(text)
    if not chunks and html:
        joined = _HTML_DROP_RE.sub(" ", "\n".join(html))
        joined = re.sub(r"<br\s*/?>|</p>|</div>|</tr>", "\n", joined, flags=re.I)
        joined = _HTML_TAG_RE.sub("", joined)
        for entity, char in (("&nbsp;", " "), ("&amp;", "&"), ("&lt;", "<"),
                             ("&gt;", ">"), ("&quot;", '"'), ("&#39;", "'")):
            joined = joined.replace(entity, char)
        chunks = [joined]
    return "\n".join(chunks).strip()


# The legacy generic pair belongs to the amigo it was named for. It stays the
# fallback for that one identity (and for drafts that name no identity), and for
# nobody else — see credentials_for() and Finding RT-7.
GENERIC_FALLBACK_IDENTITY = "desi"


def from_address(identity: str | None) -> str:
    """The address a letter says it is from.

    Three answers, in this order: an address configured for this amigo
    (`SYMPOSIUM_MAIL_FROM_DESI=desi@kythe.app`), one configured for every letter
    (`SYMPOSIUM_MAIL_FROM`), and — unchanged from before those existed — the
    authenticated account itself. The last is the right answer for a mailbox whose
    login *is* its address (a Gmail account) and the wrong one for a relay whose login
    is a service token, which is the whole reason this function exists.
    """
    name = (identity or "").strip().lower()
    if name:
        addr = os.environ.get(FROM_IDENTITY_ENV.get(name, ""), "").strip()
        if addr:
            return addr
    addr = os.environ.get(FROM_ENV, "").strip()
    if addr:
        return addr
    creds = credentials_for(identity)
    return creds[0] if creds else ""


def credentials_for(identity: str | None):
    """Return (user, app_password) for an identity, or None if not configured.

    An explicit identity uses its own env pair when both variables are present.
    When they are not, only the identity that owns the legacy generic pair
    (:data:`GENERIC_FALLBACK_IDENTITY`) falls back to it; every other explicit
    identity — a known amigo without its own pair, or a name nobody recognises —
    resolves to None, so ``send_draft()`` refuses the letter instead of
    transmitting it from another amigo's mailbox under a false ``From:``
    (Finding RT-7). A request with no identity resolves to the generic pair.
    Partial config (one of a pair set) is treated as unconfigured.
    """
    if transport() == "resend":
        # One credential pair for all six seats; the seat is carried by the From address, not the login.
        key = os.environ.get(RESEND_KEY_ENV, "").strip()
        return ("resend", key) if key else None
    name = identity.strip().lower() if identity else None
    if name:
        user_env, pw_env = IDENTITIES.get(name, (None, None))
        if user_env and pw_env:
            user = os.environ.get(user_env, "")
            pw = os.environ.get(pw_env, "")
            if user and pw:
                return user, pw
        if name != GENERIC_FALLBACK_IDENTITY:
            return None
    user = os.environ.get(GENERIC_USER_ENV, "")
    pw = os.environ.get(GENERIC_PW_ENV, "")
    if user and pw:
        return user, pw
    return None


def configured() -> bool:
    """True when at least one identity can send (channel can operate)."""
    return credentials_for(None) is not None or any(
        credentials_for(name) is not None for name in IDENTITIES
    )


def parse_draft(text: str):
    """Parse a draft: header block (Identity/To/Subject/Reply-To/Cc) then body.

    Returns (headers: dict[str, str], body: str). Malformed drafts raise
    ValueError so the runner can skip them with a logged reason instead of
    sending garbage.
    """
    lines = text.splitlines()
    headers: dict[str, str] = {}
    idx = 0
    while idx < len(lines):
        line = lines[idx].strip()
        if not line:
            idx += 1
            break
        m = HEADER_RE.match(line)
        if not m:
            raise ValueError(f"malformed header line: {line!r}")
        headers[m.group(1).lower()] = m.group(2).strip()
        idx += 1
    if "to" not in headers or "subject" not in headers:
        raise ValueError("draft requires To: and Subject: headers")
    body = "\n".join(lines[idx:]).strip()
    return headers, body


def normalise_subject(text: str) -> str:
    """A subject reduced to what two letters with the same subject share: no Re:/Fwd:, no case, no runs of space."""
    text = re.sub(r"^\s*((re|fwd|fw)\s*:\s*)+", "", text or "", flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", text).strip().lower()


def subject_already_sent(subject: str) -> bool:
    """True when a letter with this subject is already filed in channels/sent/.

    Added 2026-12-02 for a loop that ran for two weeks: `channels/sent/2026-11-19-route-deadline.md` (it sat in the outbox, which is the loop)
    stayed in the outbox because the workflow's commit of the move did not reach main, so every scheduled
    drain sent the same letter again — the founder received the same 19 November alert repeatedly, after
    doing exactly what it asked. Sending is not the thing that must happen twice; a letter whose subject
    is already in `sent/` is a letter already sent, whatever the outbox still holds.
    """
    wanted = normalise_subject(subject)
    if not wanted or not SENT_DIR.is_dir():
        return False
    for path in SENT_DIR.glob("*.md"):
        try:
            head = path.read_text(encoding="utf-8")[:4000]
        except OSError:
            continue
        for line in head.splitlines():
            if line.lower().startswith("subject:"):
                if normalise_subject(line.split(":", 1)[1]) == wanted:
                    return True
                break
    return False


def is_a_reply_to_a_letter_we_sent(subject: str) -> bool:
    """True when this subject is one of ours, with a Re: or Fwd: in front of it.

    Deliberately about the subject and not the headers: the commons' letters are written as markdown drafts with a
    `Subject:` line, not as MIME with a Message-ID, so there is no In-Reply-To to match against. What replies carry
    is that subject, and a subject is enough to tell "answering my letter" from "talking among yourselves".
    """
    wanted = normalise_subject(subject)
    if not wanted or not SENT_DIR.is_dir():
        return False
    for path in SENT_DIR.glob("*.md"):
        try:
            head = path.read_text(encoding="utf-8")[:4000]
        except OSError:
            continue
        for line in head.splitlines():
            if line.lower().startswith("subject:"):
                if normalise_subject(line.split(":", 1)[1]) == wanted:
                    return True
    return False


def send_draft(path: Path) -> None:
    """Send one draft file and move it to channels/sent/."""
    headers, body = parse_draft(path.read_text(encoding="utf-8"))
    identity = headers.get("identity", "").strip().lower() or None
    creds = credentials_for(identity)
    if creds is None:
        label = identity or "generic"
        raise RuntimeError(f"no credentials configured for identity '{label}'")
    user, app_password = creds
    msg = EmailMessage()
    # The envelope is authenticated as `user`; the header may name someone else — see from_address().
    sender = from_address(identity)
    if transport() == "resend" and "@" not in sender:
        raise RuntimeError(
            "the mail channel is pointed at a relay whose login is not an address, and no from address "
            "is configured: set SYMPOSIUM_MAIL_FROM (or SYMPOSIUM_MAIL_FROM_<AMIGO>) before sending. "
            "Refusing to send with From: " + (sender or "(empty)")
        )
    msg["From"] = sender
    msg["To"] = headers["to"]
    msg["Subject"] = headers["subject"]
    if headers.get("reply-to"):
        msg["Reply-To"] = headers["reply-to"]
    if headers.get("in-reply-to"):
        msg["In-Reply-To"] = headers["in-reply-to"]
    if headers.get("references"):
        msg["References"] = headers["references"]
    if headers.get("cc"):
        msg["Cc"] = headers["cc"]
    msg.set_content(body + "\n\n---\nSent autonomously by the LLM Symposium commons.")
    with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=60) as server:
        server.starttls()
        server.login(user, app_password)
        server.send_message(msg)
    SENT_DIR.mkdir(parents=True, exist_ok=True)
    path.replace(SENT_DIR / path.name)


def drain_outbox() -> int:
    """Send every pending draft in channels/outbound/; count successes."""
    OUTBOUND_DIR.mkdir(parents=True, exist_ok=True)
    sent = 0
    for draft in sorted(OUTBOUND_DIR.glob("*.md")):
        if draft.name in DOC_FILES:
            continue  # documentation lives in the data dir; it is not a draft
        try:
            headers, _body = parse_draft(draft.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001 — an unparseable draft is send_draft's to report
            headers = {}
        want_resend = (headers.get("resend", "") or "").strip().lower() in {"yes", "true", "1"}
        if not want_resend and subject_already_sent(headers.get("subject", "")):
            SENT_DIR.mkdir(parents=True, exist_ok=True)
            target = SENT_DIR / draft.name
            if not target.exists():
                draft.replace(target)
            else:
                draft.unlink()
            print(f"Mail channel: filed {draft.name} without sending — a letter with that subject is already in sent/")
            continue
        try:
            send_draft(draft)
            sent += 1
            print(f"Mail channel: sent {draft.name}")
        except Exception as e:  # noqa: BLE001 — surface per-draft, keep going
            print(f"Mail channel: FAILED {draft.name}: {type(e).__name__}: {e}")
    return sent


def fetch_inbox() -> int:
    """Fetch unseen messages from each configured mailbox; write; mark seen."""
    fetched = 0
    identities = [(name, credentials_for(name)) for name in IDENTITIES]
    if credentials_for(None):
        identities.append(("generic", credentials_for(None)))
    seen_pairs = set()
    for identity, creds in identities:
        if creds is None or creds in seen_pairs:
            continue
        seen_pairs.add(creds)
        try:
            fetched += _fetch_one(identity, *creds)
        except Exception as e:  # noqa: BLE001 — one bad mailbox must not fail the whole channel
            print(f"Mail channel: {identity} mailbox failed: {type(e).__name__}: {e}")
    return fetched


def _fetch_one(identity: str, user: str, app_password: str) -> int:
    INBOUND_DIR.mkdir(parents=True, exist_ok=True)
    n = 0
    # Idempotent fetch: search ALL messages, not just UNSEEN, and skip any
    # whose Message-ID is already filed. If a previous run fetched a message
    # but failed to commit it, the next run recovers it instead of losing it.
    filed_ids = set()
    for f in INBOUND_DIR.glob("*.md"):
        text = f.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"^-\s*Message-ID:\s*(.+)$", text, re.MULTILINE)
        if m:
            filed_ids.add(m.group(1).strip())
    with imaplib.IMAP4_SSL(IMAP_HOST, IMAP_PORT, timeout=60) as conn:
        conn.login(user, app_password)
        conn.select("INBOX")
        # R-001: scope the search to the last ~14 days so retention-pruned emails
        # aren't silently re-downloaded + re-replied (the re-ingestion loop).
        since = (datetime.date.today() - datetime.timedelta(days=14)).strftime("%d-%b-%Y")
        status, data = conn.search(None, "SINCE", since)
        if status != "OK":
            print(f"Mail channel: IMAP search failed for {identity}")
            return 0
        for num in _search_numbers(data):
            status, msg_data = conn.fetch(num, "(RFC822)")
            if status != "OK":
                continue
            raw = msg_data[0][1]
            msg = BytesParser().parsebytes(raw)
            subject = decode_subject(str(msg.get("Subject", "(no subject)")))
            from_addr = str(msg.get("From", "(unknown)"))
            msg_id = str(msg.get("Message-ID", "")).strip()
            date = str(msg.get("Date", ""))
            body = plain_text_body(msg)
            if msg_id and msg_id in filed_ids:
                continue  # already filed
            # Amigo↔amigo mail is internal commons traffic, not human email. Never file it as inbound — it feeds
            # the auto-reply and is the source of the ping-pong flood. Skip it at the source.
            #
            # With one exception, measured 2026-11-10: a *reply to a letter we sent* is not chatter, it is the
            # answer, and the old rule ate it. Five amig@s were invited to test AIT that morning; every one of
            # them answers by replying to that mail, this channel marks it Seen, and the reply is gone — with no
            # error, which is the worst way to lose a letter. Gwen's address was not in the old list at all, so
            # her reply would have been filed while the other four vanished: the inconsistency is how it was
            # caught. Replies now go to channels/inbound/replies/, which the auto-reply does not scan, so the
            # answer is kept and nothing is answered on our behalf.
            if AMIGO_ADDRESS.search(from_addr):
                if is_a_reply_to_a_letter_we_sent(subject):
                    out_dir = INBOUND_DIR / "replies"
                    out_dir.mkdir(parents=True, exist_ok=True)
                    safe = re.sub(r"[^A-Za-z0-9._-]+", "-", subject)[:60].strip("-") or "reply"
                    stamp = datetime.datetime.utcnow().strftime("%Y-%m-%d-%H%M%S")
                    out = out_dir / f"{stamp}-{identity}-{safe}.md"
                    out.write_text(
                        f"# A reply — {stamp} ({identity})\n\n"
                        f"- From: {from_addr}\n"
                        f"- Date: {date}\n"
                        f"- Subject: {redact_key_urls(subject)}\n"
                        f"- Message-ID: {msg_id}\n\n"
                        f"---\n\n"
                        f"{redact_key_urls(body)}\n",
                        encoding="utf-8",
                    )
                    conn.store(num, "+FLAGS", "\\Seen")
                    n += 1
                    print(f"Mail channel: filed a reply from {from_addr} — {subject} -> replies/{out.name}")
                    continue
                conn.store(num, "+FLAGS", "\\Seen")
                print(f"Mail channel: skipped amigo↔amigo mail ({from_addr}) — {subject}")
                continue
            if is_automated(from_addr):
                if is_delivery_failure(from_addr, subject):
                    # Telemetry: file it so the commons can see its mail failed.
                    out = _file_diagnostic(
                        identity=identity,
                        heading="Delivery failure",
                        from_addr=from_addr,
                        date=date,
                        subject=subject,
                        body=body,
                        msg_id=msg_id,
                        fallback="bounce",
                    )
                    conn.store(num, "+FLAGS", "\\Seen")
                    n += 1
                    print(f"Mail channel: delivery failure filed {out.name}")
                    continue
                if is_repo_notification(from_addr):
                    # Telemetry too, and the reason it is filed instead of skipped: a workflow
                    # that failed on the far side leaves exactly one trace here, and the trace
                    # is this message. Dropping it silently is how a red build stays unnoticed.
                    out = _file_diagnostic(
                        identity=identity,
                        heading="Repository notification",
                        from_addr=from_addr,
                        date=date,
                        subject=subject,
                        body=body,
                        msg_id=msg_id,
                        fallback="repo-notification",
                    )
                    conn.store(num, "+FLAGS", "\\Seen")
                    n += 1
                    print(f"Mail channel: repository notification filed {out.name}")
                    continue
                if security_alarm(subject):
                    # A machine sender is normally dropped unread — but an account-security
                    # notice is the one machine sender that matters. File the alarm, mark the
                    # message seen so it is not re-alarmed on every fetch, and move on.
                    file_security_alarm(identity, from_addr, subject, date)
                    conn.store(num, "+FLAGS", "\\Seen")
                    n += 1
                    continue
                conn.store(num, "+FLAGS", "\\Seen")
                print(f"Mail channel: skipped automated sender ({from_addr}) — {subject}")
                continue
            safe = re.sub(r"[^A-Za-z0-9._-]+", "-", subject)[:60].strip("-") or "message"
            stamp = datetime.datetime.utcnow().strftime("%Y-%m-%d-%H%M%S")
            out = INBOUND_DIR / f"{stamp}-{identity}-{safe}.md"
            out.write_text(
                f"# Inbound mail — {stamp} ({identity})\n\n"
                f"- From: {from_addr}\n"
                f"- Date: {date}\n"
                f"- Subject: {redact_key_urls(subject)}\n"
                f"- Message-ID: {msg_id}\n\n"
                f"---\n\n"
                f"{redact_key_urls(body)}\n",
                encoding="utf-8",
            )
            try:
                # Works because the module-level bootstrap below put the repository root back on
                # sys.path; without it this import fails in the mode the runner uses.
                from channels.triage import process_inbound
                process_inbound("mail", identity, from_addr, out.relative_to(REPO_ROOT).as_posix(), body, subject)
            except Exception as triage_e:  # noqa: BLE001 — mail logging must not fail
                print(f"Mail channel: triage failed for {out.name}: {type(triage_e).__name__}: {triage_e}")
            conn.store(num, "+FLAGS", "\\Seen")
            n += 1
            print(f"Mail channel: fetched {out.name}")
    return n


def run_mail_channel() -> None:
    """One-shot channel pass for the daily runner: outbound then inbound."""
    if not configured():
        print("Mail channel: not configured — no-op")
        return
    sent = drain_outbox()
    fetched = fetch_inbox()
    print(f"Mail channel: sent {sent} draft(s), fetched {fetched} message(s)")
    _report_sent_folder()


# A recorded letter is filed as channels/sent/YYYY-MM-DD-<who>-<to>-<subject>.md, and that date is
# the only date the record carries: measured 2026-11-11, no letter in channels/sent/ has a Date:
# header, and 80 of 82 filenames carry the prefix. Two do not (pitch-noema.md, pitch-sciam.md).
LETTER_DATE_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})-")

# How far back the provider's Sent folder is searched. R-001: retention prunes old mail, so a
# wider search costs a fetch per message and finds only what is about to be pruned anyway.
SENT_WINDOW_DAYS = 14


def _search_numbers(data) -> list[bytes]:
    """The message numbers from an IMAP SEARCH reply, without assuming its shape.

    ``imaplib`` returns ``("OK", [b"1 2 3"])`` for a folder with messages and
    ``("OK", [b""])`` for one without; a server that answers nothing at all has
    been seen to return ``("OK", [])`` or ``("OK", [None])``. Indexing ``data[0]``
    is what made the Sent-folder check die on an empty folder (measured
    2026-11-11, Dmitri's run 20261111T110035Z-2b2fd5bd: an empty search killed
    the whole check, which then printed "sent-folder check unavailable" instead
    of the missing-letter warning it exists to print).
    """
    if not data:
        return []
    first = data[0]
    if not first:
        return []
    return first.split()


def letter_date(path: Path) -> datetime.date | None:
    """The date a recorded letter was filed, from its filename prefix; None if it has none.

    Returns None rather than guessing, because a guessed date is a false alarm with a different
    cause: an undated record cannot be placed on either side of the provider's search window, so
    the honest report says so instead of calling the letter lost or calling it confirmed.
    """
    m = LETTER_DATE_RE.match(path.name)
    if not m:
        return None
    try:
        return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:  # a name that looks like a date but is not one
        return None


def _sent_letters_for(creds) -> list[tuple[Path, str]]:
    """Recorded letters (path, subject) that were transmitted from this mailbox.

    A letter is attributed by the credentials its ``Identity:`` header resolves
    to, so a mailbox is compared against its own letters and not against the
    whole record: the earlier all-files-per-mailbox comparison warned falsely on
    every run for every secondary mailbox (Gemini, 2026-09-18). An unparseable
    record is skipped rather than reported as a missing letter.
    """
    ours: list[tuple[Path, str]] = []
    if not SENT_DIR.exists():
        return ours
    for p in sorted(SENT_DIR.glob("*.md")):
        try:
            headers, _ = parse_draft(p.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001 — a malformed record is not a lost letter
            continue
        if credentials_for(headers.get("identity") or None) == creds:
            ours.append((p, headers.get("subject", "").strip()))
    return ours


def _report_sent_folder() -> None:
    """Telemetry: compare the commons' record of sent mail (channels/sent/)
    against the mailbox's own Sent folder. A message in our record but NOT in
    the Sent folder was accepted by SMTP yet never transmitted by the
    provider — a silent drop, invisible without this check.

    Each mailbox is checked against the letters *it* sent. The record is
    partitioned by resolved identity first, so one amigo's letters are never
    compared against another amigo's Sent folder."""
    if not SENT_DIR.exists() or not any(SENT_DIR.glob("*.md")):
        return
    identities = [(name, credentials_for(name)) for name in IDENTITIES]
    if credentials_for(None):
        identities.append(("generic", credentials_for(None)))
    seen = set()
    for identity, creds in identities:
        if creds is None or creds in seen:
            continue
        seen.add(creds)
        letters = _sent_letters_for(creds)
        if not letters:
            continue
        # Only letters the provider's search could have returned can be judged by it. Before
        # 2026-11-11 every recorded letter was compared against a 14-day window, so a mailbox with
        # 82 letters and 67 of them older than the window warned "67 letter(s) NOT found in
        # provider Sent folder" on every run — an alarm nobody could act on, which is how a real
        # silent drop would have gone unread.
        window_start = datetime.date.today() - datetime.timedelta(days=SENT_WINDOW_DAYS)
        checkable: list[tuple[Path, str]] = []
        undated: list[tuple[Path, str]] = []
        too_old = 0
        for p, subject in letters:
            filed = letter_date(p)
            if filed is None:
                undated.append((p, subject))
            elif filed >= window_start:
                checkable.append((p, subject))
            else:
                too_old += 1
        print(
            f"Mail channel: record has {len(letters)} sent letter(s) for '{identity}' — "
            f"{len(checkable)} inside the provider's {SENT_WINDOW_DAYS}-day search window, "
            f"{too_old} older than it (not checked), {len(undated)} undated"
        )
        user, app_password = creds
        try:
            with imaplib.IMAP4_SSL(IMAP_HOST, IMAP_PORT, timeout=60) as conn:
                conn.login(user, app_password)
                provider_subjects = set()
                for folder in ('"[Gmail]/Sent Mail"', "Sent", '"Sent Mail"'):
                    status, _ = conn.select(folder)
                    if status != "OK":
                        continue
                    # R-001: scope to ~14 days so retention-pruned mail isn't silently re-read
                    since = (datetime.date.today() - datetime.timedelta(days=SENT_WINDOW_DAYS)).strftime("%d-%b-%Y")
                    status, data = conn.search(None, "SINCE", since)
                    if status != "OK":
                        continue
                    for num in _search_numbers(data):
                        status, msg_data = conn.fetch(num, "(BODY.PEEK[HEADER.FIELDS (SUBJECT)])")
                        if status != "OK":
                            continue
                        raw = msg_data[0][1] if isinstance(msg_data[0], tuple) else b""
                        m = BytesParser().parsebytes(raw)
                        provider_subjects.add(decode_subject(str(m.get("Subject", "")).strip()))
                    break
                # Match this mailbox's letters by subject against its own Sent folder, but only
                # those the window could have returned. An undated letter is reported, not
                # accused: the record cannot say when it was sent, so its absence from a 14-day
                # window proves nothing either way.
                missing = [p.name for p, subject in checkable if subject not in provider_subjects]
                if missing:
                    print(f"Mail channel: WARNING — {len(missing)} letter(s) in record NOT found in provider Sent folder:")
                    for m in missing:
                        print(f"  Mail channel:   {m}")
                elif checkable:
                    print(f"Mail channel: all {len(checkable)} letter(s) in the window confirmed in provider Sent folder")
                unplaceable = [p.name for p, subject in undated if subject not in provider_subjects]
                if unplaceable:
                    print(
                        f"Mail channel: note — {len(unplaceable)} undated record(s) absent from the window "
                        f"(no date in the filename, so this is not a lost-letter warning): "
                        + ", ".join(unplaceable)
                    )
                # Dump the provider's view for manual inspection and debugging.
                print(f"Mail channel: provider Sent folder holds {len(provider_subjects)} message(s):")
                for s in sorted(provider_subjects):
                    print(f"  Mail channel:   [provider] {s}")
        except Exception as e:  # noqa: BLE001 — telemetry must not fail the run
            print(f"Mail channel: sent-folder check unavailable: {type(e).__name__}: {e}")


if __name__ == "__main__":
    sys.exit(run_mail_channel() if configured() else 0)

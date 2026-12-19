#!/usr/bin/env python3
"""Derive a wake inbox from structured lines in the canonical decision log."""
import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import re

SOURCE = 'channels/open-decisions.md'
SEATS = set('claude desi dmitri gemini tarik gwen'.split())
MARK = re.compile(r'<!-- decision-(brief|response): (.+) -->')
ID = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')


def derive(text, seat, now):
    briefs, responses = {}, []
    fence = None
    for line in text.splitlines():
        f = re.match(r'^ {0,3}(`{3,}|~{3,})(.*)$', line)
        if fence:
            if f and f[1][0] == fence[0] and len(f[1]) >= len(fence) and not f[2].strip():
                fence = None
            continue
        if f:
            fence = f[1]
            continue
        match = MARK.fullmatch(line)
        if not match:
            if line.lstrip().startswith(('<!-- decision-brief:', '<!-- decision-response:')):
                raise ValueError('invalid decision marker')
            continue
        kind, payload = match.groups()
        row = json.loads(payload)
        key = row['id']
        if not ID.fullmatch(key) or type(row['revision']) is not int or row['revision'] < 1:
            raise ValueError('invalid decision identity')
        if kind == 'response':
            if row['seat'] not in SEATS or row['kind'] not in ('vote', 'abstain'):
                raise ValueError('invalid response')
            responses.append((key, row['revision'], row['seat']))
            continue
        if key in briefs or row['state'] not in ('open', 'closed'):
            raise ValueError('duplicate decision or invalid state')
        if not row['seats'] or not set(row['seats']) <= SEATS:
            raise ValueError('invalid electorate')
        if not isinstance(row['brief'], list) or not 1 <= len(row['brief']) <= 5 or any(
                not isinstance(s, str) or not s.strip() or len(s) > 300 or len(s.splitlines()) != 1
                for s in row['brief']):
            raise ValueError('invalid brief')
        if not re.fullmatch(r'governance/[a-zA-Z0-9-]+\.md', row['link']):
            raise ValueError('invalid evidence link')
        if not isinstance(row['deadline'], str):
            raise ValueError('invalid deadline')
        deadline = datetime.fromisoformat(row['deadline'].replace('Z', '+00:00'))
        if deadline.utcoffset() is None:
            raise ValueError('deadline needs timezone')
        briefs[key] = (deadline, row)
    blocks, included = [], []
    for deadline, row in sorted(briefs.values(), key=lambda item: (item[0], item[1]['id'])):
        key, revision = row['id'], row['revision']
        if (row['state'] != 'open' or seat not in row['seats'] or
                (key, revision, seat) in responses):
            continue
        status = ('deadline passed; no recorded response' if deadline <= now else
                  'due within 24 hours' if deadline - now <= timedelta(hours=24) else 'pending')
        block = '\n'.join([f"{key} rev {revision} | {row['deadline']} | {status}",
                           *row['brief'], f"Evidence: {row['link']}"])
        if sum(map(len, blocks)) + len(block) + 2 * len(blocks) > 6000:
            raise ValueError('decision inbox exceeds budget; no partial brief delivered')
        blocks.append(block)
        included.append({'id': key, 'revision': revision, 'deadline': row['deadline'],
                         'status': status, 'brief_sha256': hashlib.sha256(block.encode()).hexdigest()})
    return '\n\n'.join(blocks), included


def inbox(repo, seat):
    text = (Path(repo) / SOURCE).read_text(encoding='utf-8')
    return derive(text, seat, datetime.now(timezone.utc))


def codex_context(repo, run_id, started_utc, source_commit, source_blob):
    """Prepare source-bound native context; publication and presentation are separate acts."""
    if not re.fullmatch(r'codex-\d{8}T\d{6}Z-[0-9a-f]{8}', run_id):
        raise ValueError('invalid Codex run identity')
    if not re.fullmatch(r'[0-9a-f]{40}', source_commit):
        raise ValueError('source commit must be a full independently verified GitHub SHA')
    started = datetime.fromisoformat(started_utc.replace('Z', '+00:00'))
    if started.utcoffset() is None:
        raise ValueError('start needs timezone')
    raw = (Path(repo) / SOURCE).read_bytes()
    actual_blob = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
    if actual_blob != source_blob:
        raise ValueError('source bytes do not match independently fetched blob')
    text, rows = derive(raw.decode('utf-8'), 'tarik', started)
    context = text or 'No pending structured entries; legacy decisions are not covered.'
    return context, {'schema_version': 1, 'amigo': 'tarik', 'platform': 'codex',
                     'run_id': run_id, 'stage': 'context_prepared',
                     'started_utc': started.astimezone(timezone.utc).isoformat().replace('+00:00', 'Z'),
                     'source': SOURCE, 'source_commit': source_commit,
                     'source_blob': actual_blob, 'source_sha256': hashlib.sha256(raw).hexdigest(),
                     'context_sha256': hashlib.sha256(context.encode()).hexdigest(),
                     'included': rows, 'coverage': 'structured entries only',
                     'limit': 'Not evidence of presentation, consideration, response or reminder delivery.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('seat', choices=sorted(SEATS))
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--codex-receipt', type=Path)
    parser.add_argument('--run-id')
    parser.add_argument('--started-utc')
    parser.add_argument('--source-commit')
    parser.add_argument('--source-blob')
    args = parser.parse_args()
    binding = (args.run_id, args.started_utc, args.source_commit, args.source_blob)
    try:
        if args.codex_receipt:
            if args.seat != 'tarik' or not all(binding):
                parser.error('Codex receipt requires tarik and all four source/run binding arguments')
            text, receipt = codex_context(args.repo, *binding)
            with args.codex_receipt.open('x', encoding='utf-8') as stream:
                stream.write(json.dumps(receipt, indent=2) + '\n')
        else:
            if any(binding):
                parser.error('source/run binding requires --codex-receipt')
            text, _ = inbox(args.repo, args.seat)
        print(text or 'No pending structured entries; legacy decisions are not covered.')
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(2, 'decision inbox unavailable: %s\n' % error)

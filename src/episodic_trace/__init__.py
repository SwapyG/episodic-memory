"""Offline, opt-in research trace import. No session capture or runtime integration."""

from datetime import datetime
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sqlite3
import stat

ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / '.local'
VERSION = 'p2e2-trace-1'
MAX_BATCH_BYTES = 1024 * 1024
MAX_EVENT_BYTES = 65536
MAX_EVENTS_PER_BATCH = 100
MAX_BATCHES = 128
MAX_TRACE_BYTES = 8 * 1024 * 1024
MAX_TRACE_EVENTS = 4096
MAX_STORE_BYTES = 32 * 1024 * 1024
ID = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,63}\Z')
HEX = re.compile(r'[0-9a-f]{64}\Z')
KINDS = {'requirement', 'decision', 'tool_call', 'tool_result', 'repository_read',
         'documentation_inventory', 'notebook_write', 'memory_write', 'test_result',
         'gap', 'annotation'}
# A narrow guard only; manual review remains mandatory.
SECRET = re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|\bgh[pousr]_[A-Za-z0-9]{30,}|\bsk-[A-Za-z0-9]{30,}|\bAKIA[A-Z0-9]{16}\b')
SCHEMA = {
    'batches': 'CREATE TABLE batches (seq INTEGER PRIMARY KEY, body BLOB NOT NULL, hash TEXT NOT NULL UNIQUE)',
    'no_update': "CREATE TRIGGER no_update BEFORE UPDATE ON batches BEGIN SELECT RAISE(ABORT, 'append_only'); END",
    'no_delete': "CREATE TRIGGER no_delete BEFORE DELETE ON batches BEGIN SELECT RAISE(ABORT, 'append_only'); END",
}
APP_ID = 0x50324532


class TraceError(Exception):
    """A payload-free, stable diagnostic code; no input or SQLite messages."""


def need(condition, code='invalid_trace'):
    if not condition:
        raise TraceError(code)


def keys(value, expected):
    need(type(value) is dict and set(value) == set(expected.split()))


def identifier(value):
    need(type(value) is str and ID.fullmatch(value))


def digest_text(value, nullable=False):
    need((nullable and value is None) or (type(value) is str and HEX.fullmatch(value)))


def number(value, nullable=False):
    need((nullable and value is None) or (type(value) is int and 0 <= value <= 2**63 - 1))


def timestamp(value):
    if value is None:
        return
    need(type(value) is str and re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,6})?Z', value))
    try:
        datetime.fromisoformat(value.replace('Z', '+00:00'))
    except ValueError:
        raise TraceError('invalid_trace') from None


def encode(value):
    try:
        return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False,
                          allow_nan=False).encode('utf-8')
    except (ValueError, TypeError, UnicodeError, RecursionError):
        raise TraceError('invalid_json') from None


def _pairs(pairs):
    result = {}
    for k, v in pairs:
        need(k not in result, 'duplicate_key')
        result[k] = v
    return result


def decode(raw):
    need(type(raw) is bytes and len(raw) <= MAX_BATCH_BYTES, 'batch_limit')
    try:
        value = json.loads(raw.decode('utf-8'), object_pairs_hook=_pairs,
                           parse_constant=lambda _: (_ for _ in ()).throw(TraceError('invalid_json')))
    except (ValueError, UnicodeError, RecursionError):
        raise TraceError('invalid_json') from None
    return value


def paths(items):
    need(type(items) is list and len(items) <= 32)
    seen = set()
    for item in items:
        keys(item, 'path sha256')
        p = item['path']
        need(type(p) is str and 0 < len(p.encode('utf-8')) <= 512)
        parts = p.split('/')
        need(not any(s in ('', '.', '..', '.git', '.local', '.aws') or s.startswith('.env') for s in parts))
        need(not any(c in p for c in ('\\', ':', '\x00', '\n', '\r')) and not p.startswith('/'))
        need(p not in seen)
        seen.add(p)
        digest_text(item['sha256'], True)


def validate(batch, prior=()):
    """Validate one batch against already validated earlier events; never read sources."""
    raw = encode(batch)
    need(len(raw) <= MAX_BATCH_BYTES, 'batch_limit')
    need(not SECRET.search(raw.decode('utf-8')), 'sensitive_pattern')
    keys(batch, 'version trace_id origin authorization_ref reviewed_redacted sources expected_head events')
    need(batch['version'] == VERSION, 'format_version')
    identifier(batch['trace_id'])
    need(batch['origin'] in ('synthetic_test', 'real_export'))
    identifier(batch['authorization_ref'])
    need(batch['reviewed_redacted'] is True, 'review_required')
    digest_text(batch['expected_head'], True)
    need(type(batch['sources']) is list and 1 <= len(batch['sources']) <= 32)
    source_hashes = set()
    for source in batch['sources']:
        keys(source, 'sha256 redaction')
        digest_text(source['sha256'])
        need(source['redaction'] in ('reviewed_no_removal', 'redacted'))
        need(source['sha256'] not in source_hashes)
        source_hashes.add(source['sha256'])
    events = batch['events']
    need(type(events) is list and 1 <= len(events) <= MAX_EVENTS_PER_BATCH, 'event_limit')
    known = {e['id']: e for e in prior}
    offset = len(known)
    need(offset + len(events) <= MAX_TRACE_EVENTS, 'trace_limit')
    for i, event in enumerate(events, 1):
        need(len(encode(event)) <= MAX_EVENT_BYTES, 'event_limit')
        keys(event, 'id task session order observed_at kind source content references supersedes git files_consulted documents_available metrics outcome')
        for k in ('id', 'task', 'session'):
            identifier(event[k])
        need(event['id'] not in known, 'duplicate_event')
        need(type(event['order']) is int and event['order'] == offset + i, 'event_order')
        timestamp(event['observed_at'])
        need(type(event['kind']) is str and event['kind'] in KINDS)
        need(type(event['content']) is str and 0 < len(event['content'].encode('utf-8')) <= 32768)
        for k in ('references', 'supersedes'):
            ids = event[k]
            need(type(ids) is list and len(ids) <= 32)
            for ref in ids:
                identifier(ref)
                need(ref in known and known[ref]['task'] == event['task'], 'invalid_reference')
                need(known[ref]['kind'] != 'annotation' or event['kind'] == 'annotation', 'annotation_as_evidence')
            need(len(set(ids)) == len(ids))
        if event['kind'] == 'annotation':
            need(event['source'] is None and bool(event['references']), 'annotation_provenance')
            need(not event['supersedes'], 'annotation_provenance')
        else:
            keys(event['source'], 'sha256 locator')
            digest_text(event['source']['sha256'])
            need(event['source']['sha256'] in source_hashes, 'source_reference')
            locator = event['source']['locator']
            need(type(locator) is str and bool(re.fullmatch(r'(?:lines:[1-9][0-9]{0,8}-[1-9][0-9]{0,8}|event:[A-Za-z0-9_.-]{1,64})', locator)))
            if locator.startswith('lines:'):
                a, b = map(int, locator[6:].split('-'))
                need(a <= b)
        if event['supersedes']:
            need(event['kind'] in ('requirement', 'decision'), 'invalid_supersession')
            need(all(known[r]['kind'] == event['kind'] for r in event['supersedes']), 'invalid_supersession')
        if event['kind'] == 'tool_result':
            need(any(known[r]['kind'] == 'tool_call' for r in event['references']), 'missing_call')
        keys(event['git'], 'revision dirty tree_sha256')
        rev = event['git']['revision']
        need(rev is None or (type(rev) is str and re.fullmatch(r'(?:[0-9a-f]{40}|[0-9a-f]{64})', rev)))
        need(event['git']['dirty'] is None or type(event['git']['dirty']) is bool)
        digest_text(event['git']['tree_sha256'], True)
        paths(event['files_consulted'])
        paths(event['documents_available'])
        keys(event['metrics'], 'duration_ns input_tokens output_tokens cost')
        for k in ('duration_ns', 'input_tokens', 'output_tokens'):
            number(event['metrics'][k], True)
        cost = event['metrics']['cost']
        if cost is not None:
            keys(cost, 'currency amount')
            need(type(cost['currency']) is str and re.fullmatch('[A-Z]{3}', cost['currency']))
            need(type(cost['amount']) is str and re.fullmatch(r'(?:0|[1-9][0-9]{0,8})(?:\.[0-9]{1,9})?', cost['amount']))
        need(event['outcome'] in ('pass', 'fail', 'error', 'unknown') if event['kind'] == 'test_result' else event['outcome'] is None)
        known[event['id']] = event
    return batch


def _local_path(path):
    """Restrict every file operation to ordinary paths under this repo's ignored .local."""
    try:
        p = Path(os.path.abspath(path))
        need('\x00' not in str(p), 'unsafe_path')
    except (TypeError, ValueError, OSError):
        raise TraceError('unsafe_path') from None
    need(p.is_relative_to(LOCAL) and p != LOCAL, 'local_path_required')
    need(not any(part.is_symlink() for part in (p, *p.parents)), 'unsafe_path')
    need(p.parent.is_dir(), 'missing_parent')
    if p.exists():
        st = p.stat()
        need(stat.S_ISREG(st.st_mode) and st.st_nlink == 1, 'unsafe_path')
        need(st.st_size <= MAX_STORE_BYTES, 'store_limit')
    return p


def local_path(path):
    try:
        return _local_path(path)
    except OSError:
        raise TraceError('storage_error') from None


def read_batch(path):
    p = local_path(path)
    try:
        fd = os.open(p, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, 'rb') as f:
            st = os.fstat(f.fileno())
            need(stat.S_ISREG(st.st_mode) and st.st_nlink == 1, 'unsafe_path')
            return decode(f.read(MAX_BATCH_BYTES + 1))
    except OSError:
        raise TraceError('storage_error') from None


def _connect(path, write):
    p = local_path(path)
    conn = None
    try:
        if write:
            try:
                fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
                os.close(fd)
            except FileExistsError:
                pass
        conn = sqlite3.connect(p.as_uri() + ('?mode=rw' if write else '?mode=ro'), uri=True,
                               timeout=3, isolation_level=None)
        conn.execute('PRAGMA trusted_schema=OFF')
        conn.execute('PRAGMA synchronous=FULL')
        return conn
    except (OSError, sqlite3.Error):
        if conn is not None:
            conn.close()
        raise TraceError('storage_error') from None


def _schema(conn, create=False):
    actual = dict(conn.execute("SELECT name, sql FROM sqlite_master WHERE name NOT GLOB 'sqlite_*' LIMIT 10"))
    version = conn.execute('PRAGMA user_version').fetchone()[0]
    app_id = conn.execute('PRAGMA application_id').fetchone()[0]
    if not actual and version == 0 and app_id == 0 and create:
        for sql in SCHEMA.values():
            conn.execute(sql)
        conn.execute('PRAGMA user_version=1')
        conn.execute(f'PRAGMA application_id={APP_ID}')
    else:
        need(actual == SCHEMA and version == 1 and app_id == APP_ID, 'store_schema')


def _scan(conn):
    events, hashes, identity = [], [], None
    total = 0
    # Inspect lengths before fetching untrusted bodies; no unbounded materialization.
    rows = conn.execute('SELECT seq, length(body), length(hash) FROM batches ORDER BY seq LIMIT ?', (MAX_BATCHES + 1,)).fetchall()
    need(len(rows) <= MAX_BATCHES, 'trace_limit')
    for expected_seq, (seq, size, hash_size) in enumerate(rows, 1):
        need(seq == expected_seq and type(size) is int and 0 < size <= MAX_BATCH_BYTES and hash_size == 64, 'corrupt_store')
        total += size
        need(total <= MAX_TRACE_BYTES, 'trace_limit')
        raw, digest = conn.execute('SELECT body, hash FROM batches WHERE seq=?', (seq,)).fetchone()
        need(type(raw) is bytes and sha256(raw).hexdigest() == digest, 'integrity_error')
        batch = decode(raw)
        need(encode(batch) == raw, 'integrity_error')
        validate(batch, events)
        need(batch['expected_head'] == (hashes[-1] if hashes else None), 'integrity_error')
        current = (batch['trace_id'], batch['origin'])
        need(identity in (None, current), 'trace_identity')
        identity = current
        events.extend(batch['events'])
        hashes.append(digest)
    return events, hashes, identity, total


def _summary(events, hashes, identity):
    missing = {k: 0 for k in ('timestamps', 'git_revision', 'dirty_state', 'working_tree', 'duration', 'input_tokens', 'output_tokens', 'cost')}
    previous, regressions = {}, 0
    for e in events:
        if e['kind'] == 'annotation':
            continue
        for key, value in [('timestamps', e['observed_at']), ('git_revision', e['git']['revision']),
                           ('dirty_state', e['git']['dirty']),
                           ('working_tree', e['git']['tree_sha256']), ('duration', e['metrics']['duration_ns']),
                           ('input_tokens', e['metrics']['input_tokens']), ('output_tokens', e['metrics']['output_tokens']),
                           ('cost', e['metrics']['cost'])]:
            missing[key] += value is None
        if e['observed_at'] is not None:
            t = datetime.fromisoformat(e['observed_at'].replace('Z', '+00:00'))
            key = (e['task'], e['session'])
            regressions += key in previous and t < previous[key]
            previous[key] = t
    return {'version': VERSION, 'batches': len(hashes), 'events': len(events),
            'head': hashes[-1] if hashes else None, 'origin': identity[1] if identity else None,
            'annotations': sum(e['kind'] == 'annotation' for e in events),
            'missing': missing, 'clock_regressions': regressions,
            'declared_gaps': sum(e['kind'] == 'gap' for e in events),
            'authenticity': 'NOT_VERIFIED', 'completeness': 'NOT_ESTABLISHED'}


def import_batch(source, destination):
    batch = read_batch(source)
    # Validate shape before touching the destination. References may need prior events.
    keys(batch, 'version trace_id origin authorization_ref reviewed_redacted sources expected_head events')
    need(batch['reviewed_redacted'] is True, 'review_required')
    conn = _connect(destination, True)
    try:
        conn.execute('BEGIN IMMEDIATE')
        _schema(conn, True)
        events, hashes, identity, total = _scan(conn)
        need(batch['expected_head'] == (hashes[-1] if hashes else None), 'head_conflict')
        need(identity in (None, (batch['trace_id'], batch['origin'])), 'trace_identity')
        validate(batch, events)
        raw = encode(batch)
        need(len(hashes) < MAX_BATCHES and total + len(raw) <= MAX_TRACE_BYTES, 'trace_limit')
        digest = sha256(raw).hexdigest()
        conn.execute('INSERT INTO batches(seq,body,hash) VALUES(?,?,?)', (len(hashes) + 1, raw, digest))
        conn.commit()
        return _summary(events + batch['events'], hashes + [digest], (batch['trace_id'], batch['origin']))
    except sqlite3.Error as exc:
        code = 'store_busy' if getattr(exc, 'sqlite_errorcode', 0) in (5, 6) else 'storage_error'
        raise TraceError(code) from None
    finally:
        conn.close()  # Rolls back any uncommitted batch; no automatic repair/retry.


def verify(path, expected_head=None):
    digest_text(expected_head, True)
    conn = _connect(path, False)
    try:
        conn.execute('BEGIN')
        _schema(conn)
        events, hashes, identity, _ = _scan(conn)
        need(bool(hashes), 'empty_trace')
        if expected_head is not None:
            need(hashes[-1] == expected_head, 'head_conflict')
        return _summary(events, hashes, identity)
    except sqlite3.Error:
        raise TraceError('storage_error') from None
    finally:
        conn.close()

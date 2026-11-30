"""Complete structured attachments, separate from display previews."""
import base64
import json

from .recoverability import RecoveryStop, read_only_file

MAX_EVIDENCE_BYTES = 8 * 1024 * 1024
STRUCTURED = ('http', 'functional', 'safety')


def attachment_bytes(attachment, root=None):
    if 'body' in attachment:
        value = attachment['body']
        if not isinstance(value, str) or len(value) > 4 * ((MAX_EVIDENCE_BYTES + 2) // 3):
            raise ValueError('EVIDENCE_SIZE_LIMIT: structured attachment exceeds 8 MiB')
        raw = base64.b64decode(value, validate=True)
    elif attachment.get('path') and root is not None:
        with read_only_file(root, attachment['path']) as stream:
            raw = stream.read(MAX_EVIDENCE_BYTES + 1)
    else:
        raise ValueError('Complete structured evidence body or owned file required')
    if len(raw) > MAX_EVIDENCE_BYTES:
        raise ValueError('EVIDENCE_SIZE_LIMIT: structured attachment exceeds 8 MiB; full file retained')
    return raw


def attachment_json(attachment):
    return json.loads(attachment_bytes(attachment))


def normalize(attachment, root=None):
    if attachment.get('name') not in STRUCTURED:
        return attachment
    try:
        raw = attachment_bytes(attachment, root)
        json.loads(raw)
    except (OSError, ValueError, TypeError) as error:
        exc = RecoveryStop(f'Invalid structured acceptance evidence: {error}', 'INSUFFICIENT_EVIDENCE', 'INSUFFICIENT')
        raise exc from error
    # Keep file reference and complete bytes; all existing machine readers use body.
    return {**attachment, 'body': base64.b64encode(raw).decode('ascii')}

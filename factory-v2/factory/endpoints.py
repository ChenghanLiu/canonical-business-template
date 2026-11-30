"""Exact HTTP method/path sets from the owned Spring runtime snapshot."""
import re
from urllib.parse import urlsplit

METHODS = {'GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'TRACE'}
INFRASTRUCTURE = ('/actuator', '/v3/api-docs', '/swagger-ui', '/swagger-resources', '/webjars')


def inventory(rows):
    if not isinstance(rows, list) or not rows:
        raise RuntimeError('Spring endpoint inventory missing/empty')
    result = set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != {'method', 'path'}:
            raise RuntimeError('Malformed Spring endpoint inventory')
        method, path = row['method'], row['path']
        if method not in METHODS | {'OPTIONS', 'HEAD'} or not isinstance(path, str) or not path.startswith('/'):
            raise RuntimeError('Invalid Spring endpoint identity')
        if method in ('OPTIONS', 'HEAD') or path in ('/error', '/swagger-ui.html', '/v3/api-docs.yaml') or any(
                path == prefix or path.startswith(prefix + '/') for prefix in INFRASTRUCTURE):
            continue
        # Intentionally bounded to literal segments and whole-segment variables.
        if any(not re.fullmatch(r'\{[A-Za-z_][\w-]*\}|[^{}*?]+', part) for part in path.split('/') if part):
            raise RuntimeError('Unsupported Spring route pattern: ' + path)
        result.add(method + ' ' + path)
    if not result:
        raise RuntimeError('No business endpoints in Spring inventory')
    return sorted(result)


def match_endpoint(endpoints, method, url):
    path = urlsplit(url).path
    candidates = []
    for endpoint in endpoints:
        verb, pattern = endpoint.split(' ', 1)
        if method != verb:
            continue
        parts = pattern.split('/')
        regex = '/'.join('[^/]+' if part.startswith('{') else re.escape(part) for part in parts)
        if re.fullmatch(regex, path):
            candidates.append((sum(not part.startswith('{') for part in parts), endpoint))
    if not candidates:
        return None
    candidates.sort(reverse=True)
    if len(candidates) > 1 and candidates[0][0] == candidates[1][0]:
        raise RuntimeError('Ambiguous Spring route match: ' + method + ' ' + path)
    return candidates[0][1]

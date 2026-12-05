"""Exercise the running LOCAL synthetic demo proxy (creates/updates a fictional name)."""
import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError

BASE = 'http://127.0.0.1:3000'

def call(method='GET', body=None, extra=None):
    headers = {'Content-Type': 'application/json', **(extra or {})}
    request = Request(BASE + '/api/profile', method=method, headers=headers, data=body)
    try:
        response = urlopen(request, timeout=10)
    except HTTPError as error:
        response = error
    with response:
        return response.status, response.read(), response.headers

name = json.dumps({'display_name': 'Alex Demo'}).encode()
assert call('PUT', name)[0] == 403
assert call('PUT', name, {'Origin': 'https://other.example'})[0] == 403
assert call('GET', extra={'Host': 'other.example'})[0] == 403
origin = {'Origin': BASE}
assert call('PUT', name, {**origin, 'Content-Type': 'text/plain'})[0] == 415
assert call('PUT', b'x' * 2049, origin)[0] == 413
assert call('PUT', b'{"display_name":" "}', origin)[0] == 422
assert call('PUT', b'{"display_name":"Alex","owner_subject":"other"}', origin)[0] == 422
status, body, headers = call('PUT', name, origin)
assert status == 200, (status, body)
saved = json.loads(body)
assert headers['Cache-Control'] == 'no-store'
status, body, _ = call()
assert status == 200 and json.loads(body)['id'] == saved['id']
assert json.loads(body)['display_name'] == 'Alex Demo'
print('11 live proxy assertions passed: saves, persistence, validation, origin/host controls, body limits, and cache policy.')

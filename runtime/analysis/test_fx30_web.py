import hashlib
import json
import sys
from http.client import HTTPConnection
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from navdriver import verify_image
from web_console import WebConsole


def test_image_identity(tmp_path):
    image = tmp_path / 'ui.cpio'
    image.write_bytes(b'good')
    assets = {'cpio': {'size': 4, 'sha256': hashlib.sha256(b'good').hexdigest()}}
    (tmp_path / 'ui-assets.json').write_text(json.dumps(assets))
    assert verify_image(image) == assets
    for wrong in (b'bad', b'fake'):
        image.write_bytes(wrong)
        with pytest.raises(ValueError):
            verify_image(image)


def test_local_console(tmp_path):
    with WebConsole(0, tmp_path, {'ENTER'}) as web:
        def request(path, data=None, **headers):
            conn = HTTPConnection('127.0.0.1', web.server.server_port, timeout=3)
            try:
                headers['Content-Type'] = 'application/json'
                conn.request('POST' if data else 'GET', path, json.dumps(data) if data else None, headers)
                response = conn.getresponse()
                response.read()
                return response.status
            finally:
                conn.close()

        assert request('/') == 200
        assert request('/', Host='remote.invalid') == 403
        key = {'key': 'ENTER'}
        assert request('/api/key', key, Origin='https://remote.invalid') == 403
        assert request('/api/key', key) == 409
        web.phase = 'ready'
        assert request('/api/key', {'key': 'QUIT'}) == 400
        assert request('/api/key', key) == 202
        assert request('/api/key', key) == 429
        assert web.pending.get_nowait() == 'ENTER'
        web.touch_ready = True
        assert request('/api/touch', dict(phase='down', x=640, y=0)) == 400
        for phase in ('down', 'move', 'move', 'up'):
            assert request('/api/touch', dict(phase=phase, x=639, y=479)) == 202
        assert web.touch_pending.get_nowait() == ('down', 639, 479)
        assert web.touch_pending.get_nowait() == ('up', 639, 479)
        frame = tmp_path / 'one.ppm'
        frame.write_bytes(b'P6\n1 1\n255\nabc')
        web.publish(frame)
        web.publish(frame)
        assert web.frame[0] == 1
        assert request('/api/frame.png') == 200
        assert request('/api/frame.png', **{'If-None-Match': '"1"'}) == 304

"""Check the running Compose stack through its public gateway."""
import json
import re
import sys
from urllib.error import HTTPError
from urllib.request import urlopen


def check(base):
    with urlopen(base, timeout=10) as response:
        html = response.read().decode()
    assert 'Kittygram' in html
    script = re.search(r'src="(/static/js/[^"]+)"', html)
    assert script, 'Missing React bundle'
    for path, content_type in (
        (script[1], 'application/javascript'),
        ('/admin/', 'text/html'),
        ('/static/admin/css/base.css', 'text/css'),
    ):
        with urlopen(base + path, timeout=10) as response:
            assert response.headers.get_content_type() == content_type, path
            assert response.read(1), path
    try:
        urlopen(base + '/api/users/', b'username=newuser&password=', timeout=10)
    except HTTPError as error:
        assert error.code == 400 and 'password' in json.load(error)
    else:
        raise AssertionError('Empty password accepted')
    print('Kittygram OK')


if __name__ == '__main__':
    check(sys.argv[1].rstrip('/'))

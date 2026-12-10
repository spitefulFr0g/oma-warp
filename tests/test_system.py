import email.message
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import urllib.request
import urllib.response

from oma_warp.system import System


class FetchUserAgentTests(unittest.TestCase):
    def test_fetches_send_a_fixed_user_agent(self):
        # pkg.cloudflareclient.com refuses urllib's default Python-urllib agent with 403.
        sent = []

        def https_open(handler, request):
            sent.append(request.get_header('User-agent'))
            response = urllib.response.addinfourl(io.BytesIO(b'body'), email.message.Message(),
                                                  request.full_url, code=200)
            response.msg = 'OK'
            return response

        url = 'https://pkg.cloudflareclient.com/dists/resolute/InRelease'
        with tempfile.TemporaryDirectory() as directory, \
                patch.object(urllib.request.HTTPSHandler, 'https_open', https_open):
            self.assertEqual(System().fetch(url, timeout=5), b'body')
            System().fetch_file(url, Path(directory) / 'file', timeout=5, limit=10)
        self.assertEqual(sent, ['oma-warp', 'oma-warp'])


if __name__ == '__main__':
    unittest.main()

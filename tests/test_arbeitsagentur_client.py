import io
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

from backend.sources import arbeitsagentur_client as client


# "patch" replaces urlopen with a fake, so no test uses the internet.
@patch("backend.sources.arbeitsagentur_client.urllib.request.urlopen")
class ClientTest(unittest.TestCase):
    def test_search_asks_the_right_question(self, fake_urlopen):
        fake_urlopen.return_value = io.BytesIO(b'{"ergebnisliste": []}')

        answer = client.search_jobs("Werkstudent Informatik", "Stuttgart", 30, 34)

        self.assertEqual(answer, {"ergebnisliste": []})
        request = fake_urlopen.call_args.args[0]
        self.assertTrue(request.full_url.startswith(client.SEARCH_URL + "?"))
        question = parse_qs(urlparse(request.full_url).query)
        self.assertEqual(question["was"], ["Werkstudent Informatik"])
        self.assertEqual(question["wo"], ["Stuttgart"])
        self.assertEqual(question["umkreis"], ["30"])
        self.assertEqual(question["angebotsart"], ["34"])
        self.assertEqual(question["size"], ["5"])
        # Python stores header names as "X-api-key".
        self.assertEqual(request.get_header("X-api-key"), "jobboerse-jobsuche")

    def test_details_writes_job_number_in_base64(self, fake_urlopen):
        fake_urlopen.return_value = io.BytesIO(b'{"referenznummer": "123"}')

        answer = client.get_details("123")

        self.assertEqual(answer, {"referenznummer": "123"})
        request = fake_urlopen.call_args.args[0]
        self.assertEqual(request.full_url, client.DETAILS_URL + "/MTIz")


if __name__ == "__main__":
    unittest.main()

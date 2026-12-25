import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from backend.find_jobs import find_jobs, main


def fake_search_answer(count):
    return {
        "ergebnisliste": [
            {
                "referenznummer": f"number-{i}",
                "stellenangebotsTitel": f"Title {i}",
                "firma": "Beispiel GmbH",
                "stellenlokationen": [{"adresse": {"ort": "Stuttgart"}}],
                "datumErsteVeroeffentlichung": "2026-12-15",
            }
            for i in range(count)
        ]
    }


class FindJobsTest(unittest.TestCase):
    def setUp(self):
        # Replace the internet and the waiting with fakes for every test.
        self.search = self.fake("backend.find_jobs.search_jobs")
        self.details = self.fake("backend.find_jobs.get_details")
        self.sleep = self.fake("backend.find_jobs.time.sleep")
        self.details.return_value = {"stellenangebotsBeschreibung": "Text"}

    def fake(self, name):
        patcher = patch(name)
        self.addCleanup(patcher.stop)
        return patcher.start()

    def run_and_read(self):
        output = io.StringIO()
        with redirect_stdout(output):
            find_jobs("Werkstudent", "Stuttgart", 30)
        return output.getvalue()

    def test_prints_job_and_only_300_characters(self):
        self.search.return_value = fake_search_answer(1)
        self.details.return_value = {"stellenangebotsBeschreibung": "#" * 400}

        text = self.run_and_read()

        for expected in ["Title 0", "Beispiel GmbH", "Stuttgart", "2026-12-15"]:
            self.assertIn(expected, text)
        self.assertEqual(text.count("#"), 300)

    def test_gets_at_most_5_jobs_and_waits_each_time(self):
        self.search.return_value = fake_search_answer(8)

        self.run_and_read()

        self.assertEqual(self.details.call_count, 5)
        self.assertEqual(self.sleep.call_count, 5)
        self.sleep.assert_called_with(1)

    def test_one_failing_job_does_not_stop_the_others(self):
        self.search.return_value = fake_search_answer(3)
        good = {"stellenangebotsBeschreibung": "Text"}
        self.details.side_effect = [good, OSError("no connection"), good]

        text = self.run_and_read()

        self.assertIn("Title 0", text)
        self.assertIn("Could not get job number-1 - no connection", text)
        self.assertIn("Title 2", text)

    def test_failing_search_shows_the_error_and_stops(self):
        self.search.side_effect = OSError("no connection")

        with patch("sys.argv", ["find_jobs", "Werkstudent", "Stuttgart", "30"]):
            with self.assertRaises(SystemExit) as stopped:
                main()

        self.assertIn("The search failed: no connection", str(stopped.exception))
        self.details.assert_not_called()


if __name__ == "__main__":
    unittest.main()

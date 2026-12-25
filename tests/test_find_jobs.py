import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from backend.find_jobs import find_jobs, main


EMPTY = {"ergebnisliste": []}


def fake_search_answer(count, name="number"):
    return {
        "ergebnisliste": [
            {
                "referenznummer": f"{name}-{i}",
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

    # side_effect gives one fake answer per call: first group 1, then group 34.

    def test_prints_job_and_only_300_characters(self):
        self.search.side_effect = [EMPTY, fake_search_answer(1)]
        self.details.return_value = {"stellenangebotsBeschreibung": "#" * 400}

        text = self.run_and_read()

        for expected in [
            "Title 0",
            "Beispiel GmbH",
            "Stuttgart",
            "2026-12-15",
            "34 (internship, thesis, student job)",
            "number-0",
        ]:
            self.assertIn(expected, text)
        self.assertEqual(text.count("#"), 300)

    def test_searches_both_groups_with_at_most_5_jobs_each(self):
        self.search.side_effect = [
            fake_search_answer(8, "a"),
            fake_search_answer(8, "b"),
        ]

        self.run_and_read()

        groups = [call.args[3] for call in self.search.call_args_list]
        self.assertEqual(groups, [1, 34])
        self.assertEqual(self.details.call_count, 10)
        # 12 requests (2 searches + 10 jobs) have 11 waits between them.
        self.assertEqual(self.sleep.call_count, 11)
        self.sleep.assert_called_with(1)

    def test_job_in_both_groups_is_shown_once(self):
        self.search.side_effect = [fake_search_answer(1), fake_search_answer(2)]

        text = self.run_and_read()

        self.assertIn("Jobs found: 2", text)
        self.assertEqual(text.count("number-0"), 1)
        self.assertEqual(self.details.call_count, 2)

    def test_jobs_without_number_are_not_duplicates(self):
        answer = {
            "ergebnisliste": [
                {"stellenangebotsTitel": "First"},
                {"stellenangebotsTitel": "Second"},
            ]
        }
        self.search.side_effect = [answer, EMPTY]

        text = self.run_and_read()

        self.assertIn("First - the job has no number", text)
        self.assertIn("Second - the job has no number", text)
        self.details.assert_not_called()

    def test_one_failing_group_does_not_stop_the_other(self):
        good = fake_search_answer(1)
        error = OSError("no connection")
        for answers, failed_group in [([error, good], 1), ([good, error], 34)]:
            with self.subTest(failed_group=failed_group):
                self.search.side_effect = answers

                text = self.run_and_read()

                self.assertIn(
                    f"Could not search group {failed_group} - no connection", text
                )
                self.assertIn("Title 0", text)

    def test_one_failing_job_does_not_stop_the_others(self):
        self.search.side_effect = [fake_search_answer(3), EMPTY]
        good = {"stellenangebotsBeschreibung": "Text"}
        self.details.side_effect = [good, OSError("no connection"), good]

        text = self.run_and_read()

        self.assertIn("Title 0", text)
        self.assertIn("Could not get job number-1 - Title 1 - no connection", text)
        self.assertIn("Title 2", text)

    def test_both_groups_failing_stops_the_command(self):
        self.search.side_effect = OSError("no connection")
        output = io.StringIO()

        with patch("sys.argv", ["find_jobs", "Werkstudent", "Stuttgart", "30"]):
            with redirect_stdout(output), self.assertRaises(SystemExit) as stopped:
                main()

        self.assertIn("no connection", output.getvalue())
        self.assertIn("The search failed", str(stopped.exception))
        self.details.assert_not_called()


if __name__ == "__main__":
    unittest.main()

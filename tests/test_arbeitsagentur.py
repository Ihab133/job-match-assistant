import json
import unittest
from pathlib import Path

from backend.sources.arbeitsagentur import parse_jobs

SAMPLE = Path(__file__).parent / "fixtures" / "search_sample.json"


class ParseJobsTest(unittest.TestCase):
    def test_sample_becomes_clean_jobs(self):
        data = json.loads(SAMPLE.read_text(encoding="utf-8"))

        jobs = parse_jobs(data)

        self.assertEqual(len(jobs), 2)
        self.assertEqual(
            jobs[1],
            {
                "job_number": "10000-1234567890-S",
                "title": "Werkstudent (m/w/d) Softwareentwicklung",
                "company": "Beispiel GmbH",
                "city": "Stuttgart",
                "published": "2026-12-15",
            },
        )

    def test_no_results_gives_empty_list(self):
        self.assertEqual(parse_jobs({}), [])

    def test_missing_values_become_none(self):
        jobs = parse_jobs({"ergebnisliste": [{"referenznummer": "123"}]})

        self.assertEqual(jobs[0]["job_number"], "123")
        self.assertIsNone(jobs[0]["company"])
        self.assertIsNone(jobs[0]["city"])


if __name__ == "__main__":
    unittest.main()

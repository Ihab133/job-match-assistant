import json
import unittest
from pathlib import Path

from backend.sources.arbeitsagentur import parse_details, parse_jobs

FIXTURES = Path(__file__).parent / "fixtures"
SAMPLE = FIXTURES / "search_sample.json"
DETAILS_SAMPLE = FIXTURES / "details_sample.json"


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


class ParseDetailsTest(unittest.TestCase):
    def test_sample_becomes_clean_details(self):
        data = json.loads(DETAILS_SAMPLE.read_text(encoding="utf-8"))

        details = parse_details(data)

        self.assertEqual(details["job_number"], "10000-1234567890-S")
        self.assertEqual(details["title"], "Werkstudent (m/w/d) Softwareentwicklung")
        self.assertTrue(
            details["description"].startswith(
                "Job Title: Werkstudent (m/w/d) Softwareentwicklung\n\n"
                "Job Description:\n"
            )
        )
        self.assertTrue(
            details["description"].endswith("Wir freuen uns auf Ihre Bewerbung!")
        )
        self.assertNotIn("\\n", details["description"])

    def test_missing_description_becomes_none(self):
        details = parse_details({"referenznummer": "123"})

        self.assertEqual(
            details, {"job_number": "123", "title": None, "description": None}
        )


if __name__ == "__main__":
    unittest.main()

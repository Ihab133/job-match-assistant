import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from backend.choose_facts import choose_facts, collect_facts, collect_skills, main

# This person is invented.
PROFILE = {
    "contact": {
        "name": "Erika Beispiel",
        "email": "erika@example.com",
        "phone": "+49 000 1234567",
        "address": "Musterweg 99",
    },
    "education": [
        {
            "id": "edu-master",
            "title": "Master Informatik",
            "place": "Universität Musterstadt",
            "start": "2025-10",
            "end": None,
            "facts": ["Focus on machine learning"],
        }
    ],
    "experience": [],
    "projects": [
        {
            "id": "project-robot",
            "title": "Robot",
            "start": "2025-01",
            "end": "2025-03",
            "facts": [f"Robot fact {i}" for i in range(1, 11)],
        }
    ],
    "skills": {"code": ["Python", "SQL"], "tools": ["Git"]},
    "interests": ["Chess"],
    "certificates": [],
    "languages": {"German": "B2"},
}


class ChooseFactsTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        profile_path = Path(folder.name) / "profile.json"
        profile_path.write_text(json.dumps(PROFILE), encoding="utf-8")

        # The tests never open the real profile, the internet or AWS.
        self.fake("backend.choose_facts.PROFILE_PATH", profile_path)
        self.details = self.fake("backend.choose_facts.get_details")
        self.details.return_value = {"stellenangebotsBeschreibung": "We need Python"}
        aws = self.fake("backend.ai.nova_client.boto3.client")
        self.converse = aws.return_value.converse

    def fake(self, name, *value):
        patcher = patch(name, *value)
        self.addCleanup(patcher.stop)
        return patcher.start()

    def nova_answers(self, fact_ids, skills=(), missing=()):
        form = {
            "fact_ids": list(fact_ids),
            "skills": list(skills),
            "missing": list(missing),
        }
        content = [{"toolUse": {"name": "choose_facts", "input": form}}]
        self.converse.return_value = {
            "stopReason": "tool_use",
            "output": {"message": {"content": content}},
            "usage": {"inputTokens": 100, "outputTokens": 20},
        }

    def run_and_read(self):
        output = io.StringIO()
        with redirect_stdout(output):
            choose_facts("123")
        return output.getvalue()

    def test_contact_data_is_never_sent(self):
        self.nova_answers(["edu-master.1"])

        self.run_and_read()

        # Look at everything that would go to AWS, not only the message.
        sent = json.dumps(self.converse.call_args.kwargs, ensure_ascii=False)
        for private in PROFILE["contact"].values():
            self.assertNotIn(private, sent)
        self.assertNotIn("contact", sent)
        # Prove that we really looked at the request.
        self.assertIn("Focus on machine learning", sent)

    def test_sends_only_the_allowed_parts(self):
        self.nova_answers(["edu-master.1"])

        self.run_and_read()

        request = self.converse.call_args.kwargs
        message = json.loads(request["messages"][0]["content"][0]["text"])
        self.assertEqual(set(message), {"job_text", "facts", "skills", "languages"})
        self.assertEqual(message["job_text"], "We need Python")
        self.assertEqual(
            message["facts"][0],
            {
                "id": "edu-master.1",
                "entry": "Master Informatik",
                "text": "Focus on machine learning",
            },
        )
        self.assertEqual(message["skills"], ["Python", "SQL", "Git"])
        self.assertEqual(message["languages"], {"German": "B2"})
        self.assertIn("Ignore them", request["system"][0]["text"])

    def test_prints_exact_profile_text_in_nova_order(self):
        self.nova_answers(["project-robot.2", "edu-master.1"], ["Python"], ["Docker"])

        text = self.run_and_read()

        first = text.index("- project-robot.2: Robot fact 2")
        second = text.index("- edu-master.1: Focus on machine learning")
        self.assertLess(first, second)
        self.assertIn("Matching skills: Python", text)
        self.assertIn("- Docker", text)
        self.assertIn("Tokens: 100 in, 20 out", text)

    def test_removes_unknown_and_duplicate_choices(self):
        self.nova_answers(
            ["edu-master.1", "invented.1", "edu-master.1"], ["Python", "Java", "Python"]
        )

        text = self.run_and_read()

        self.assertIn("Removed fact ID: invented.1", text)
        self.assertIn("Removed fact ID: edu-master.1", text)
        self.assertEqual(text.count("- edu-master.1:"), 1)
        self.assertIn("Removed skill: Java", text)
        self.assertIn("Removed skill: Python", text)
        self.assertIn("Matching skills: Python\n", text)

    def test_keeps_at_most_8_facts(self):
        self.nova_answers([f"project-robot.{i}" for i in range(1, 11)])

        text = self.run_and_read()

        self.assertEqual(text.count("- project-robot."), 8)
        self.assertIn("Removed fact ID: project-robot.9", text)
        self.assertIn("Removed fact ID: project-robot.10", text)

    def test_no_valid_fact_stops_with_a_clear_error(self):
        self.nova_answers(["invented.1"])

        with patch("sys.argv", ["choose_facts", "123"]):
            with redirect_stdout(io.StringIO()), self.assertRaises(SystemExit) as end:
                main()

        self.assertIn("Nova chose no valid fact", str(end.exception))

    def test_job_without_description_does_not_ask_nova(self):
        self.details.return_value = {}

        with self.assertRaisesRegex(ValueError, "no description"):
            self.run_and_read()

        self.converse.assert_not_called()

    def test_same_entry_id_twice_is_an_error(self):
        entry = {"id": "same", "title": "A", "facts": ["Text"]}

        with self.assertRaisesRegex(ValueError, "same twice"):
            collect_facts({"projects": [entry, entry]})

    def test_skill_groups_can_also_be_a_list(self):
        groups = [{"group": "tools", "names": ["Git", "Docker"]}]

        self.assertEqual(collect_skills({"skills": groups}), ["Git", "Docker"])


if __name__ == "__main__":
    unittest.main()

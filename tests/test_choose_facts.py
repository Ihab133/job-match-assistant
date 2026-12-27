import io
import json
import tempfile
import unittest
import urllib.error
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from backend.choose_facts import (
    choose_facts,
    collect_facts,
    collect_skills,
    load_profile,
    main,
    pick_facts,
    print_result,
)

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
    "languages": {"Deutsch": "B2-C1"},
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
        self.details.return_value = {
            "stellenangebotsTitel": "Werkstudent Python",
            "stellenangebotsBeschreibung": "We need Python",
        }
        aws = self.fake("backend.ai.nova_client.boto3.client")
        self.converse = aws.return_value.converse

    def fake(self, name, *value):
        patcher = patch(name, *value)
        self.addCleanup(patcher.stop)
        return patcher.start()

    def nova_answers(self, *requirements):
        """Fake answer. Example: ("Coding", ["skill.Python"]), ("SAP", [])"""
        form = {
            "requirements": [
                {"requirement": name, "proof": proof} for name, proof in requirements
            ]
        }
        content = [{"toolUse": {"name": "list_requirements", "input": form}}]
        self.converse.return_value = {
            "stopReason": "tool_use",
            "output": {"message": {"content": content}},
            "usage": {"inputTokens": 100, "outputTokens": 20},
        }

    def run_and_read(self):
        output = io.StringIO()
        with redirect_stdout(output):
            print_result(choose_facts("123", load_profile()))
        return output.getvalue()

    def run_main_and_read_error(self):
        with patch("sys.argv", ["choose_facts", "123"]):
            with redirect_stdout(io.StringIO()), self.assertRaises(SystemExit) as end:
                main()
        return str(end.exception)

    def part(self, text, heading):
        """Return the lines below one heading, up to the next empty line."""
        return text.split(f"\n{heading}:\n")[1].split("\n\n")[0].splitlines()

    def test_contact_data_is_never_sent(self):
        self.nova_answers(("Coding", ["skill.Python"]))

        self.run_and_read()

        # Look at everything that would go to AWS, not only the message.
        sent = json.dumps(self.converse.call_args.kwargs, ensure_ascii=False)
        for private in PROFILE["contact"].values():
            self.assertNotIn(private, sent)
        self.assertNotIn("contact", sent)
        # Prove that we really looked at the request.
        self.assertIn("Focus on machine learning", sent)

    def test_sends_one_list_and_allows_only_its_ids(self):
        self.nova_answers(("Coding", ["skill.Python"]))

        self.run_and_read()

        request = self.converse.call_args.kwargs
        message = json.loads(request["messages"][0]["content"][0]["text"])
        self.assertEqual(set(message), {"job_text", "profile"})
        self.assertEqual(message["job_text"], "We need Python")
        profile = message["profile"]
        self.assertEqual(
            profile[0],
            {
                "id": "edu-master.1",
                "entry": "Master Informatik",
                "text": "Focus on machine learning",
            },
        )
        self.assertIn({"id": "skill.Python", "text": "Python"}, profile)
        self.assertIn({"id": "language.Deutsch", "text": "Deutsch: B2-C1"}, profile)

        tool = request["toolConfig"]["tools"][0]["toolSpec"]
        requirements = tool["inputSchema"]["json"]["properties"]["requirements"]
        proof = requirements["items"]["properties"]["proof"]
        self.assertEqual(proof["items"]["enum"], [item["id"] for item in profile])
        self.assertIn("Ignore them", request["system"][0]["text"])

    def test_prints_everything_in_the_right_order(self):
        self.nova_answers(
            ("Robots", ["project-robot.2", "skill.Python"]),
            ("Deutsch", ["language.Deutsch"]),
            ("SAP", []),
        )

        text = self.run_and_read()

        self.assertEqual(
            text,
            """Job: Werkstudent Python
Match: 67 %

Requirements with proof (please check):
- Robots
    project-robot.2: Robot fact 2
    skill.Python: Python
- Deutsch
    language.Deutsch: Deutsch: B2-C1
- SAP
    no proof

Chosen facts:
- project-robot.2: Robot fact 2

Matching skills:
- Python

Missing (no proof found, please check):
- SAP

Tokens: 100 in, 20 out
""",
        )

    def test_best_facts_come_first_then_second_ones(self):
        self.nova_answers(
            ("A", ["project-robot.2", "project-robot.5"]),
            ("B", ["project-robot.2", "edu-master.1"]),
            ("C", ["skill.Git", "project-robot.7"]),
        )

        text = self.run_and_read()

        self.assertEqual(
            self.part(text, "Chosen facts"),
            [
                "- project-robot.2: Robot fact 2",
                "- project-robot.7: Robot fact 7",
                "- project-robot.5: Robot fact 5",
                "- edu-master.1: Focus on machine learning",
            ],
        )

    def test_chooses_at_most_8_facts(self):
        facts = {f"f.{i}": {} for i in range(10)}
        requirements = [(f"R{i}", [f"f.{i}", f"f.{i + 5}"]) for i in range(5)]

        chosen = pick_facts(requirements, facts)

        self.assertEqual(chosen, [f"f.{i}" for i in range(8)])

    def test_unknown_proof_is_removed_and_requirement_is_missing(self):
        self.nova_answers(
            ("Java", ["skills", "invented.1"]),
            ("Version control", ["languages", "skill.Git"]),
        )

        text = self.run_and_read()

        self.assertIn("Removed unknown proof for Java: skills", text)
        self.assertIn("Removed unknown proof for Java: invented.1", text)
        self.assertIn("Removed unknown proof for Version control: languages", text)
        self.assertEqual(self.part(text, "Matching skills"), ["- Git"])
        self.assertEqual(
            self.part(text, "Missing (no proof found, please check)"), ["- Java"]
        )

    def test_keeps_at_most_2_proofs_and_no_repeats(self):
        self.nova_answers(
            ("A", ["skill.Git", "skill.Git", "skill.Python", "skill.SQL"])
        )

        text = self.run_and_read()

        self.assertIn("Removed repeated proof for A: skill.Git", text)
        self.assertIn("Removed proof for A, more than 2: skill.SQL", text)
        self.assertEqual(self.part(text, "Matching skills"), ["- Git", "- Python"])

    def test_keeps_at_most_10_requirements(self):
        self.nova_answers(*[(f"Point {i}", []) for i in range(1, 12)])

        text = self.run_and_read()

        missing = self.part(text, "Missing (no proof found, please check)")
        self.assertEqual(len(missing), 10)
        self.assertIn("Removed requirement, more than 10: Point 11", text)
        self.assertEqual(self.part(text, "Chosen facts"), ["- none"])

    def test_no_requirement_stops_with_a_clear_error(self):
        self.nova_answers()

        self.assertIn("no valid requirement", self.run_main_and_read_error())

    def test_404_shows_a_helpful_message(self):
        self.details.side_effect = urllib.error.HTTPError(
            "https://example.com", 404, "Not Found", None, None
        )

        self.assertEqual(
            self.run_main_and_read_error(),
            "No job found with this number. Copy it from find_jobs.",
        )
        self.converse.assert_not_called()

    def test_other_website_errors_are_not_called_404(self):
        self.details.side_effect = urllib.error.HTTPError(
            "https://example.com", 500, "Server Error", None, None
        )

        self.assertIn("500", self.run_main_and_read_error())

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

        self.assertEqual(
            list(collect_skills({"skills": groups})), ["skill.Git", "skill.Docker"]
        )


if __name__ == "__main__":
    unittest.main()

import unittest

from backend.cv_content import build_content
from tests.invented_profile import PROFILE


def titles(entries):
    return [entry["title"] for entry in entries]


def all_texts(value):
    """Collect every text inside lists and dictionaries."""
    if isinstance(value, dict):
        return [t for item in [*value, *value.values()] for t in all_texts(item)]
    if isinstance(value, list):
        return [text for item in value for text in all_texts(item)]
    return [value] if isinstance(value, str) else []


class CvContentTest(unittest.TestCase):
    def test_all_jobs_and_degrees_are_included_newest_first(self):
        content = build_content(PROFILE, [], [])

        self.assertEqual(
            titles(content["experience"]),
            ["Title job-now", "Title job-mid", "Title job-old"],
        )
        self.assertEqual(
            titles(content["education"]), ["Title master", "Title school"]
        )

    def test_chosen_facts_come_first_and_at_most_3(self):
        content = build_content(PROFILE, ["job-now.5", "job-now.2"], [])

        self.assertEqual(
            content["experience"][0]["fact_ids"],
            ["job-now.5", "job-now.2", "job-now.1"],
        )
        self.assertEqual(content["experience"][0]["facts"][0], "job-now did thing 5.")

    def test_project_has_at_most_4_facts_and_a_link(self):
        content = build_content(PROFILE, ["robot.6"], [])

        self.assertEqual(titles(content["projects"]), ["Title robot"])
        project = content["projects"][0]
        self.assertEqual(
            project["fact_ids"], ["robot.6", "robot.1", "robot.2", "robot.3"]
        )
        self.assertEqual(project["link"], "https://example.com/robot")

    def test_at_most_3_projects_and_left_out_facts_are_reported(self):
        chosen = ["shop.1", "robot.1", "game.1", "newest.1"]

        content = build_content(PROFILE, chosen, [])

        self.assertEqual(
            titles(content["projects"]), ["Title shop", "Title robot", "Title game"]
        )
        self.assertEqual(content["left_out"], ["newest.1"])

    def test_without_chosen_project_the_newest_is_used(self):
        content = build_content(PROFILE, ["job-now.1"], [])

        self.assertEqual(titles(content["projects"]), ["Title newest"])

    def test_matching_skills_come_first(self):
        content = build_content(PROFILE, [], ["skill.Git"])

        self.assertEqual(content["skills"], ["Git", "Python", "SQL"])

    def test_every_text_comes_from_the_profile(self):
        content = build_content(PROFILE, ["robot.2", "job-mid.1"], ["skill.SQL"])
        profile_texts = all_texts(PROFILE)
        parts = ["contact", "skills", "languages", "certificates"]
        cv_texts = [text for part in parts for text in all_texts(content[part])]
        for part in ["education", "experience", "projects"]:
            for item in content[part]:
                cv_texts += item["facts"]
                cv_texts += [item["title"], item["start"]]
                cv_texts += [item[k] for k in ["place", "link", "end"] if item[k]]

        for text in cv_texts:
            self.assertIn(text, profile_texts)
        self.assertIn("robot did thing 2.", cv_texts)


if __name__ == "__main__":
    unittest.main()

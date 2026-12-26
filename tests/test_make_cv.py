import copy
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from pypdf import PdfReader

from backend.cv_content import build_content
from backend.cv_pdf import format_period, make_pdf
from backend.make_cv import file_name, make_cv
from tests.invented_profile import PROFILE


def read_pdf(pdf):
    """Return the text of the PDF in one line, without line breaks."""
    pages = PdfReader(io.BytesIO(pdf)).pages
    return " ".join(" ".join(page.extract_text() for page in pages).split())


class PdfTest(unittest.TestCase):
    def test_pdf_has_real_text_and_special_characters(self):
        pdf = make_pdf(build_content(PROFILE, ["robot.1"], []))

        text = read_pdf(pdf)

        for expected in [
            "Jörg Müßig",
            "Universität Ö | 10/2024 – present",
            "Schule Ä | 2016 – 2019",
            "Alt & Söhne <GmbH> | 01/2020 – 02/2021",
            "https://example.com/robot",
            "robot did thing 1.",
            "Deutsch: C1, Englisch: B2",
            "Certificate A",
        ]:
            self.assertIn(expected, text)

    def test_page_is_a4(self):
        pdf = make_pdf(build_content(PROFILE, [], []))

        page = PdfReader(io.BytesIO(pdf)).pages[0]

        self.assertAlmostEqual(float(page.mediabox.width), 595.28, places=1)
        self.assertAlmostEqual(float(page.mediabox.height), 841.89, places=1)

    def test_dates(self):
        self.assertEqual(
            format_period({"start": "2024-05", "end": "2024-11"}), "05/2024 – 11/2024"
        )
        self.assertEqual(
            format_period({"start": "2024-05", "end": None}), "05/2024 – present"
        )

    def test_more_than_two_pages_is_an_error(self):
        profile = copy.deepcopy(PROFILE)
        profile["certificates"] = ["Very long certificate name"] * 600

        with self.assertRaisesRegex(ValueError, "2 is the limit"):
            make_pdf(build_content(profile, [], []))

    def test_character_the_font_cannot_show_is_an_error(self):
        profile = copy.deepcopy(PROFILE)
        profile["certificates"] = ["Rocket 🚀"]

        with self.assertRaisesRegex(ValueError, "cannot show"):
            make_pdf(build_content(profile, [], []))


class MakeCvTest(unittest.TestCase):
    def test_saves_the_pdf_and_prints_path_and_missing(self):
        result = {
            "title": "Werkstudent Python",
            "facts": ["robot.1"],
            "skills": ["skill.Python"],
            "missing": ["SAP"],
        }
        output = io.StringIO()
        with tempfile.TemporaryDirectory() as folder:
            cv_folder = Path(folder) / "cv"
            with (
                patch("backend.make_cv.CV_FOLDER", cv_folder),
                patch("backend.make_cv.load_profile", return_value=PROFILE),
                patch("backend.make_cv.choose_facts", return_value=result),
                redirect_stdout(output),
            ):
                make_cv("123/4-S")

            path = cv_folder / "CV_123_4-S.pdf"
            self.assertIn("robot did thing 1.", read_pdf(path.read_bytes()))
        self.assertIn(str(path), output.getvalue())
        self.assertIn("- SAP", output.getvalue())

    def test_file_name_is_safe(self):
        self.assertEqual(file_name("../a b/ü"), "CV____a_b__.pdf")


if __name__ == "__main__":
    unittest.main()

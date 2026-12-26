"""Make a CV as a PDF for one job.

Example:
python -m backend.make_cv 10000-1234567890-S
"""

import argparse
import re
from pathlib import Path

from backend.choose_facts import choose_facts, load_profile, print_list
from backend.cv_content import build_content
from backend.cv_pdf import make_pdf

CV_FOLDER = Path(__file__).parent.parent / "private" / "cv"


def make_cv(job_number):
    profile = load_profile()
    result = choose_facts(job_number, profile)
    content = build_content(profile, result["facts"], result["skills"])
    pdf = make_pdf(content)

    CV_FOLDER.mkdir(parents=True, exist_ok=True)
    path = CV_FOLDER / file_name(job_number)
    path.write_bytes(pdf)

    print("Job:", result["title"])
    print("CV saved:", path)
    if content["left_out"]:
        print_list("Chosen facts without space in the CV", content["left_out"])
    print_list("Missing (no proof found, please check)", result["missing"])


def file_name(job_number):
    safe = re.sub(r"[^A-Za-z0-9_-]", "_", job_number)
    return f"CV_{safe}.pdf"


def main():
    parser = argparse.ArgumentParser(description="Make a CV for one job.")
    parser.add_argument("job_number", help="the number shown by find_jobs")
    args = parser.parse_args()

    try:
        make_cv(args.job_number)
    except Exception as error:
        raise SystemExit(f"Stopped: {type(error).__name__}: {error}")


if __name__ == "__main__":
    main()

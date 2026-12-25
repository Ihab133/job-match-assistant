"""Show real jobs with the start of their description.

Example:
python3 -m backend.find_jobs "Werkstudent Informatik" Stuttgart 30
"""

import argparse
import time

from backend.sources.arbeitsagentur import parse_details, parse_jobs
from backend.sources.arbeitsagentur_client import get_details, search_jobs

MAX_JOBS = 5
DESCRIPTION_LENGTH = 300


def find_jobs(word, city, radius):
    answer = search_jobs(word, city, radius, limit=MAX_JOBS)
    jobs = parse_jobs(answer)[:MAX_JOBS]
    print("Jobs found:", len(jobs))

    for job in jobs:
        time.sleep(1)  # Be polite: wait between requests.
        print("=" * 60)
        try:
            show_job(job)
        except Exception as error:
            print("Could not get job", job["job_number"], "-", error)


def show_job(job):
    details = parse_details(get_details(job["job_number"]))
    description = details["description"] or "No description"

    print("Title:  ", job["title"])
    print("Company:", job["company"])
    print("City:   ", job["city"])
    print("Date:   ", job["published"])
    print()
    print(description[:DESCRIPTION_LENGTH])


def main():
    parser = argparse.ArgumentParser(description="Show real jobs.")
    parser.add_argument("word", help='for example "Werkstudent Informatik"')
    parser.add_argument("city", help="for example Stuttgart")
    parser.add_argument("radius", type=int, help="distance in kilometres")
    args = parser.parse_args()

    try:
        find_jobs(args.word, args.city, args.radius)
    except Exception as error:
        raise SystemExit(f"The search failed: {error}")


if __name__ == "__main__":
    main()

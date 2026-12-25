"""Show real jobs with the start of their description.

Example:
python3 -m backend.find_jobs "Werkstudent Informatik" Stuttgart 30
"""

import argparse
import time

from backend.sources.arbeitsagentur import parse_details, parse_jobs
from backend.sources.arbeitsagentur_client import get_details, search_jobs

GROUPS = {
    1: "normal work",
    34: "internship, thesis, student job",
}
MAX_JOBS_PER_GROUP = 5
DESCRIPTION_LENGTH = 300


def find_jobs(word, city, radius):
    jobs = remove_duplicates(search_all_groups(word, city, radius))
    print("Jobs found:", len(jobs))

    for job in jobs:
        time.sleep(1)  # Be polite: wait between requests.
        print("=" * 60)
        try:
            show_job(job)
        except Exception as error:
            print("Could not get job", job["job_number"], "-", job["title"], "-", error)


def search_all_groups(word, city, radius):
    """Search every group and return all jobs in one list."""
    all_jobs = []
    failed = 0

    for position, group in enumerate(GROUPS):
        if position > 0:
            time.sleep(1)
        try:
            answer = search_jobs(word, city, radius, group, limit=MAX_JOBS_PER_GROUP)
            jobs = parse_jobs(answer)[:MAX_JOBS_PER_GROUP]
        except Exception as error:
            print("Could not search group", group, "-", error)
            failed += 1
            continue
        for job in jobs:
            job["group"] = group
            all_jobs.append(job)

    if failed == len(GROUPS):
        raise RuntimeError("no group could be searched")
    return all_jobs


def remove_duplicates(jobs):
    """Keep only the first job for each job number."""
    seen = set()
    unique_jobs = []
    for job in jobs:
        number = job["job_number"]
        if number in seen:
            continue
        if number is not None:  # Without a number we cannot compare.
            seen.add(number)
        unique_jobs.append(job)
    return unique_jobs


def show_job(job):
    if job["job_number"] is None:
        raise ValueError("the job has no number")
    details = parse_details(get_details(job["job_number"]))
    description = details["description"] or "No description"

    print("Title:  ", job["title"])
    print("Company:", job["company"])
    print("City:   ", job["city"])
    print("Date:   ", job["published"])
    print("Group:  ", job["group"], f"({GROUPS[job['group']]})")
    print("Number: ", job["job_number"])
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

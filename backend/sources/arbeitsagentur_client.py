"""Get answers from the Arbeitsagentur. Only this file uses the internet."""

import base64
import json
import urllib.parse
import urllib.request

SEARCH_URL = "https://rest.arbeitsagentur.de/jobboerse/jobsuche-service/pc/v6/jobs"
DETAILS_URL = "https://rest.arbeitsagentur.de/jobboerse/jobsuche-service/pc/v4/jobdetails"
# This key is publicly known. It is not a personal password.
HEADERS = {"X-API-Key": "jobboerse-jobsuche"}


def search_jobs(word, city, radius, group, limit=5):
    """Search one group of jobs from the last 30 days.

    The radius is in kilometres. The group is 1 (normal work)
    or 34 (internship, thesis, student job).
    """
    params = {
        "was": word,
        "wo": city,
        "umkreis": radius,
        "angebotsart": group,
        "veroeffentlichtseit": 30,
        "page": 1,
        "size": limit,
    }
    return get_json(SEARCH_URL + "?" + urllib.parse.urlencode(params))


def get_details(job_number):
    """Get the full information for one job."""
    # The website wants the job number written in base64.
    code = base64.b64encode(job_number.encode()).decode()
    return get_json(DETAILS_URL + "/" + code)


def get_json(url):
    request = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)

import base64
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

SEARCH_BASE = "https://rest.arbeitsagentur.de/jobboerse/jobsuche-service/pc/v6"
DETAIL_BASE = "https://rest.arbeitsagentur.de/jobboerse/jobsuche-service/pc/v4"
HEADERS = {"X-API-Key": "jobboerse-jobsuche"}

TESTS = [
    ("Masterarbeit", 1),
    ("Masterarbeit", 34),
    ("Abschlussarbeit", 1),
    ("Werkstudent Informatik", 1),
    ("Werkstudent Informatik", 34),
    ("Praktikum Informatik", 34),
]


def get_json(url):
    request = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def search(was, angebotsart):
    params = {
        "was": was,
        "wo": "Stuttgart",
        "umkreis": 30,
        "angebotsart": angebotsart,
        "veroeffentlichtseit": 30,
        "page": 1,
        "size": 10,
    }
    return get_json(SEARCH_BASE + "/jobs?" + urllib.parse.urlencode(params))


def details(reference):
    code = base64.b64encode(reference.encode()).decode()
    return get_json(DETAIL_BASE + "/jobdetails/" + code)


def reference_of(job):
    return job.get("referenznummer") or job.get("refnr")


def find_job_list(data):
    candidates = [
        value
        for value in data.values()
        if isinstance(value, list) and value and isinstance(value[0], dict)
    ]
    for candidate in candidates:
        if "referenznummer" in candidate[0] or "refnr" in candidate[0]:
            return candidate
    return candidates[0] if candidates else []


def main():
    os.makedirs("private", exist_ok=True)
    saved = False
    detail_done = False

    for was, art in TESTS:
        print("=" * 60)
        print("search:", was, "| angebotsart:", art)
        try:
            data = search(was, art)
        except urllib.error.HTTPError as error:
            print("HTTP error:", error.code)
            continue
        except Exception as error:
            print("error:", error)
            continue

        print("top-level keys:", list(data.keys()))
        print("single values:", {k: v for k, v in data.items() if not isinstance(v, (list, dict))})
        print("list sizes:", {k: len(v) for k, v in data.items() if isinstance(v, list)})

        jobs = find_job_list(data)
        print("jobs on this page:", len(jobs))

        if jobs and not saved:
            with open("private/sample_search.json", "w") as file:
                json.dump(data, file, ensure_ascii=False, indent=2)
            print("first job keys:", list(jobs[0].keys()))
            print("first job:", json.dumps(jobs[0], ensure_ascii=False)[:1500])
            saved = True

        for job in jobs[:5]:
            title = job.get("titel") or job.get("stellenangebotsTitel")
            print(" -", title, "|", job.get("arbeitgeber"), "|", reference_of(job))

        if jobs and not detail_done and reference_of(jobs[0]):
            time.sleep(1)
            try:
                info = details(reference_of(jobs[0]))
                with open("private/sample_details.json", "w") as file:
                    json.dump(info, file, ensure_ascii=False, indent=2)
                print("detail keys:", list(info.keys()))
                text = info.get("stellenangebotsBeschreibung") or ""
                print("description length:", len(text))
                detail_done = True
            except Exception as error:
                print("detail error:", error)

        time.sleep(1)


main()
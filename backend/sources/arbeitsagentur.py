"""Turn Arbeitsagentur answers into clean job data."""


def parse_jobs(data):
    """Return one small dictionary for each job in a search answer.

    A value that is missing in the answer becomes None. We never guess.
    """
    return [parse_job(job) for job in data.get("ergebnisliste") or []]


def parse_job(job):
    return {
        "job_number": job.get("referenznummer"),
        "title": job.get("stellenangebotsTitel"),
        "company": job.get("firma"),
        "city": first_city(job),
        "published": job.get("datumErsteVeroeffentlichung"),
    }


def first_city(job):
    """A job can have several locations. For now we keep only the first."""
    locations = job.get("stellenlokationen") or []
    if not locations:
        return None
    address = locations[0].get("adresse") or {}
    return address.get("ort")


def parse_details(data):
    """Return the job number, title and full description from a details answer."""
    description = data.get("stellenangebotsBeschreibung")
    if description is not None:
        # Some answers contain the two characters \ and n, not a real new line.
        description = description.replace("\\n", "\n")
    return {
        "job_number": data.get("referenznummer"),
        "title": data.get("stellenangebotsTitel"),
        "description": description,
    }

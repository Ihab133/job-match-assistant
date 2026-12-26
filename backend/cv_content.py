"""Decide what goes into the CV. This file does not make a PDF.

Every text is copied from the profile. Nothing is written here.
"""

from backend.choose_facts import collect_skills

MAX_FACTS_PER_ENTRY = 3
MAX_PROJECTS = 3
MAX_FACTS_PER_PROJECT = 4


def build_content(profile, chosen_facts, matching_skills):
    """chosen_facts and matching_skills are lists of IDs, best first."""
    content = {
        "contact": profile["contact"],
        "education": build_entries(
            newest_first(profile["education"]), chosen_facts, MAX_FACTS_PER_ENTRY
        ),
        "experience": build_entries(
            newest_first(profile["experience"]), chosen_facts, MAX_FACTS_PER_ENTRY
        ),
        "projects": build_entries(
            pick_projects(profile["projects"], chosen_facts),
            chosen_facts,
            MAX_FACTS_PER_PROJECT,
        ),
        "skills": sort_skills(profile, matching_skills),
        "languages": profile["languages"],
        "certificates": profile["certificates"],
    }
    content["left_out"] = find_left_out(content, chosen_facts)
    return content


def newest_first(entries):
    """An entry without an end is still running, so it comes first."""
    return sorted(
        entries,
        key=lambda entry: (entry["end"] or "9999", entry["start"]),
        reverse=True,
    )


def fact_ids_of(entry):
    return [f"{entry['id']}.{i}" for i in range(1, len(entry["facts"]) + 1)]


def pick_projects(projects, chosen_facts):
    """Take the projects with chosen facts, the best fact first."""
    picked = []
    for fact_id in chosen_facts:
        for project in projects:
            if fact_id in fact_ids_of(project) and project not in picked:
                picked.append(project)
    return picked[:MAX_PROJECTS] or newest_first(projects)[:1]


def build_entries(entries, chosen_facts, limit):
    result = []
    for entry in entries:
        texts = dict(zip(fact_ids_of(entry), entry["facts"]))
        chosen = [fact_id for fact_id in chosen_facts if fact_id in texts]
        others = [fact_id for fact_id in texts if fact_id not in chosen]
        fact_ids = (chosen + others)[:limit]
        result.append(
            {
                "title": entry["title"],
                "place": entry.get("place"),
                "link": entry.get("link"),
                "start": entry["start"],
                "end": entry["end"],
                "fact_ids": fact_ids,
                "facts": [texts[fact_id] for fact_id in fact_ids],
            }
        )
    return result


def sort_skills(profile, matching_skills):
    skills = collect_skills(profile)
    others = [skill_id for skill_id in skills if skill_id not in matching_skills]
    return [skills[skill_id]["text"] for skill_id in matching_skills + others]


def find_left_out(content, chosen_facts):
    """Return the chosen facts that had no space in the CV."""
    entries = content["education"] + content["experience"] + content["projects"]
    used = [fact_id for entry in entries for fact_id in entry["fact_ids"]]
    return [fact_id for fact_id in chosen_facts if fact_id not in used]

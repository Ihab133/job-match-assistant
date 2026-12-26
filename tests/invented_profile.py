"""An invented person for the CV tests. Nothing here is real."""


def entry(entry_id, start, end, count, **more):
    facts = [f"{entry_id} did thing {i}." for i in range(1, count + 1)]
    title = f"Title {entry_id}"
    return {
        "id": entry_id, "title": title, "start": start, "end": end, "facts": facts, **more
    }


PROFILE = {
    "contact": {
        "name": "Jörg Müßig",
        "city": "Köln",
        "phone": "+49 000 1234567",
        "email": "joerg@example.com",
        "linkedin": "linkedin.com/in/example",
        "github": None,
    },
    "education": [
        entry("school", "2016", "2019", 1, place="Schule Ä"),
        entry("master", "2024-10", None, 2, place="Universität Ö"),
    ],
    "experience": [
        entry("job-old", "2020-01", "2021-02", 1, place="Alt & Söhne <GmbH>"),
        entry("job-now", "2024-05", None, 5, place="Neu AG"),
        entry("job-mid", "2022-01", "2023-12", 2, place="Mitte – Süd"),
    ],
    "projects": [
        entry("robot", "2023-01", "2023-06", 6, link="https://example.com/robot"),
        entry("newest", "2025-01", "2025-03", 2, link=None),
        entry("shop", "2022-01", "2022-06", 2, link=None),
        entry("game", "2021-01", "2021-06", 2, link=None),
    ],
    "skills": {"Code": ["Python", "SQL"], "Tools": ["Git"]},
    "interests": ["Chess"],
    "certificates": ["Certificate A"],
    "languages": {"Deutsch": "C1", "Englisch": "B2"},
}

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

from backend.choose_facts import choose_facts, load_profile
from backend.find_jobs import remove_duplicates, search_all_groups
from backend.make_cv import CV_FOLDER, file_name, make_cv
from backend.match import match_score

app = FastAPI()


@app.get("/jobs")
def get_jobs(word: str, city: str, radius: int = 30):
    jobs = search_all_groups(word, city, radius)
    return remove_duplicates(jobs)


@app.post("/jobs/{job_number}/match")
def check_match(job_number: str):
    try:
        result = choose_facts(job_number, load_profile())
    except SystemExit as error:
        raise HTTPException(404, str(error))

    items = result["items"]
    requirements = []
    for name, proof in result["requirements"]:
        texts = [items[item_id]["text"] for item_id in proof]
        requirements.append({"name": name, "proof": texts})

    return {
        "score": match_score(result["requirements"]),
        "requirements": requirements,
    }

@app.post("/jobs/{job_number}/cv")
def create_cv(job_number: str):
    try:
        make_cv(job_number)
    except SystemExit as error:
        raise HTTPException(404, str(error))
    return FileResponse(CV_FOLDER / file_name(job_number))
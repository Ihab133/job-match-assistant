from fastapi import FastAPI

from backend.find_jobs import remove_duplicates, search_all_groups

app = FastAPI()


@app.get("/jobs")
def get_jobs(word: str, city: str, radius: int = 30):
    jobs = search_all_groups(word, city, radius)
    return remove_duplicates(jobs)
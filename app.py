"""FastAPI server exposing the fresher job feed."""
from pathlib import Path
from fastapi import FastAPI
from jobfeed.feed import load, search

app = FastAPI(title="Job Feed API")
DATA_PATH = Path(__file__).resolve().parent / "data" / "jobs.json"


@app.get("/jobs")
def get_jobs(
    city: str | None = None,
    q: str | None = None,
    fresher_only: bool = True,
):
    """Return matching jobs sorted newest first."""
    return search(load(DATA_PATH), city=city, role_contains=q, fresher_only=fresher_only)

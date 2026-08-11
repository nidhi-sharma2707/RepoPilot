from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.repository import clone_repository, analyze_repository


app = FastAPI(
    title="RepoPilot",
    description="AI-powered software engineering agent",
    version="0.1.0"
)


class RepositoryRequest(BaseModel):
    repo_url: str


@app.get("/")
def home():
    return {
        "project": "RepoPilot",
        "status": "running",
        "version": "0.1.0"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


@app.post("/analyze-repository")
def analyze_repo(request: RepositoryRequest):

    try:
        repo_path = clone_repository(request.repo_url)

        analysis = analyze_repository(repo_path)

        return {
            "status": "success",
            "repository": request.repo_url,
            "analysis": analysis
        }

    except Exception as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )
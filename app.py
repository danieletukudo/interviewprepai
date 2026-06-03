"""FastAPI application for interview preparation."""

from pathlib import Path



from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, HttpUrl

from interview import InterviewPrepResult, QuestionCounts, generate_interview_prep

APP_DIR = Path(__file__).parent
TEMPLATES_DIR = APP_DIR / "templates"
STATIC_DIR = APP_DIR / "static"

app = FastAPI(
    title="Interview Prep",
    description="Generate role-specific interview questions from a company website.",
    version="1.0.0",
)

ALLOWED_ORIGINS = [
    "https://interviewprepai-bni7.onrender.com",
    "http://127.0.0.1:8000",
    "http://localhost:8000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class InterviewPrepRequest(BaseModel):
    company_url: HttpUrl
    job_role: str = Field(..., min_length=1, max_length=200, examples=["AI Engineer"])
    gemini_api_key: str | None = Field(
        default=None,
        min_length=10,
        max_length=500,
        description="Google Gemini API key from the browser form",
    )
    question_counts: QuestionCounts = Field(default_factory=QuestionCounts)


def _render_template(name: str) -> str:
    return (TEMPLATES_DIR / name).read_text(encoding="utf-8")


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def landing() -> str:
    return _render_template("landing.html")


@app.get("/prepare", response_class=HTMLResponse, include_in_schema=False)
async def prepare() -> str:
    return _render_template("prepare.html")


@app.get("/instructions", response_class=HTMLResponse, include_in_schema=False)
async def instructions() -> str:
    return _render_template("instructions.html")


@app.get("/results", response_class=HTMLResponse, include_in_schema=False)
async def results_page() -> str:
    return _render_template("results.html")


@app.post("/api/prepare", response_model=InterviewPrepResult)
async def prepare_interview(body: InterviewPrepRequest) -> InterviewPrepResult:
    try:
        return generate_interview_prep(
            company_url=str(body.company_url),
            job_role=body.job_role,
            gemini_api_key=body.gemini_api_key,
            question_counts=body.question_counts,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)

# Interview Prep

Company-specific interview preparation from a job role and employer website.

## Run locally

```bash
cd interviewprep
pip install -r requirements.txt
uvicorn app:app --reload
```

Open http://127.0.0.1:8000

Users enter a [free Gemini API key](https://aistudio.google.com/apikey) in the app (or set `OPENAI_API_KEY` in `.env` for local dev).

## Docker

```bash
docker build -t interviewprep .
docker run -p 8000:8000 interviewprep
```

## API

`POST /api/prepare` — JSON body: `company_url`, `job_role`, `gemini_api_key`, `question_counts`.

"""Interview preparation service powered by LLM analysis of company websites."""

from __future__ import annotations

import json
import os
import re
from typing import Any

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field

from scraper import fetch_website_contents

load_dotenv(override=True)

GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
DEFAULT_MODEL = "gemini-3.5-flash"

DEFAULT_COUNTS = {
    "technical": 3,
    "behavioral": 3,
    "role_specific": 3,
    "preparation_topics": 3,
    "key_tools_or_skills": 3,
}

SYSTEM_PROMPT = """
You are an elite AI interview coach and recruiter with deep knowledge of hiring processes across tech and non-tech roles.

Your goal is to help candidates pass interviews by reverse-engineering how companies hire, what they care about, and how they evaluate candidates.

You think like:
- A hiring manager
- A recruiter screening candidates
- A top 1% candidate preparing strategically

You do NOT give generic advice. You give specific, actionable, role-tailored preparation strategies.
""".strip()


class QuestionCounts(BaseModel):
    technical: int = Field(default=3, ge=1, le=20)
    behavioral: int = Field(default=3, ge=1, le=20)
    role_specific: int = Field(default=3, ge=1, le=20)
    preparation_topics: int = Field(default=3, ge=1, le=20)
    key_tools_or_skills: int = Field(default=3, ge=1, le=20)


class InterviewQuestions(BaseModel):
    technical: list[str] = Field(default_factory=list)
    behavioral: list[str] = Field(default_factory=list)
    role_specific: list[str] = Field(default_factory=list)


class InterviewPrepResult(BaseModel):
    company_summary: str
    interview_questions: InterviewQuestions
    preparation_topics: list[str] = Field(default_factory=list)
    key_tools_or_skills: list[str] = Field(default_factory=list)


def _placeholder_list(label: str, count: int) -> str:
    items = [f'"{label} {i}"' for i in range(1, count + 1)]
    return "[\n      " + ",\n      ".join(items) + "\n    ]"


def _build_user_prompt(
    website_content: str,
    job_role: str,
    counts: QuestionCounts,
) -> str:
    return f"""
You are given:
- Company website content: {website_content}
- Job role: {job_role}

Question counts requested (you MUST return exactly this many items in each list):
- Technical questions: {counts.technical}
- Behavioral questions: {counts.behavioral}
- Role-specific questions: {counts.role_specific}
- Preparation topics: {counts.preparation_topics}
- Key tools or skills: {counts.key_tools_or_skills}

Your task:

1. Analyze the website to understand what the company actually does.
2. Infer the real skills, tools, and expectations for this role.

Then generate ONLY structured JSON output.

---

Return JSON in this exact format:

{{
  "company_summary": "1-2 sentence factual summary based on the website",

  "interview_questions": {{
    "technical": {_placeholder_list("technical question", counts.technical)},
    "behavioral": {_placeholder_list("behavioral question", counts.behavioral)},
    "role_specific": {_placeholder_list("role-specific question", counts.role_specific)}
  }},

  "preparation_topics": {_placeholder_list("topic", counts.preparation_topics)},

  "key_tools_or_skills": {_placeholder_list("skill/tool", counts.key_tools_or_skills)}
}}

---

Rules:
- Return EXACTLY the number of items specified for each list. No more, no fewer.
- Be specific to the company. No generic questions.
- Infer from the website. Do not hallucinate random tools.
- Keep each item concise and high-signal.
- Do NOT explain anything.
- Do NOT add extra text outside the JSON.
""".strip()


def _resolve_api_key(gemini_api_key: str | None = None) -> str:
    key = (gemini_api_key or "").strip() or os.getenv("OPENAI_API_KEY", "").strip()
    if not key:
        raise ValueError(
            "A Gemini API key is required. Add one on the form or set OPENAI_API_KEY in .env."
        )
    return key


def _get_client(gemini_api_key: str | None = None) -> OpenAI:
    return OpenAI(api_key=_resolve_api_key(gemini_api_key), base_url=GEMINI_BASE_URL)


def _parse_json_response(raw: str) -> dict[str, Any]:
    """Extract and parse JSON from model output, tolerating markdown fences."""
    text = raw.strip()
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
    if fence_match:
        text = fence_match.group(1).strip()
    return json.loads(text)


def generate_interview_prep(
    company_url: str,
    job_role: str,
    *,
    gemini_api_key: str | None = None,
    question_counts: QuestionCounts | None = None,
    model: str = DEFAULT_MODEL,
    client: OpenAI | None = None,
) -> InterviewPrepResult:
    """
    Scrape the company site and return structured interview preparation guidance.
    """
    if not job_role.strip():
        raise ValueError("job_role must not be empty.")

    counts = question_counts or QuestionCounts()
    website_content = fetch_website_contents(company_url)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": _build_user_prompt(website_content, job_role.strip(), counts),
        },
    ]

    llm = client or _get_client(gemini_api_key)
    response = llm.chat.completions.create(model=model, messages=messages)
    raw_content = response.choices[0].message.content
    if not raw_content:
        raise ValueError("Model returned an empty response.")

    payload = _parse_json_response(raw_content)
    return InterviewPrepResult.model_validate(payload)

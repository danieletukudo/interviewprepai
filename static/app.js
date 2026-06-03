const STORAGE_KEY = "interviewprep_request";

export const DEFAULT_COUNTS = {
  technical: 3,
  behavioral: 3,
  role_specific: 3,
  preparation_topics: 3,
  key_tools_or_skills: 3,
};

export function saveRequest(companyUrl, jobRole, geminiApiKey, questionCounts) {
  sessionStorage.setItem(
    STORAGE_KEY,
    JSON.stringify({
      company_url: companyUrl,
      job_role: jobRole,
      gemini_api_key: geminiApiKey,
      question_counts: { ...DEFAULT_COUNTS, ...questionCounts },
    }),
  );
}

export function loadRequest() {
  const raw = sessionStorage.getItem(STORAGE_KEY);
  if (!raw) return null;
  try {
    const data = JSON.parse(raw);
    if (data) {
      data.question_counts = { ...DEFAULT_COUNTS, ...data.question_counts };
    }
    return data;
  } catch {
    return null;
  }
}

export function clearRequest() {
  sessionStorage.removeItem(STORAGE_KEY);
}

export function parseApiError(data) {
  const detail = data?.detail;
  if (Array.isArray(detail)) {
    return detail.map((d) => d.msg).join(", ");
  }
  if (typeof detail === "string") return detail;
  return "Something went wrong. Please try again.";
}

export function readCountsFromForm(form) {
  return {
    technical: clampCount(form.technical_count?.value),
    behavioral: clampCount(form.behavioral_count?.value),
    role_specific: clampCount(form.role_specific_count?.value),
    preparation_topics: clampCount(form.preparation_topics_count?.value),
    key_tools_or_skills: clampCount(form.key_skills_count?.value),
  };
}

function clampCount(value) {
  const n = parseInt(value, 10);
  if (Number.isNaN(n)) return 3;
  return Math.min(20, Math.max(1, n));
}

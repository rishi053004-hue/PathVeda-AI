import io
import re
from datetime import datetime, timezone
from docx import Document
from pypdf import PdfReader
from .skill_taxonomy import SKILL_CATALOG


def extract_text_from_upload(filename: str, raw_bytes: bytes) -> str:
    ext = (filename or "").split(".")[-1].lower()
    if ext == "pdf":
        reader = PdfReader(io.BytesIO(raw_bytes))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if ext == "docx":
        doc = Document(io.BytesIO(raw_bytes))
        return "\n".join(p.text for p in doc.paragraphs)
    return raw_bytes.decode("utf-8", errors="ignore")


def analyze_resume_text(raw_text: str, file_name: str = "resume.txt") -> dict:
    text = (raw_text or "").strip()
    lower = text.lower()

    extracted_skills = []
    for entry in SKILL_CATALOG:
        candidates = [entry["name"]] + entry["aliases"]
        found = False
        for term in candidates:
            t = term.lower()
            if any(sym in t for sym in ["+", "#", "."]):
                if t in lower:
                    found = True
                    break
            else:
                if re.search(rf"\b{re.escape(t)}\b", text, flags=re.IGNORECASE):
                    found = True
                    break
        if found:
            extracted_skills.append(entry["name"])

    edu_matches = re.findall(
        r"(B\.?\s?Tech|B\.?\s?E\.?|M\.?\s?Tech|BCA|MCA|B\.?\s?Sc|Computer Science|AIML|AI\s*&\s*ML|Data Science|Information Technology)",
        text,
        flags=re.IGNORECASE,
    )
    seen_edu = []
    for m in edu_matches:
        if m not in seen_edu:
            seen_edu.append(m)
    education_detected = ", ".join(seen_edu[:3]) if seen_edu else "Not explicitly detected"

    project_matches = re.findall(
        r"\b(project|projects|internship|intern|github|deployed|built|developed|trained|accuracy|api)\b",
        lower,
    )
    experience_signals = len(project_matches)

    has_email = bool(re.search(r"[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}", text, re.IGNORECASE))
    has_links = bool(re.search(r"(github\.com|linkedin\.com|portfolio|vercel|netlify)", text, re.IGNORECASE))
    has_metrics = bool(re.search(r"(\d+%|\d+\+|\d+x|cgpa|gpa)", text, re.IGNORECASE))
    word_count = len(text.split())

    ats_score = 25
    ats_score += min(35, len(extracted_skills) * 4)
    ats_score += 8 if has_email else 0
    ats_score += 10 if has_links else 0
    ats_score += 10 if has_metrics else 0
    ats_score += min(12, experience_signals * 2)
    if word_count < 80:
        ats_score -= 10
    ats_score = max(15, min(98, ats_score))

    suggestions = []
    if len(extracted_skills) < 6:
        suggestions.append("Add a dedicated Technical Skills section listing languages, frameworks, and tools clearly.")
    if not has_links:
        suggestions.append("Include clickable GitHub and LinkedIn profile links to boost recruiter trust.")
    if not has_metrics:
        suggestions.append('Quantify your projects with metrics (e.g., "Achieved 92% accuracy", "Cut API latency by 35%").')
    if experience_signals < 4:
        suggestions.append("Highlight 2-3 substantial projects using action verbs like Built, Designed, Trained, and Deployed.")
    if word_count < 150:
        suggestions.append("Expand project bullet points with architecture details and real-world outcomes.")
    if not suggestions:
        suggestions.append("Strong ATS structure! Tailor your top 3 project bullets to match your target job description.")

    return {
        "fileName": file_name,
        "uploadedAt": datetime.now(timezone.utc).isoformat(),
        "atsScore": ats_score,
        "extractedSkills": extracted_skills,
        "educationDetected": education_detected,
        "experienceSignals": experience_signals,
        "wordCount": word_count,
        "rawPreview": text[:600],
        "suggestions": suggestions,
    }

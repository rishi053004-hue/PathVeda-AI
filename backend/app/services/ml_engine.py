from typing import Any, Dict, List
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .skill_taxonomy import normalize_skill_name


def build_student_skill_map(user_skills: List[Dict[str, Any]], resume_summary: Dict[str, Any]) -> Dict[str, int]:
    """Combines explicit student skills with resume-extracted baseline skills."""
    skill_map: Dict[str, int] = {}
    for sk in user_skills or []:
        norm = normalize_skill_name(sk.get("name", "")).lower()
        if norm:
            skill_map[norm] = max(skill_map.get(norm, 0), int(sk.get("proficiency", 3)))

    for r_skill in (resume_summary or {}).get("extractedSkills", []) or []:
        norm = normalize_skill_name(r_skill).lower()
        if norm and norm not in skill_map:
            skill_map[norm] = 2

    return skill_map


def compute_skill_gap(
    user_skills: List[Dict[str, Any]],
    resume_summary: Dict[str, Any],
    roadmap_progress: List[Dict[str, Any]],
    role_dict: Dict[str, Any],
) -> Dict[str, Any]:
    """Calculates matched, developing, and missing skills (G = R - S) plus readiness score."""
    student_skill_map = build_student_skill_map(user_skills, resume_summary)
    required = role_dict.get("requiredSkills", [])

    matched_skills = []
    developing_skills = []
    missing_skills = []

    earned_weight = 0.0
    total_weight = 0.0

    for req in required:
        norm = normalize_skill_name(req["name"]).lower()
        weight = float(req.get("weight", 2))
        target_level = int(req.get("targetLevel", 4))
        current_level = int(student_skill_map.get(norm, 0))

        total_weight += weight

        if current_level >= target_level:
            earned_weight += weight
            matched_skills.append(
                {
                    "name": req["name"],
                    "targetLevel": target_level,
                    "currentLevel": current_level,
                    "weight": int(weight),
                    "isCore": bool(req.get("isCore", True)),
                    "status": "matched",
                }
            )
        elif current_level > 0:
            ratio = current_level / max(1, target_level)
            earned_weight += weight * ratio
            developing_skills.append(
                {
                    "name": req["name"],
                    "targetLevel": target_level,
                    "currentLevel": current_level,
                    "weight": int(weight),
                    "isCore": bool(req.get("isCore", True)),
                    "status": "developing",
                }
            )
        else:
            missing_skills.append(
                {
                    "name": req["name"],
                    "targetLevel": target_level,
                    "currentLevel": 0,
                    "weight": int(weight),
                    "isCore": bool(req.get("isCore", True)),
                    "status": "missing",
                }
            )

    base_skill_readiness = (earned_weight / total_weight) * 100.0 if total_weight > 0 else 0.0

    stages = role_dict.get("roadmapStages", []) or []
    total_roadmap_steps = sum(len(st.get("steps", [])) for st in stages)

    role_id_str = str(role_dict.get("_id") or role_dict.get("id"))
    completed_count = 0
    for rp in roadmap_progress or []:
        if str(rp.get("roleId")) == role_id_str:
            completed_count = len(rp.get("completedStepIds", []))
            break

    roadmap_bonus = min(15.0, (completed_count / total_roadmap_steps) * 15.0) if total_roadmap_steps > 0 else 0.0
    readiness_score = min(100, round(base_skill_readiness * 0.9 + roadmap_bonus))

    return {
        "readinessScore": readiness_score,
        "baseSkillReadiness": round(base_skill_readiness),
        "roadmapCompletionPct": round((completed_count / total_roadmap_steps) * 100) if total_roadmap_steps > 0 else 0,
        "completedSteps": completed_count,
        "totalRoadmapSteps": total_roadmap_steps,
        "matchedSkills": matched_skills,
        "developingSkills": developing_skills,
        "missingSkills": missing_skills,
        "combinedGaps": missing_skills + developing_skills,
    }


def generate_hybrid_recommendations(
    profile_dict: Dict[str, Any],
    roles_list: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """
    Runs Scikit-learn TF-IDF Cosine Similarity combined with Weighted Skill-Proficiency Fit,
    Interest Alignment, and Academic/Aptitude Profile Compatibility.
    """
    if not roles_list:
        return []

    user_skills = profile_dict.get("skills", [])
    resume_summary = profile_dict.get("resumeSummary", {})
    roadmap_progress = profile_dict.get("roadmapProgress", [])

    student_skill_names = [normalize_skill_name(s["name"]) for s in user_skills]
    resume_skills = [normalize_skill_name(s) for s in resume_summary.get("extractedSkills", [])]

    student_text = " ".join(
        student_skill_names * 2
        + resume_skills
        + profile_dict.get("interests", [])
        + profile_dict.get("preferredDomains", [])
        + [
            profile_dict.get("branch", ""),
            profile_dict.get("careerGoals", ""),
            profile_dict.get("bio", ""),
        ]
    ).strip() or "student technology"

    corpus_docs = [
        " ".join(
            [
                r.get("title", ""),
                r.get("domain", ""),
                r.get("tagline", ""),
                r.get("description", ""),
            ]
            + [s["name"] for s in r.get("requiredSkills", [])]
            + r.get("interests", [])
            + r.get("keywords", [])
        )
        for r in roles_list
    ]

    # Scikit-learn TF-IDF + Cosine Similarity
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    tfidf_matrix = vectorizer.fit_transform([student_text] + corpus_docs)
    cos_sims = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()

    student_interests = {
        i.lower().strip()
        for i in (profile_dict.get("interests", []) + profile_dict.get("preferredDomains", []))
        if i
    }
    branch_text = f"{profile_dict.get('branch', '')} {profile_dict.get('degree', '')}".lower()
    cgpa = float(profile_dict.get("cgpa", 7.5) or 7.5)
    apt = profile_dict.get("aptitudeScores", {}) or {}
    avg_aptitude = (
        float(apt.get("analytical", 70))
        + float(apt.get("coding", 70))
        + float(apt.get("systemDesign", 60))
        + float(apt.get("communication", 75))
        + float(apt.get("mathStats", 68))
    ) / 500.0

    results = []
    for idx, role in enumerate(roles_list):
        gap = compute_skill_gap(user_skills, resume_summary, roadmap_progress, role)
        skill_match_pct = gap["baseSkillReadiness"]

        role_interests = [x.lower().strip() for x in (role.get("interests", []) + [role.get("domain", "")])]
        interest_hits = 0
        for ri in role_interests:
            if any((ri in si or si in ri) for si in student_interests):
                interest_hits += 1

        if student_interests:
            denom = max(1, min(len(role_interests), len(student_interests)))
            interest_match_pct = min(100, round((interest_hits / denom) * 100))
        else:
            interest_match_pct = 45

        tfidf_pct = min(100, round(min(1.0, float(cos_sims[idx]) * 2.3) * 100))

        domain_lower = role.get("domain", "").lower()
        academic_fit = 0.65
        if ("ai" in branch_text or "ml" in branch_text or "data" in branch_text) and (
            "ai" in domain_lower or "data" in domain_lower
        ):
            academic_fit = 0.92
        elif "cs" in branch_text or "it" in branch_text:
            academic_fit = 0.85

        cgpa_factor = min(1.0, cgpa / 9.0)
        profile_match_pct = round((academic_fit * 0.5 + avg_aptitude * 0.35 + cgpa_factor * 0.15) * 100)

        # Hybrid Score = 0.48 * Skill + 0.22 * Interest + 0.20 * TF-IDF + 0.10 * Profile
        match_score = min(
            99,
            max(
                18,
                round(
                    0.48 * skill_match_pct
                    + 0.22 * interest_match_pct
                    + 0.20 * tfidf_pct
                    + 0.10 * profile_match_pct
                ),
            ),
        )

        matched_names = [s["name"] for s in gap["matchedSkills"]]
        developing_names = [s["name"] for s in gap["developingSkills"]]
        missing_names = [s["name"] for s in gap["missingSkills"]]

        parts = []
        if matched_names:
            parts.append(f"Strong proficiency in {', '.join(matched_names[:4])}")
        elif developing_names:
            parts.append(f"Foundational overlap in {', '.join(developing_names[:3])}")
        else:
            parts.append("High growth opportunity aligned with your academic background")

        if interest_match_pct >= 60:
            parts.append(f"aligns closely with your {role['domain']} interests")
        if tfidf_pct >= 40:
            parts.append(f"strong Scikit-learn TF-IDF similarity ({tfidf_pct}%)")
        if missing_names:
            parts.append(f"key next skills to learn: {', '.join(missing_names[:3])}")

        results.append(
            {
                "careerRole": role,
                "matchScore": match_score,
                "readinessScore": gap["readinessScore"],
                "breakdown": {
                    "skillMatch": round(skill_match_pct),
                    "interestMatch": round(interest_match_pct),
                    "tfidfSimilarity": tfidf_pct,
                    "profileMatch": profile_match_pct,
                },
                "matchedSkills": matched_names,
                "missingSkills": gap["combinedGaps"],
                "explanation": "; ".join(parts) + ".",
            }
        )

    results.sort(key=lambda x: (x["matchScore"], x["readinessScore"]), reverse=True)
    return results

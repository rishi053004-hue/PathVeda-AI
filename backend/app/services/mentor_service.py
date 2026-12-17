def generate_mentor_reply(message: str, profile: dict, top_rec: dict | None, all_recs: list) -> dict:
    q = (message or "").lower()
    student_skills = [s["name"] for s in profile.get("skills", [])]
    top_role = (top_rec or {}).get("careerRole", {})
    top_title = top_role.get("title", "AI / Software Engineer")
    missing = [m["name"] for m in (top_rec or {}).get("missingSkills", [])]
    matched = (top_rec or {}).get("matchedSkills", [])

    if any(w in q for w in ["roadmap", "study plan", "week", "plan"]):
        p = missing[:3]
        return {
            "reply": (
                f"Here is a focused 4-week sprint tailored to your **{top_title}** target "
                f"(current readiness: **{(top_rec or {}).get('readinessScore', 65)}%**):\n\n"
                f"• **Week 1 — Core Foundations**: "
                + (
                    f"Master fundamentals of **{p[0]}** (10–12 hrs) and build a mini CLI/notebook demo."
                    if len(p) > 0
                    else f"Strengthen your core stack ({matched[0] if matched else 'Python'}) with clean modular patterns."
                )
                + "\n• **Week 2 — Applied Engineering**: "
                + (
                    f"Dive into **{p[1]}** and integrate it into a REST API or ML pipeline."
                    if len(p) > 1
                    else "Build an end-to-end portfolio module with automated pytest tests."
                )
                + f"\n• **Week 3 — Capstone Project**: Combine {', '.join(matched[:2]) or 'your core stack'} with {p[0] if p else 'deployment'} and host on GitHub.\n"
                + "• **Week 4 — Interview & ATS Polish**: Practice technical questions in Skill Gap & Roadmap and re-run the Resume Analyzer."
            ),
            "suggestedPrompts": [
                f"What projects should I build for {top_title}?",
                "How can I improve my ATS resume score?",
                "Compare my top 2 career matches",
            ],
        }

    if any(w in q for w in ["project", "portfolio", "build"]):
        return {
            "reply": (
                f"For **{top_title}**, recruiters look for end-to-end execution. Based on your skills "
                f"({', '.join(student_skills[:5]) or 'Python, Web'}):\n\n"
                f"1. **Domain Capstone**: Build a real-world {top_role.get('domain', 'AI')} system with live data ingestion and an analytics dashboard.\n"
                f"2. **Skill-Bridge Module**: Specifically target your top gap (**{missing[0] if missing else 'System Design'}**) with tests and docs.\n"
                "3. **Measurable Benchmarks**: Document accuracy, cosine similarity, or API latency metrics in your GitHub README."
            ),
            "suggestedPrompts": [
                "Give me a 4-week study plan",
                f"What interview questions are asked for {top_title}?",
                "Which skills am I missing most?",
            ],
        }

    if any(w in q for w in ["resume", "ats", "cv"]):
        ats = (profile.get("resumeSummary") or {}).get("atsScore")
        tips = (profile.get("resumeSummary") or {}).get("suggestions", [])
        if ats:
            formatted = "\n".join(f"{i+1}. {t}" for i, t in enumerate(tips))
            return {
                "reply": f"Your latest resume scored **{ats}/100** on our NLP ATS analyzer.\n\n**Top Priorities:**\n{formatted}",
                "suggestedPrompts": ["Which skills am I missing most?", "Give me a 4-week study plan"],
            }
        return {
            "reply": "You haven't uploaded a resume yet! Open **Resume ATS Analyzer** to drop your PDF, DOCX, or TXT file for instant skill extraction.",
            "suggestedPrompts": ["Which skills am I missing most?", "Give me a 4-week study plan"],
        }

    if any(w in q for w in ["compare", "top 2", "better", "vs"]) and len(all_recs) >= 2:
        second = all_recs[1]
        sec_role = second.get("careerRole", {})
        return {
            "reply": (
                "Comparing your **#1 vs #2 PathVeda AI Matches**:\n\n"
                f"1. **{top_title}** — **{top_rec['matchScore']}% Match** ({top_role.get('salaryRangeINR')}, Demand: {top_role.get('demandLevel')})\n"
                f"   • Matched: {', '.join(matched[:4]) or 'Foundational skills'}\n"
                f"   • Gaps: {', '.join(missing[:3]) or 'Minimal gaps'}\n\n"
                f"2. **{sec_role.get('title')}** — **{second['matchScore']}% Match** ({sec_role.get('salaryRangeINR')}, Demand: {sec_role.get('demandLevel')})\n"
                f"   • Matched: {', '.join(second.get('matchedSkills', [])[:4]) or 'Foundational skills'}\n\n"
                "Open **Compare Roles** for a full side-by-side matrix."
            ),
            "suggestedPrompts": [f"What projects should I build for {top_title}?", "Give me a 4-week study plan"],
        }

    if any(w in q for w in ["gap", "missing", "weak", "learn"]):
        return {
            "reply": (
                f"For **{top_title}**, your readiness is **{(top_rec or {}).get('readinessScore', 0)}%**.\n\n"
                f"• **Already Strong**: {', '.join(matched) or 'Complete an assessment to unlock strengths'}\n"
                f"• **Priority Skill Gaps**: {', '.join(missing[:5]) or 'None — all core requirements met!'}\n\n"
                "Visit **Skill Gap & Roadmap** to check off milestones and launch curated courses."
            ),
            "suggestedPrompts": ["Give me a 4-week study plan", "How can I improve my ATS resume score?"],
        }

    if any(w in q for w in ["interview", "viva", "question"]):
        qs = (top_role.get("interviewQuestions") or [])[:3]
        formatted = (
            "\n".join(f"{i+1}. **[{item['difficulty']}]** {item['question']}" for i, item in enumerate(qs))
            if qs
            else "1. Explain a project from your resume and its ML/architecture trade-offs."
        )
        return {
            "reply": f"Key technical interview questions for **{top_title}**:\n\n{formatted}\n\nExpand sample answers inside **Skill Gap & Roadmap**!",
            "suggestedPrompts": [f"What projects should I build for {top_title}?", "Give me a 4-week study plan"],
        }

    user_name = (profile.get("user") or {}).get("fullName", "Student")
    return {
        "reply": (
            f"Hi **{user_name}**! Welcome to **PathVeda AI Mentor**. With **{len(student_skills)}** tracked skills "
            f"(CGPA {profile.get('cgpa', 'N/A')}), your #1 Scikit-learn ML match is **{top_title}** "
            f"(**{(top_rec or {}).get('matchScore', '—')}%**).\n\n"
            "Ask me about:\n"
            "• Personalized 4-week study roadmap\n"
            "• High-impact portfolio projects\n"
            f"• Bridging your top skill gaps ({', '.join(missing[:3]) or 'assess your skills first'})\n"
            "• Resume ATS optimization & interview prep"
        ),
        "suggestedPrompts": [
            "Give me a 4-week study plan",
            "Which skills am I missing most?",
            f"What projects should I build for {top_title}?",
            "Compare my top 2 career matches",
        ],
    }

from datetime import datetime, timezone
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..auth import get_current_user
from ..database import get_db
from ..models import Assessment, CareerRole, Recommendation, StudentProfile, StudentSkill, User
from ..schemas import AssessmentSubmitInput, QuizSubmitInput
from ..seed import SKILL_QUIZ_BANK, get_or_create_skill
from ..services.ml_engine import generate_hybrid_recommendations
from ..services.serializers import serialize_profile, serialize_recommendation, serialize_role
from ..services.skill_taxonomy import INTEREST_OPTIONS, SKILL_CATALOG, normalize_skill_name

router = APIRouter(prefix="/api/assessments", tags=["Assessments"])


@router.get("/taxonomy")
def get_taxonomy(current_user: User = Depends(get_current_user)):
    quiz_questions = [
        {
            "id": q["id"],
            "skill": q["skill"],
            "domain": q["domain"],
            "question": q["question"],
            "options": q["options"],
        }
        for q in SKILL_QUIZ_BANK
    ]
    return {
        "skills": [{"name": s["name"], "category": s["category"]} for s in SKILL_CATALOG],
        "interests": INTEREST_OPTIONS,
        "quizQuestions": quiz_questions,
    }


@router.get("/me")
def get_my_assessments(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = (
        db.query(Assessment)
        .filter(Assessment.user_id == current_user.id)
        .order_by(Assessment.created_at.desc())
        .limit(15)
        .all()
    )
    return {
        "assessments": [
            {
                "id": str(a.id),
                "type": a.assessment_type,
                "domainFocus": a.domain_focus,
                "quizScore": a.quiz_score,
                "totalQuestions": a.total_questions,
                "createdAt": a.created_at.isoformat() if a.created_at else None,
            }
            for a in items
        ]
    }


@router.post("", status_code=201)
def submit_assessment(
    payload: AssessmentSubmitInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()

    existing_map = {ss.skill.skill_name.lower(): ss for ss in current_user.student_skills}
    for item in payload.skillRatings:
        norm = normalize_skill_name(item.name)
        if not norm:
            continue
        key = norm.lower()
        if key in existing_map:
            existing_map[key].proficiency_level = item.proficiency
            existing_map[key].source = "assessment"
        else:
            sk = get_or_create_skill(db, norm)
            db.add(
                StudentSkill(
                    user_id=current_user.id,
                    skill_id=sk.id,
                    proficiency_level=item.proficiency,
                    source="assessment",
                )
            )

    if payload.interests:
        profile.interests = list(dict.fromkeys([x.strip() for x in payload.interests if x.strip()]))
    if payload.aptitudeScores:
        merged = dict(profile.aptitude_scores or {})
        merged.update(payload.aptitudeScores)
        profile.aptitude_scores = merged
    if payload.careerGoals is not None:
        profile.career_goals = payload.careerGoals

    assessment = Assessment(
        user_id=current_user.id,
        assessment_type="comprehensive",
        domain_focus=payload.domainFocus or "Multi-Domain",
        answers_json={"skillRatings": [r.model_dump() for r in payload.skillRatings], "answers": payload.answers},
    )
    db.add(assessment)
    db.commit()
    db.refresh(current_user)
    db.refresh(profile)

    roles = db.query(CareerRole).all()
    ranked = generate_hybrid_recommendations(serialize_profile(current_user, profile), [serialize_role(r) for r in roles])

    db.query(Recommendation).filter(Recommendation.user_id == current_user.id).delete()
    saved_recs = []
    for item in ranked[:6]:
        rec = Recommendation(
            user_id=current_user.id,
            career_id=int(item["careerRole"]["id"]),
            match_score=item["matchScore"],
            readiness_score=item["readinessScore"],
            breakdown=item["breakdown"],
            matched_skills=item["matchedSkills"],
            missing_skills=item["missingSkills"],
            explanation=item["explanation"],
        )
        db.add(rec)
        saved_recs.append(rec)

    if ranked:
        if not profile.target_role_id:
            profile.target_role_id = int(ranked[0]["careerRole"]["id"])
        history = list(profile.readiness_history or [])
        history.append(
            {
                "date": datetime.now(timezone.utc).isoformat(),
                "readinessScore": ranked[0]["readinessScore"],
                "targetRoleTitle": ranked[0]["careerRole"]["title"],
                "note": "Completed Skill Assessment",
            }
        )
        profile.readiness_history = history[-20:]

    db.commit()
    for rec in saved_recs:
        db.refresh(rec)

    return {
        "assessment": {"id": str(assessment.id), "domainFocus": assessment.domain_focus},
        "profile": serialize_profile(current_user, profile),
        "recommendations": [serialize_recommendation(r) for r in saved_recs],
    }


@router.post("/quiz")
def submit_skill_quiz(
    payload: QuizSubmitInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    existing_map = {ss.skill.skill_name.lower(): ss for ss in current_user.student_skills}

    correct = 0
    results = []
    for q in SKILL_QUIZ_BANK:
        chosen = payload.responses.get(q["id"])
        is_correct = chosen is not None and int(chosen) == q["correctIndex"]
        if is_correct:
            correct += 1
            key = q["skill"].lower()
            if key in existing_map:
                existing_map[key].proficiency_level = max(existing_map[key].proficiency_level, 4)
                existing_map[key].source = "quiz"
            else:
                sk = get_or_create_skill(db, q["skill"])
                db.add(
                    StudentSkill(
                        user_id=current_user.id,
                        skill_id=sk.id,
                        proficiency_level=4,
                        source="quiz",
                    )
                )
        results.append(
            {
                "id": q["id"],
                "skill": q["skill"],
                "question": q["question"],
                "chosenIndex": chosen,
                "correctIndex": q["correctIndex"],
                "isCorrect": is_correct,
                "explanation": q["explanation"],
            }
        )

    pct = round((correct / len(SKILL_QUIZ_BANK)) * 100)
    apt = dict(profile.aptitude_scores or {})
    apt["coding"] = min(100, round((apt.get("coding", 70) + pct) / 2))
    profile.aptitude_scores = apt

    db.add(
        Assessment(
            user_id=current_user.id,
            assessment_type="skill-quiz",
            domain_focus="Technical Skill Verification",
            quiz_score=correct,
            total_questions=len(SKILL_QUIZ_BANK),
            answers_json=payload.responses,
        )
    )
    db.commit()
    db.refresh(current_user)

    return {
        "score": correct,
        "total": len(SKILL_QUIZ_BANK),
        "percentage": pct,
        "results": results,
    }

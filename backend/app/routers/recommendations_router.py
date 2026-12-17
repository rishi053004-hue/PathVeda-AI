from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..auth import get_current_user
from ..database import get_db
from ..models import CareerRole, Recommendation, StudentProfile, User
from ..schemas import FeedbackInput
from ..services.ml_engine import generate_hybrid_recommendations
from ..services.serializers import serialize_profile, serialize_recommendation, serialize_role

router = APIRouter(prefix="/api/recommendations", tags=["Recommendations"])


@router.post("/predict")
def predict_careers(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    roles = db.query(CareerRole).all()
    ranked = generate_hybrid_recommendations(
        serialize_profile(current_user, profile),
        [serialize_role(r) for r in roles],
    )

    db.query(Recommendation).filter(Recommendation.user_id == current_user.id).delete()
    docs = []
    for item in ranked[:8]:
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
        docs.append(rec)

    if ranked:
        history = list(profile.readiness_history or [])
        history.append(
            {
                "date": datetime.now(timezone.utc).isoformat(),
                "readinessScore": ranked[0]["readinessScore"],
                "targetRoleTitle": ranked[0]["careerRole"]["title"],
                "note": "Scikit-learn ML Prediction Run",
            }
        )
        profile.readiness_history = history[-20:]

    db.commit()
    for d in docs:
        db.refresh(d)

    return {
        "recommendations": [serialize_recommendation(d) for d in docs],
        "modelMetadata": {
            "algorithm": "Scikit-learn TF-IDF Cosine Similarity + Weighted Skill Matrix",
            "weights": {"skillMatch": 0.48, "interestMatch": 0.22, "tfidfSimilarity": 0.20, "profileMatch": 0.10},
            "evaluatedRoles": len(roles),
            "generatedAt": datetime.now(timezone.utc).isoformat(),
        },
    }


@router.get("/me")
def get_my_recommendations(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    recs = (
        db.query(Recommendation)
        .filter(Recommendation.user_id == current_user.id)
        .order_by(Recommendation.match_score.desc())
        .all()
    )

    if not recs:
        profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
        roles = db.query(CareerRole).all()
        if profile and roles:
            ranked = generate_hybrid_recommendations(
                serialize_profile(current_user, profile),
                [serialize_role(r) for r in roles],
            )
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
                recs.append(rec)
            db.commit()
            for r in recs:
                db.refresh(r)

    return {"recommendations": [serialize_recommendation(r) for r in recs]}


@router.post("/{rec_id}/feedback")
def rate_recommendation(
    rec_id: int,
    payload: FeedbackInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rec = (
        db.query(Recommendation)
        .filter(Recommendation.id == rec_id, Recommendation.user_id == current_user.id)
        .first()
    )
    if not rec:
        raise HTTPException(status_code=404, detail="Recommendation record not found.")

    rec.feedback_rating = payload.rating
    db.commit()
    db.refresh(rec)
    return {"recommendation": serialize_recommendation(rec)}

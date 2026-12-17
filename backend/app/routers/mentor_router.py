from typing import Optional
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..auth import get_current_user
from ..database import get_db
from ..models import LearningResource, Recommendation, StudentProfile, User
from ..schemas import MentorChatInput
from ..services.mentor_service import generate_mentor_reply
from ..services.serializers import serialize_profile, serialize_recommendation, serialize_resource

router = APIRouter(prefix="/api", tags=["Mentor & Resources"])


@router.post("/mentor/chat")
def mentor_chat(
    payload: MentorChatInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    recs = (
        db.query(Recommendation)
        .filter(Recommendation.user_id == current_user.id)
        .order_by(Recommendation.match_score.desc())
        .all()
    )
    serialized_recs = [serialize_recommendation(r) for r in recs]
    return generate_mentor_reply(
        message=payload.message,
        profile=serialize_profile(current_user, profile),
        top_rec=serialized_recs[0] if serialized_recs else None,
        all_recs=serialized_recs,
    )


@router.get("/resources")
def list_resources(
    skill: Optional[str] = None,
    level: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
):
    query = db.query(LearningResource)
    if skill and skill != "All":
        query = query.filter(LearningResource.skill_name == skill)
    if level and level != "All":
        query = query.filter(LearningResource.level == level)

    items = query.order_by(LearningResource.rating.desc()).all()
    if search:
        s = search.lower()
        items = [
            r
            for r in items
            if s in r.title.lower() or s in r.skill_name.lower() or s in r.provider.lower()
        ]
    return {"resources": [serialize_resource(r) for r in items]}

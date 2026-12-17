from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..auth import get_current_user
from ..database import get_db
from ..models import CareerRole, LearningResource, StudentProfile, User
from ..schemas import CompareRolesInput
from ..services.ml_engine import compute_skill_gap, generate_hybrid_recommendations
from ..services.serializers import serialize_profile, serialize_resource, serialize_role

router = APIRouter(prefix="/api/careers", tags=["Careers"])


@router.get("")
def list_careers(domain: Optional[str] = None, search: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(CareerRole)
    if domain and domain != "All":
        query = query.filter(CareerRole.domain == domain)
    roles = query.order_by(CareerRole.title.asc()).all()

    if search:
        s = search.lower()
        roles = [
            r
            for r in roles
            if s in r.title.lower() or s in r.description.lower() or any(s in kw.lower() for kw in (r.keywords or []))
        ]
    return {"careers": [serialize_role(r) for r in roles]}


@router.post("/compare")
def compare_careers(
    payload: CompareRolesInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if len(payload.roleIds) < 2:
        raise HTTPException(status_code=400, detail="Select at least 2 career roles to compare.")

    ids = [int(x) for x in payload.roleIds[:3]]
    roles = db.query(CareerRole).filter(CareerRole.id.in_(ids)).all()
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()

    comparison = generate_hybrid_recommendations(
        serialize_profile(current_user, profile),
        [serialize_role(r) for r in roles],
    )
    return {"comparison": comparison}


@router.get("/{role_id}")
def get_career_detail(role_id: int, db: Session = Depends(get_db)):
    role = db.query(CareerRole).filter(CareerRole.id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="Career role not found.")
    return {"career": serialize_role(role)}


@router.get("/{role_id}/skill-gap")
def get_career_skill_gap(
    role_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    role = db.query(CareerRole).filter(CareerRole.id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="Career role not found.")

    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    prof_dict = serialize_profile(current_user, profile)
    role_dict = serialize_role(role)

    gap = compute_skill_gap(
        prof_dict["skills"],
        prof_dict["resumeSummary"],
        prof_dict["roadmapProgress"],
        role_dict,
    )

    gap_names = [g["name"] for g in gap["combinedGaps"]]
    if not gap_names:
        gap_names = [s["name"] for s in role_dict["requiredSkills"]]

    resources = (
        db.query(LearningResource)
        .filter(LearningResource.skill_name.in_(gap_names))
        .order_by(LearningResource.rating.desc())
        .all()
    )

    completed = []
    for rp in prof_dict["roadmapProgress"]:
        if str(rp.get("roleId")) == str(role.id):
            completed = rp.get("completedStepIds", [])
            break

    return {
        "career": role_dict,
        "gap": gap,
        "resources": [serialize_resource(r) for r in resources],
        "completedStepIds": completed,
    }

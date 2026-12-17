import re
from collections import Counter
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..auth import require_admin
from ..database import get_db
from ..models import Assessment, CareerRole, CareerSkill, LearningResource, Recommendation, StudentSkill, User
from ..schemas import AdminCareerInput, AdminResourceInput
from ..seed import get_or_create_skill
from ..services.serializers import serialize_resource, serialize_role

router = APIRouter(prefix="/api/admin", tags=["Admin"])


@router.get("/analytics")
def get_admin_analytics(_admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    total_students = db.query(User).filter(User.role == "student").count()
    total_roles = db.query(CareerRole).count()
    total_resources = db.query(LearningResource).count()
    total_assessments = db.query(Assessment).count()

    student_skills = db.query(StudentSkill).all()
    skill_counts = Counter(ss.skill.skill_name for ss in student_skills if ss.skill)
    top_skills = [{"name": name, "count": count} for name, count in skill_counts.most_common(8)]

    recs = db.query(Recommendation).all()
    avg_match = round(sum(r.match_score for r in recs) / len(recs)) if recs else 0
    career_counts = Counter(r.career_role.title for r in recs if r.career_role)
    popular_careers = [{"title": t, "count": c} for t, c in career_counts.most_common(6)]

    return {
        "stats": {
            "totalStudents": total_students,
            "totalRoles": total_roles,
            "totalResources": total_resources,
            "totalAssessments": total_assessments,
            "avgMatchScore": avg_match,
        },
        "topSkills": top_skills,
        "popularCareers": popular_careers,
    }


@router.post("/careers", status_code=201)
def create_career_role(
    payload: AdminCareerInput,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    slug = re.sub(r"[^a-z0-9]+", "-", payload.title.lower()).strip("-")
    if db.query(CareerRole).filter(CareerRole.slug == slug).first():
        raise HTTPException(status_code=409, detail="Career role already exists.")

    role = CareerRole(
        title=payload.title,
        slug=slug,
        domain=payload.domain,
        tagline=payload.tagline or "",
        description=payload.description,
        salary_range_inr=payload.salaryRangeINR or "6 LPA - 18 LPA",
        demand_level=payload.demandLevel or "High",
        interests=payload.interests or [payload.domain],
        keywords=payload.keywords or [],
    )
    db.add(role)
    db.flush()

    for req in payload.requiredSkills:
        sk = get_or_create_skill(db, req.get("name", ""))
        db.add(
            CareerSkill(
                career_id=role.id,
                skill_id=sk.id,
                target_level=int(req.get("targetLevel", 4)),
                weight=int(req.get("weight", 2)),
                is_core=bool(req.get("isCore", True)),
            )
        )

    db.commit()
    db.refresh(role)
    return {"career": serialize_role(role)}


@router.delete("/careers/{role_id}")
def delete_career_role(
    role_id: int,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    role = db.query(CareerRole).filter(CareerRole.id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="Career role not found.")
    db.delete(role)
    db.commit()
    return {"message": "Career role deleted."}


@router.post("/resources", status_code=201)
def create_learning_resource(
    payload: AdminResourceInput,
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    sk = get_or_create_skill(db, payload.skillName)
    resource = LearningResource(
        skill_id=sk.id,
        skill_name=sk.skill_name,
        title=payload.title,
        provider=payload.provider,
        url=payload.url,
        level=payload.level or "Beginner",
        format=payload.format or "Course",
        duration_hours=payload.durationHours or 10,
        is_free=bool(payload.isFree),
    )
    db.add(resource)
    db.commit()
    db.refresh(resource)
    return {"resource": serialize_resource(resource)}

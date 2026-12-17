from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session
from ..auth import get_current_user
from ..database import get_db
from ..models import CareerRole, StudentProfile, StudentSkill, User
from ..schemas import ProfileUpdateInput, RoadmapToggleInput, SaveRoleInput
from ..seed import get_or_create_skill
from ..services.ml_engine import compute_skill_gap
from ..services.resume_parser import analyze_resume_text, extract_text_from_upload
from ..services.serializers import serialize_profile, serialize_role
from ..services.skill_taxonomy import normalize_skill_name

router = APIRouter(prefix="/api/students", tags=["Students"])


def get_or_create_profile(db: Session, user: User) -> StudentProfile:
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == user.id).first()
    if not profile:
        profile = StudentProfile(user_id=user.id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile


@router.get("/me")
def read_my_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = get_or_create_profile(db, current_user)
    return {"profile": serialize_profile(current_user, profile)}


@router.put("/me")
def update_my_profile(
    payload: ProfileUpdateInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = get_or_create_profile(db, current_user)

    if payload.college is not None:
        profile.college = payload.college
    if payload.degree is not None:
        profile.degree = payload.degree
    if payload.branch is not None:
        profile.branch = payload.branch
    if payload.semester is not None:
        profile.semester = payload.semester
    if payload.graduationYear is not None:
        profile.graduation_year = payload.graduationYear
    if payload.cgpa is not None:
        profile.cgpa = payload.cgpa
    if payload.bio is not None:
        profile.bio = payload.bio
    if payload.careerGoals is not None:
        profile.career_goals = payload.careerGoals
    if payload.interests is not None:
        profile.interests = list(dict.fromkeys([x.strip() for x in payload.interests if x.strip()]))
    if payload.preferredDomains is not None:
        profile.preferred_domains = list(dict.fromkeys([x.strip() for x in payload.preferredDomains if x.strip()]))
    if payload.aptitudeScores is not None:
        merged = dict(profile.aptitude_scores or {})
        merged.update(payload.aptitudeScores)
        profile.aptitude_scores = merged
    if payload.targetRole is not None:
        profile.target_role_id = int(payload.targetRole) if payload.targetRole else None

    if payload.skills is not None:
        db.query(StudentSkill).filter(StudentSkill.user_id == current_user.id).delete()
        seen = set()
        for item in payload.skills:
            norm = normalize_skill_name(item.name)
            if not norm or norm.lower() in seen:
                continue
            seen.add(norm.lower())
            sk = get_or_create_skill(db, norm)
            db.add(
                StudentSkill(
                    user_id=current_user.id,
                    skill_id=sk.id,
                    proficiency_level=item.proficiency,
                    source=item.source or "manual",
                )
            )

    db.commit()
    db.refresh(current_user)
    db.refresh(profile)
    return {"profile": serialize_profile(current_user, profile)}


@router.post("/me/save-role")
def save_target_role(
    payload: SaveRoleInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    role = db.query(CareerRole).filter(CareerRole.id == int(payload.roleId)).first()
    if not role:
        raise HTTPException(status_code=404, detail="Career role not found.")

    profile = get_or_create_profile(db, current_user)
    saved = list(profile.saved_role_ids or [])
    rid = str(role.id)

    if payload.setAsTarget:
        profile.target_role_id = role.id
        if rid not in saved:
            saved.append(rid)
    else:
        if rid in saved:
            saved.remove(rid)
        else:
            saved.append(rid)

    profile.saved_role_ids = saved
    db.commit()
    db.refresh(profile)
    return {"profile": serialize_profile(current_user, profile)}


@router.post("/me/roadmap-toggle")
def toggle_roadmap_step(
    payload: RoadmapToggleInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    role = db.query(CareerRole).filter(CareerRole.id == int(payload.roleId)).first()
    if not role:
        raise HTTPException(status_code=404, detail="Career role not found.")

    profile = get_or_create_profile(db, current_user)
    progress = [dict(p) for p in (profile.roadmap_progress or [])]

    target_entry = None
    for item in progress:
        if str(item.get("roleId")) == str(role.id):
            target_entry = item
            break

    if not target_entry:
        target_entry = {"roleId": str(role.id), "completedStepIds": []}
        progress.append(target_entry)

    steps = list(target_entry.get("completedStepIds", []))
    completed_now = False
    if payload.stepId in steps:
        steps.remove(payload.stepId)
    else:
        steps.append(payload.stepId)
        completed_now = True

    target_entry["completedStepIds"] = steps
    target_entry["updatedAt"] = datetime.now(timezone.utc).isoformat()
    profile.roadmap_progress = progress

    prof_dict = serialize_profile(current_user, profile)
    role_dict = serialize_role(role)
    gap = compute_skill_gap(
        prof_dict["skills"],
        prof_dict["resumeSummary"],
        progress,
        role_dict,
    )

    if completed_now:
        history = list(profile.readiness_history or [])
        history.append(
            {
                "date": datetime.now(timezone.utc).isoformat(),
                "readinessScore": gap["readinessScore"],
                "targetRoleTitle": role.title,
                "note": f"Completed roadmap milestone ({payload.stepId})",
            }
        )
        profile.readiness_history = history[-20:]

    db.commit()
    return {
        "completedStepIds": steps,
        "gap": gap,
        "readinessHistory": profile.readiness_history,
    }


@router.post("/me/resume")
async def upload_resume(
    resume: Optional[UploadFile] = File(default=None),
    rawText: Optional[str] = Form(default=""),
    autoSync: Optional[str] = Form(default="true"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    text = (rawText or "").strip()
    filename = "pasted-resume.txt"

    if resume is not None:
        ext = (resume.filename or "").split(".")[-1].lower()
        if ext not in {"pdf", "docx", "txt", "md"}:
            raise HTTPException(status_code=400, detail="Unsupported file type. Upload PDF, DOCX, or TXT.")
        raw_bytes = await resume.read()
        filename = resume.filename or "resume"
        text = extract_text_from_upload(filename, raw_bytes).strip()

    if len(text) < 20:
        raise HTTPException(
            status_code=400,
            detail="Could not extract sufficient text from resume. Try a text-based PDF, DOCX, or paste text.",
        )

    summary = analyze_resume_text(text, filename)
    profile = get_or_create_profile(db, current_user)
    profile.resume_summary = summary

    if autoSync != "false" and summary["extractedSkills"]:
        existing = {ss.skill.skill_name.lower() for ss in current_user.student_skills}
        for sk_name in summary["extractedSkills"]:
            if sk_name.lower() not in existing:
                sk = get_or_create_skill(db, sk_name)
                db.add(
                    StudentSkill(
                        user_id=current_user.id,
                        skill_id=sk.id,
                        proficiency_level=3,
                        source="resume",
                    )
                )

    db.commit()
    db.refresh(current_user)
    db.refresh(profile)
    return {
        "resumeSummary": summary,
        "profile": serialize_profile(current_user, profile),
    }

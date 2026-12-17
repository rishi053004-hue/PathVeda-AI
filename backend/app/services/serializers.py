from ..models import CareerRole, LearningResource, Recommendation, StudentProfile, User


def serialize_user(user: User) -> dict:
    return {
        "id": str(user.id),
        "_id": str(user.id),
        "fullName": user.full_name,
        "email": user.email,
        "role": user.role,
        "avatarColor": user.avatar_color,
    }


def serialize_role(role: CareerRole) -> dict:
    return {
        "id": str(role.id),
        "_id": str(role.id),
        "title": role.title,
        "slug": role.slug,
        "domain": role.domain,
        "tagline": role.tagline,
        "description": role.description,
        "educationNotes": role.education_notes,
        "salaryRangeINR": role.salary_range_inr,
        "salaryRangeUSD": role.salary_range_usd,
        "demandLevel": role.demand_level,
        "growthRate": role.growth_rate,
        "requiredSkills": [
            {
                "name": cs.skill.skill_name,
                "targetLevel": cs.target_level,
                "weight": cs.weight,
                "isCore": cs.is_core,
            }
            for cs in role.career_skills
        ],
        "interests": role.interests or [],
        "keywords": role.keywords or [],
        "topCompanies": role.top_companies or [],
        "roadmapStages": role.roadmap_stages or [],
        "interviewQuestions": role.interview_questions or [],
    }


def serialize_profile(user: User, profile: StudentProfile) -> dict:
    return {
        "id": str(profile.id),
        "_id": str(profile.id),
        "user": serialize_user(user),
        "college": profile.college,
        "degree": profile.degree,
        "branch": profile.branch,
        "semester": profile.semester,
        "graduationYear": profile.graduation_year,
        "cgpa": profile.cgpa,
        "bio": profile.bio,
        "skills": [
            {
                "name": ss.skill.skill_name,
                "category": ss.skill.category,
                "proficiency": ss.proficiency_level,
                "source": ss.source,
            }
            for ss in user.student_skills
        ],
        "interests": profile.interests or [],
        "preferredDomains": profile.preferred_domains or [],
        "careerGoals": profile.career_goals or "",
        "aptitudeScores": profile.aptitude_scores or {},
        "targetRole": serialize_role(profile.target_role) if profile.target_role else None,
        "savedRoles": [str(r) for r in (profile.saved_role_ids or [])],
        "resumeSummary": profile.resume_summary or {},
        "roadmapProgress": profile.roadmap_progress or [],
        "readinessHistory": profile.readiness_history or [],
    }


def serialize_recommendation(rec: Recommendation) -> dict:
    return {
        "id": str(rec.id),
        "_id": str(rec.id),
        "matchScore": round(rec.match_score),
        "readinessScore": round(rec.readiness_score),
        "breakdown": rec.breakdown or {},
        "matchedSkills": rec.matched_skills or [],
        "missingSkills": rec.missing_skills or [],
        "explanation": rec.explanation,
        "feedbackRating": rec.feedback_rating,
        "careerRole": serialize_role(rec.career_role) if rec.career_role else None,
        "createdAt": rec.created_at.isoformat() if rec.created_at else None,
    }


def serialize_resource(res: LearningResource) -> dict:
    return {
        "id": str(res.id),
        "_id": str(res.id),
        "skillName": res.skill_name,
        "title": res.title,
        "provider": res.provider,
        "url": res.url,
        "level": res.level,
        "format": res.format,
        "durationHours": res.duration_hours,
        "isFree": res.is_free,
        "rating": res.rating,
    }

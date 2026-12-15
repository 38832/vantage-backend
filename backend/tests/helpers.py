from datetime import datetime, timezone

from app.models.job import JobCategory, Job, JobStatus
from app.models.candidate import Candidate


async def seed_category(db, slug="electrical", name="Electrical"):
    category = JobCategory(slug=slug, name=name, description=f"{name} jobs")
    db.add(category)
    await db.commit()
    await db.refresh(category)
    return category


async def seed_job(db, category, **overrides):
    values = dict(
        category_id=category.id,
        title="Site Electrician",
        company_name="Gulf Contractors",
        location_country="UAE",
        location_city="Dubai",
        employment_type="full_time",
        visa_required=True,
        experience_min=3,
        experience_max=8,
        salary_min=1800,
        salary_max=3000,
        salary_currency="AED",
        job_description="Electrical installation and maintenance work.",
        requirements="Valid trade certificate",
        urgent=True,
        featured=False,
        skills=["electrical", "maintenance"],
        openings_count=5,
        status=JobStatus.published,
        posted_at=datetime.now(timezone.utc),
    )
    values.update(overrides)
    job = Job(**values)
    db.add(job)
    await db.commit()
    await db.refresh(job)
    return job


async def create_candidate(db_session):
    candidate = Candidate(full_name="Document Candidate", phone="+971500000333")
    db_session.add(candidate)
    await db_session.commit()
    await db_session.refresh(candidate)
    return candidate

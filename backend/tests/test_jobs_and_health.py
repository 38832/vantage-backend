from datetime import datetime, timezone
import uuid

import pytest
from app.models.job import JobCategory, Job, JobStatus
from app.models.candidate import Candidate
from app.models.application import Application, ApplicationStatus
from tests.helpers import seed_category, seed_job, create_candidate

@pytest.mark.asyncio
async def test_health(client):
    response = await client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == "ugetjob-backend"
    assert body["database"] == "ok"



@pytest.mark.asyncio
async def test_health_returns_503_when_db_unreachable(unauthenticated_client):
    from app.api.deps import get_db
    from app.main import app as fastapi_app

    class BrokenSession:
        async def execute(self, *args, **kwargs):
            raise RuntimeError("DB connection refused")

    async def override_broken_db():
        yield BrokenSession()

    previous_override = fastapi_app.dependency_overrides.get(get_db)
    fastapi_app.dependency_overrides[get_db] = override_broken_db
    try:
        response = await unauthenticated_client.get("/api/health")
        assert response.status_code == 503
        body = response.json()
        assert body["status"] == "error"
        assert body["database"] == "unreachable"
    finally:
        if previous_override is not None:
            fastapi_app.dependency_overrides[get_db] = previous_override
        else:
            fastapi_app.dependency_overrides.pop(get_db, None)



@pytest.mark.asyncio
async def test_categories_and_empty_categories(client, db_session):
    from app.api.routes.jobs import ensure_default_categories

    await ensure_default_categories(db_session)
    response = await client.get("/api/categories")
    assert response.status_code == 200
    assert response.json()["success"] is True
    assert {category["slug"] for category in response.json()["data"]} >= {
        "construction", "technical", "office",
    }

    await seed_category(db_session)
    response = await client.get("/api/categories")
    assert response.status_code == 200
    assert "electrical" in {category["slug"] for category in response.json()["data"]}



@pytest.mark.asyncio
async def test_job_list_filters_and_pagination(client, db_session):
    category = await seed_category(db_session)
    await seed_job(db_session, category)
    await seed_job(db_session, category, title="Project Engineer", urgent=False, featured=True,
                   employment_type="contract", visa_required=False, location_country="Qatar")

    response = await client.get("/api/jobs", params={
        "country": "UAE", "category": "electrical", "employment_type": "full_time",
        "visa_required": "true", "experience_min": 3, "experience_max": 8,
        "urgent_only": "true", "featured_only": "false", "page": 1, "limit": 20,
    })
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["meta"]["total"] == 1
    assert body["data"][0]["title"] == "Site Electrician"



@pytest.mark.asyncio
async def test_job_keyword_country_city_and_featured_filters(client, db_session):
    category = await seed_category(db_session)
    await seed_job(db_session, category)

    assert (await client.get("/api/jobs", params={"keyword": "electrician"})).json()["meta"]["total"] == 1
    assert (await client.get("/api/jobs", params={"city": "Dubai"})).json()["meta"]["total"] == 1
    assert (await client.get("/api/jobs", params={"country": "uae"})).json()["meta"]["total"] == 1
    assert (await client.get("/api/jobs", params={"featured_only": "true"})).json()["meta"]["total"] == 0



@pytest.mark.asyncio
async def test_job_featured_and_urgent_endpoints(client, db_session):
    category = await seed_category(db_session)
    await seed_job(db_session, category)

    urgent = await client.get("/api/jobs/urgent")
    featured = await client.get("/api/jobs/featured")
    assert urgent.status_code == 200
    assert len(urgent.json()["data"]) == 1
    assert featured.status_code == 200
    assert featured.json()["data"] == []



@pytest.mark.asyncio
async def test_job_detail_and_not_found(client, db_session):
    category = await seed_category(db_session)
    job = await seed_job(db_session, category)

    response = await client.get(f"/api/jobs/{job.id}")
    assert response.status_code == 200
    assert response.json()["data"]["job_description"] == "Electrical installation and maintenance work."

    response = await client.get(f"/api/jobs/{uuid.uuid4()}")
    assert response.status_code == 404



@pytest.mark.asyncio
async def test_create_published_job(client, db_session):
    category = await seed_category(db_session)
    response = await client.post("/api/admin/jobs", json={
        "category_id": str(category.id),
        "title": "Site Electrician",
        "company_name": "Gulf Contractors",
        "location_country": "UAE",
        "location_city": "Dubai",
        "job_description": "Electrical installation work.",
        "benefits": "Visa, accommodation",
    })

    assert response.status_code == 200, response.text
    assert response.json()["data"]["status"] == "published"

    list_response = await client.get("/api/jobs?limit=50")
    assert list_response.status_code == 200
    assert list_response.json()["data"][0]["title"] == "Site Electrician"



@pytest.mark.asyncio
async def test_create_job_parses_salary_and_categories(client, db_session):
    from app.api.routes.jobs import ensure_default_categories

    await ensure_default_categories(db_session)
    category_response = await client.get("/api/categories")
    categories = category_response.json()["data"]
    technical = next(category for category in categories if category["slug"] == "technical")

    single_salary = await client.post("/api/admin/jobs", json={
        "category_id": str(technical["id"]),
        "title": "Demo Urgent",
        "company_name": "ARAMCO",
        "location_country": "Saudi Arabia",
        "location_city": "Jeddah",
        "job_description": "Construction requirement.",
        "salary": "SAR 231111",
    })
    assert single_salary.status_code == 200, single_salary.text
    assert float(single_salary.json()["data"]["salary_min"]) == 231111
    assert single_salary.json()["data"]["salary_currency"] == "SAR"
    assert single_salary.json()["data"]["salary_max"] is None

    salary_range = await client.post("/api/admin/jobs", json={
        "category_id": str(technical["id"]),
        "title": "Software Developer",
        "company_name": "Société d'Exploitation de la Tour Eiffel (SETE)",
        "location_country": "Europe",
        "location_city": "Paris",
        "job_description": "Software engineering role.",
        "salary": "EUR 55,000 - 75,000 per year",
    })
    assert salary_range.status_code == 200, salary_range.text
    data = salary_range.json()["data"]
    assert data["salary_currency"] == "EUR"
    assert float(data["salary_min"]) == 55000
    assert float(data["salary_max"]) == 75000

    no_salary = await client.post("/api/admin/jobs", json={
        "category_id": str(technical["id"]),
        "title": "Entry Level",
        "company_name": "Example",
        "location_country": "Europe",
        "job_description": "Training role.",
    })
    assert no_salary.status_code == 200
    assert no_salary.json()["data"]["salary_min"] is None



@pytest.mark.asyncio
async def test_job_invalid_uuid(client):
    response = await client.get("/api/jobs/not-a-uuid")
    assert response.status_code == 422



@pytest.mark.asyncio
async def test_admin_duplicate_job_success(client, db_session):
    category = await seed_category(db_session)
    job = await seed_job(db_session, category)
    job.benefits = "Free Visa, Camp Accommodation"
    job.requirements = "GCC experience, Trade certificate"
    job.openings_count = 10
    await db_session.commit()
    await db_session.refresh(job)

    # 1. Default one-click duplicate (empty payload)
    res_default = await client.post(f"/api/admin/jobs/{job.id}/duplicate", json={})
    assert res_default.status_code == 200
    dup1 = res_default.json()["data"]
    assert dup1["id"] != str(job.id)
    assert dup1["title"] == f"{job.title} (Copy)"
    assert dup1["company_name"] == job.company_name
    assert dup1["benefits"] == "Free Visa, Camp Accommodation"
    assert dup1["requirements"] == "GCC experience, Trade certificate"
    assert dup1["openings_count"] == 10

    # 2. Duplicate with adjusted title, city, and openings
    res_override = await client.post(
        f"/api/admin/jobs/{job.id}/duplicate",
        json={"title": "6G Welder - Jeddah Site", "location_city": "Jeddah", "openings_count": 25},
    )
    assert res_override.status_code == 200
    dup2 = res_override.json()["data"]
    assert dup2["id"] != str(job.id)
    assert dup2["title"] == "6G Welder - Jeddah Site"
    assert dup2["location_city"] == "Jeddah"
    assert dup2["openings_count"] == 25
    assert dup2["company_name"] == job.company_name



@pytest.mark.asyncio
async def test_admin_duplicate_unknown_job_returns_404(client):
    response = await client.post(f"/api/admin/jobs/{uuid.uuid4()}/duplicate", json={})
    assert response.status_code == 404



@pytest.mark.asyncio
async def test_admin_duplicate_job_unauthenticated_returns_401(unauthenticated_client):
    response = await unauthenticated_client.post(f"/api/admin/jobs/{uuid.uuid4()}/duplicate", json={})
    assert response.status_code == 401



@pytest.mark.asyncio
async def test_admin_update_job(client, db_session):
    category = await seed_category(db_session)
    job = await seed_job(db_session, category)
    response = await client.patch(f"/api/admin/jobs/{job.id}", json={
        "status": "paused", "featured": True, "urgent": True, "openings_count": 5
    })
    assert response.status_code == 200
    assert response.json()["data"]["status"] == "paused"



@pytest.mark.asyncio
async def test_admin_update_unknown_job(client):
    response = await client.patch(f"/api/admin/jobs/{uuid.uuid4()}", json={"status": "closed"})
    assert response.status_code == 404



@pytest.mark.asyncio
async def test_admin_delete_and_archive_job(client, db_session):
    category = await seed_category(db_session)
    job = await seed_job(db_session, category)

    response = await client.delete(f"/api/admin/jobs/{job.id}")
    assert response.status_code == 200
    assert response.json()["data"]["mode"] == "closed"

    await db_session.refresh(job)
    assert job.status == JobStatus.closed



@pytest.mark.asyncio
async def test_admin_hard_delete_job(client, db_session):
    category = await seed_category(db_session)
    job = await seed_job(db_session, category)
    response = await client.delete(f"/api/admin/jobs/{job.id}?hard_delete=true")
    assert response.status_code == 200
    assert response.json()["data"]["deleted"] is True


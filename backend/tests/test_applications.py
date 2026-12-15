from datetime import datetime, timezone
import uuid

import pytest
from app.models.job import JobCategory, Job, JobStatus
from app.models.candidate import Candidate
from app.models.application import Application, ApplicationStatus
from tests.helpers import seed_category, seed_job, create_candidate

@pytest.mark.asyncio
async def test_quick_apply_json(client, db_session):
    category = await seed_category(db_session)
    job = await seed_job(db_session, category)
    payload = {
        "job_id": str(job.id), "full_name": "Mohd Basheer", "email": "candidate@example.com",
        "phone": "+971500000000", "whatsapp": "+971500000000", "nationality": "Indian",
        "current_country": "India", "current_city": "Kochi", "passport_status": "ready",
        "passport_number": "P1234567", "passport_expiry": "2028-06-30", "years_experience": 7,
        "current_role": "HVAC Chiller Specialist", "current_salary": 350000,
        "preferred_country": "Saudi Arabia", "preferred_city": "Riyadh", "preferred_job_category": "hvac",
        "visa_status": "required", "notice_period": "30 days", "willing_to_relocate": True,
        "cover_letter": "Interested in long-term Gulf placement.", "consent_to_contact": True,
    }
    response = await client.post("/api/applications/quick-apply", json=payload)
    assert response.status_code == 200, response.text
    data = response.json()["data"]
    assert uuid.UUID(data["application_id"])
    assert uuid.UUID(data["candidate_id"])



@pytest.mark.asyncio
async def test_quick_apply_without_job(client):
    payload = {"full_name": "Test Candidate", "phone": "+971500000111",
               "consent_to_contact": True}
    response = await client.post("/api/applications/quick-apply", json=payload)
    assert response.status_code == 200



@pytest.mark.asyncio
async def test_quick_apply_missing_required_fields(client):
    response = await client.post("/api/applications/quick-apply", json={"phone": "123"})
    assert response.status_code == 422



@pytest.mark.asyncio
async def test_quick_apply_invalid_email(client):
    response = await client.post("/api/applications/quick-apply", json={
        "full_name": "Test Candidate", "phone": "123", "email": "not-an-email"
    })
    assert response.status_code == 422



@pytest.mark.asyncio
async def test_quick_apply_unknown_job(client):
    response = await client.post("/api/applications/quick-apply", json={
        "job_id": str(uuid.uuid4()), "full_name": "Test Candidate", "phone": "123"
    })
    assert response.status_code == 404



@pytest.mark.asyncio
async def test_quick_apply_multipart_with_resume(client):
    response = await client.post("/api/applications/quick-apply-multipart", data={
        "full_name": "Multipart Candidate", "phone": "+971500000222", "email": "multi@example.com",
        "current_job_title": "Heavy Crane Operator", "passport_status": "ready",
        "visa_status": "required", "consent_to_contact": "true",
    }, files={"resume": ("resume.pdf", b"%PDF-1.4 test resume", "application/pdf")})
    assert response.status_code == 200, response.text
    body = response.json()["data"]
    assert uuid.UUID(body["application_id"])
    assert body["resume_url"]
    assert body["resume_source"] == "uploaded_file"

    cand_id = body["candidate_id"]
    resumes_resp = await client.get(f"/api/applications/candidates/{cand_id}/resumes")
    assert resumes_resp.status_code == 200
    resumes_data = resumes_resp.json()["data"]
    assert len(resumes_data) >= 1
    assert resumes_data[0]["original_filename"] == "resume.pdf"
    assert resumes_data[0]["source"] == "uploaded_file"
    assert resumes_data[0]["is_primary"] is True



@pytest.mark.asyncio
async def test_quick_apply_drive_link_creates_candidate_resume(client, db_session):
    category = await seed_category(db_session, slug="hvac-services", name="HVAC Services")
    job = await seed_job(db_session, category, title="Chiller Tech")
    drive_url = "https://drive.google.com/file/d/1A2B3C4D5E6F/view?usp=sharing"
    payload = {
        "job_id": str(job.id),
        "full_name": "Tariq Mansoor",
        "phone": "+971529998877",
        "email": "tariq@example.com",
        "current_job_title": "Lead Chiller Tech",
        "drive_link": drive_url,
        "consent_to_contact": True,
    }
    response = await client.post("/api/applications/quick-apply", json=payload)
    assert response.status_code == 200, response.text
    data = response.json()["data"]
    assert data["resume_source"] == "drive_link"
    assert data["resume_url"] == drive_url

    cand_id = data["candidate_id"]
    resumes_resp = await client.get(f"/api/applications/candidates/{cand_id}/resumes")
    assert resumes_resp.status_code == 200
    resumes_data = resumes_resp.json()["data"]
    assert len(resumes_data) == 1
    assert resumes_data[0]["source"] == "drive_link"
    assert resumes_data[0]["drive_link"] == drive_url
    assert resumes_data[0]["is_primary"] is True



@pytest.mark.asyncio
async def test_supporting_document_upload(client, db_session):
    application = Application(candidate_id=(await create_candidate(db_session)).id,
                              application_status=ApplicationStatus.new)
    db_session.add(application)
    await db_session.commit()
    await db_session.refresh(application)

    response = await client.post(f"/api/applications/{application.id}/documents", data={
        "document_type": "passport"
    }, files={"file": ("passport.pdf", b"%PDF-1.4 passport data", "application/pdf")})
    assert response.status_code == 200, response.text
    assert response.json()["data"]["application_id"] == str(application.id)
    assert response.json()["data"]["storage_path"]



@pytest.mark.asyncio
async def test_document_upload_unknown_application(client):
    response = await client.post(f"/api/applications/{uuid.uuid4()}/documents", data={
        "document_type": "resume"
    }, files={"file": ("resume.docx", b"resume", "application/vnd.openxmlformats-officedocument.wordprocessingml.document")})
    assert response.status_code == 404



@pytest.mark.asyncio
async def test_employer_inquiry(client):
    payload = {
        "company_name": "Riyadh Metro Works", "contact_name": "Ali Khan",
        "email": "ali@company.com", "phone": "+966500000000", "requirement_type": "manpower",
        "industry": "construction", "job_title": "Electrical Foreman", "number_of_positions": 12,
        "country": "Saudi Arabia", "city": "Riyadh", "work_location": "overseas",
        "budget_range": "SAR 2500-4000", "urgency": "urgent",
        "timeline": "within 2 weeks", "notes": "Need qualified professionals"
    }
    response = await client.post("/api/inquiries/employer", json=payload)
    assert response.status_code == 200
    assert response.json()["data"]["status"] == "received"
    assert uuid.UUID(response.json()["data"]["id"])



@pytest.mark.asyncio
async def test_employer_inquiry_validation(client):
    response = await client.post("/api/inquiries/employer", json={
        "company_name": "Company", "contact_name": "Name", "email": "invalid", "phone": "123"
    })
    assert response.status_code == 422



@pytest.mark.asyncio
async def test_service_request(client):
    payload = {"service_type": "visa", "company_name": "ABC Logistics", "contact_name": "Nadia",
               "email": "nadia@example.com", "phone": "+971500123456", "city": "Dubai",
               "notes": "Visa and documentation for five workers."}
    response = await client.post("/api/inquiries/service", json=payload)
    assert response.status_code == 200
    assert response.json()["data"]["status"] == "received"
    assert response.json()["data"]["service_type"] == "visa"



@pytest.mark.asyncio
async def test_service_request_missing_required_fields(client):
    response = await client.post("/api/inquiries/service", json={"service_type": "visa", "contact_name": "Nadia"})
    assert response.status_code == 422



@pytest.mark.asyncio
async def test_supabase_storage_upload_failure_raises_without_mock_fallback(monkeypatch):
    from app.services.supabase_storage import StorageUploadError, supabase_storage

    class FailingBucket:
        def upload(self, **kwargs):
            raise RuntimeError("Supabase Storage 500")

    class FailingStorage:
        def from_(self, bucket_name):
            return FailingBucket()

    class FailingClient:
        storage = FailingStorage()

    monkeypatch.setattr(supabase_storage, "client", FailingClient())

    with pytest.raises(StorageUploadError, match="Failed to upload"):
        await supabase_storage.upload_resume(b"%PDF-1.4 data", "cv.pdf", "app-1")

    with pytest.raises(StorageUploadError, match="Failed to upload"):
        await supabase_storage.upload_document(b"%PDF-1.4 data", "doc.pdf", "company-documents", "app-1")



@pytest.mark.asyncio
async def test_supabase_storage_unconfigured_fails_when_mock_disabled(monkeypatch):
    from app.core.config import settings
    from app.services.supabase_storage import StorageUploadError, supabase_storage

    monkeypatch.setattr(supabase_storage, "client", None)
    monkeypatch.setattr(settings, "mock_storage", False)

    with pytest.raises(StorageUploadError, match="mock storage is disabled"):
        await supabase_storage.upload_resume(b"%PDF-1.4 data", "cv.pdf", "app-2")



@pytest.mark.asyncio
async def test_quick_apply_multipart_returns_502_and_rolls_back_on_storage_failure(client, db_session, monkeypatch):
    from sqlalchemy import select
    from app.core.config import settings
    from app.services.supabase_storage import supabase_storage

    monkeypatch.setattr(supabase_storage, "client", None)
    monkeypatch.setattr(settings, "mock_storage", False)

    phone = "+971509998811"
    response = await client.post(
        "/api/applications/quick-apply-multipart",
        data={
            "full_name": "Storage Failure Candidate",
            "phone": phone,
            "email": "fail@example.com",
            "current_job_title": "Welder",
            "consent_to_contact": "true",
        },
        files={"resume": ("cv.pdf", b"%PDF-1.4 test resume", "application/pdf")},
    )
    assert response.status_code == 502
    assert "storage upload failed" in response.json()["detail"].lower()

    cand_res = await db_session.execute(select(Candidate).where(Candidate.phone == phone))
    assert cand_res.scalar_one_or_none() is None



@pytest.mark.asyncio
async def test_document_upload_returns_502_on_storage_failure(client, db_session, monkeypatch):
    from sqlalchemy import select
    from app.core.config import settings
    from app.models.document import ApplicationDocument
    from app.services.supabase_storage import supabase_storage

    application = Application(
        candidate_id=(await create_candidate(db_session)).id,
        application_status=ApplicationStatus.new,
    )
    db_session.add(application)
    await db_session.commit()
    await db_session.refresh(application)

    monkeypatch.setattr(supabase_storage, "client", None)
    monkeypatch.setattr(settings, "mock_storage", False)

    response = await client.post(
        f"/api/applications/{application.id}/documents",
        data={"document_type": "passport"},
        files={"file": ("passport.pdf", b"%PDF-1.4 passport data", "application/pdf")},
    )
    assert response.status_code == 502
    assert "storage upload failed" in response.json()["detail"].lower()

    doc_res = await db_session.execute(
        select(ApplicationDocument).where(ApplicationDocument.application_id == application.id)
    )
    assert doc_res.scalar_one_or_none() is None



@pytest.mark.asyncio
async def test_quick_apply_rejects_duplicate_job_application(client, db_session):
    category = await seed_category(db_session, slug="dup-check", name="Duplicate Check")
    job = await seed_job(db_session, category, title="QA Welder")

    payload = {
        "job_id": str(job.id),
        "full_name": "Duplicate Applicant",
        "phone": "+971507778899",
        "email": "dup@example.com",
        "consent_to_contact": True,
    }
    res1 = await client.post("/api/applications/quick-apply", json=payload)
    assert res1.status_code == 200, res1.text

    res2 = await client.post("/api/applications/quick-apply", json=payload)
    assert res2.status_code == 409
    assert "already applied" in res2.json()["detail"].lower()



@pytest.mark.asyncio
async def test_quick_apply_multipart_rejects_duplicate_job_application(client, db_session):
    category = await seed_category(db_session, slug="dup-multi", name="Duplicate Multipart")
    job = await seed_job(db_session, category, title="MEP Supervisor")

    res1 = await client.post(
        "/api/applications/quick-apply",
        json={
            "job_id": str(job.id),
            "full_name": "Cross Channel Candidate",
            "phone": "+971506667788",
            "consent_to_contact": True,
        },
    )
    assert res1.status_code == 200, res1.text

    res2 = await client.post(
        "/api/applications/quick-apply-multipart",
        data={
            "job_id": str(job.id),
            "full_name": "Cross Channel Candidate",
            "phone": "+971506667788",
            "consent_to_contact": "true",
        },
        files={"resume": ("cv.pdf", b"%PDF-1.4 test", "application/pdf")},
    )
    assert res2.status_code == 409
    assert "already applied" in res2.json()["detail"].lower()



@pytest.mark.asyncio
async def test_quick_apply_multipart_unknown_job_returns_404(client):
    res = await client.post(
        "/api/applications/quick-apply-multipart",
        data={
            "job_id": str(uuid.uuid4()),
            "full_name": "Unknown Job Multipart",
            "phone": "+971505554433",
            "consent_to_contact": "true",
        },
    )
    assert res.status_code == 404


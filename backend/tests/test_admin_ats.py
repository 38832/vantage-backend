from datetime import datetime, timezone
import uuid

import pytest
from app.models.job import JobCategory, Job, JobStatus
from app.models.candidate import Candidate
from app.models.application import Application, ApplicationStatus
from tests.helpers import seed_category, seed_job, create_candidate

@pytest.mark.asyncio
async def test_ats_list_filters_search_and_pagination(client, db_session):
    category = await seed_category(db_session)
    job = await seed_job(db_session, category)
    candidate = await create_candidate(db_session)
    application = Application(candidate_id=candidate.id, job_id=job.id,
                              recruiter_assigned="Nouman",
                              application_status=ApplicationStatus.shortlisted)
    db_session.add(application)
    await db_session.commit()

    response = await client.get("/api/admin/ats/applications", params={
        "status": "shortlisted", "recruiter_assigned": "nouman", "search": "Document", "page": 1, "limit": 20
    })
    assert response.status_code == 200, response.text
    assert response.json()["meta"]["total"] == 1
    app_data = response.json()["data"][0]
    assert app_data["candidate_name"] == "Document Candidate"
    assert app_data["candidate_phone"] == "+971500000333"
    assert "target_trade" in app_data
    assert "destination" in app_data
    assert "passport_status" in app_data
    for legacy_alias in ("name", "full_name", "phone", "email", "years_experience", "experience", "status"):
        assert legacy_alias not in app_data



@pytest.mark.asyncio
async def test_ats_update_application(client, db_session):
    candidate = await create_candidate(db_session)
    application = Application(candidate_id=candidate.id, application_status=ApplicationStatus.new)
    db_session.add(application)
    await db_session.commit()
    await db_session.refresh(application)

    payload = {"application_status": "interview_scheduled", "recruiter_assigned": "Nouman",
               "interview_date": "2026-11-05T10:00:00Z", "interview_notes": "Valid GCC experience",
               "document_status": "pending", "medical_status": "pending", "visa_status": "not_started",
               "notes": "Follow up on passport"}
    response = await client.patch(f"/api/admin/ats/applications/{application.id}", json=payload)
    assert response.status_code == 200
    assert response.json()["data"]["application_status"] == "interview_scheduled"



@pytest.mark.asyncio
async def test_ats_update_unknown_application(client):
    response = await client.patch(f"/api/admin/ats/applications/{uuid.uuid4()}", json={"notes": "test"})
    assert response.status_code == 404



@pytest.mark.asyncio
async def test_ats_invalid_status(client, db_session):
    candidate = await create_candidate(db_session)
    application = Application(candidate_id=candidate.id)
    db_session.add(application)
    await db_session.commit()
    await db_session.refresh(application)
    response = await client.patch(f"/api/admin/ats/applications/{application.id}", json={"application_status": "unknown"})
    assert response.status_code == 422



@pytest.mark.asyncio
async def test_ats_bulk_update_applications_success(client, db_session):
    c1 = await create_candidate(db_session)
    c2 = await create_candidate(db_session)
    c3 = await create_candidate(db_session)
    app1 = Application(candidate_id=c1.id, application_status=ApplicationStatus.new)
    app2 = Application(candidate_id=c2.id, application_status=ApplicationStatus.contacted)
    app3 = Application(candidate_id=c3.id, application_status=ApplicationStatus.new)
    db_session.add_all([app1, app2, app3])
    await db_session.commit()
    await db_session.refresh(app1)
    await db_session.refresh(app2)
    await db_session.refresh(app3)

    payload = {
        "application_ids": [str(app1.id), str(app2.id), str(app1.id)],
        "application_status": "shortlisted",
        "recruiter_assigned": "Nouman",
    }
    response = await client.patch("/api/admin/ats/applications/bulk-status", json=payload)
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["updated_count"] == 2
    assert set(data["updated_ids"]) == {str(app1.id), str(app2.id)}
    assert data["missing_ids"] == []
    assert data["application_status"] == "shortlisted"
    assert data["recruiter_assigned"] == "Nouman"

    await db_session.refresh(app1)
    await db_session.refresh(app2)
    await db_session.refresh(app3)
    assert app1.application_status == ApplicationStatus.shortlisted
    assert app2.application_status == ApplicationStatus.shortlisted
    assert app1.recruiter_assigned == "Nouman"
    assert app2.recruiter_assigned == "Nouman"
    assert app3.application_status == ApplicationStatus.new



@pytest.mark.asyncio
async def test_ats_bulk_update_applications_partial_missing(client, db_session):
    candidate = await create_candidate(db_session)
    app = Application(candidate_id=candidate.id, application_status=ApplicationStatus.new)
    db_session.add(app)
    await db_session.commit()
    await db_session.refresh(app)

    missing_id = str(uuid.uuid4())
    response = await client.patch(
        "/api/admin/ats/applications/bulk-status",
        json={"application_ids": [str(app.id), missing_id], "application_status": "archived"},
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["updated_count"] == 1
    assert data["updated_ids"] == [str(app.id)]
    assert data["missing_ids"] == [missing_id]
    assert data["application_status"] == "archived"



@pytest.mark.asyncio
async def test_ats_bulk_update_applications_all_missing_returns_404(client):
    response = await client.patch(
        "/api/admin/ats/applications/bulk-status",
        json={"application_ids": [str(uuid.uuid4())], "application_status": "shortlisted"},
    )
    assert response.status_code == 404



@pytest.mark.asyncio
async def test_ats_bulk_update_applications_empty_list_returns_422(client):
    response = await client.patch(
        "/api/admin/ats/applications/bulk-status",
        json={"application_ids": [], "application_status": "shortlisted"},
    )
    assert response.status_code == 422



@pytest.mark.asyncio
async def test_ats_bulk_update_applications_unauthenticated_returns_401(unauthenticated_client):
    response = await unauthenticated_client.patch(
        "/api/admin/ats/applications/bulk-status",
        json={"application_ids": [str(uuid.uuid4())], "application_status": "shortlisted"},
    )
    assert response.status_code == 401



@pytest.mark.asyncio
async def test_ats_export_csv_success(client, db_session):
    from app.models.candidate import Candidate

    c1 = Candidate(
        full_name="=CMD_INJECTION",
        phone="+971500002001",
        email="export1@example.com",
        current_job_title="6G Welder",
        preferred_country="Saudi Arabia",
        years_experience=6,
        passport_status="ready",
    )
    db_session.add(c1)
    await db_session.commit()
    await db_session.refresh(c1)

    app1 = Application(candidate_id=c1.id, application_status=ApplicationStatus.shortlisted, recruiter_assigned="Nouman")
    db_session.add(app1)
    await db_session.commit()

    response = await client.get("/api/admin/ats/applications/export?format=csv")
    assert response.status_code == 200
    assert "text/csv" in response.headers["content-type"]
    assert ".csv" in response.headers["content-disposition"]

    body = response.text
    assert "Candidate Name,Phone,WhatsApp,Email,Target Trade" in body
    assert "'=CMD_INJECTION" in body
    assert "'+971500002001" in body
    assert "6G Welder" in body
    assert "shortlisted" in body



@pytest.mark.asyncio
async def test_ats_export_excel_success(client, db_session):
    candidate = await create_candidate(db_session)
    app = Application(candidate_id=candidate.id, application_status=ApplicationStatus.new)
    db_session.add(app)
    await db_session.commit()

    response = await client.get("/api/admin/ats/applications/export?format=excel")
    assert response.status_code == 200
    assert "application/vnd.ms-excel" in response.headers["content-type"]
    assert ".xls" in response.headers["content-disposition"]

    body = response.text
    assert "<Workbook" in body
    assert "Document Candidate" in body



@pytest.mark.asyncio
async def test_ats_export_filtered_by_ids_and_status(client, db_session):
    c1 = await create_candidate(db_session)
    c2 = await create_candidate(db_session)
    app1 = Application(candidate_id=c1.id, application_status=ApplicationStatus.shortlisted)
    app2 = Application(candidate_id=c2.id, application_status=ApplicationStatus.new)
    db_session.add_all([app1, app2])
    await db_session.commit()
    await db_session.refresh(app1)
    await db_session.refresh(app2)

    res_status = await client.get("/api/admin/ats/applications/export?format=csv&status=shortlisted")
    assert res_status.status_code == 200
    lines_status = [line for line in res_status.text.strip().splitlines() if line]
    assert len(lines_status) == 2

    res_ids = await client.get(f"/api/admin/ats/applications/export?format=csv&application_ids={app2.id}")
    assert res_ids.status_code == 200
    lines_ids = [line for line in res_ids.text.strip().splitlines() if line]
    assert len(lines_ids) == 2
    assert "new" in lines_ids[1]



@pytest.mark.asyncio
async def test_ats_export_unauthenticated_returns_401(unauthenticated_client):
    response = await unauthenticated_client.get("/api/admin/ats/applications/export?format=csv")
    assert response.status_code == 401



@pytest.mark.asyncio
async def test_ats_multi_criteria_filters(client, db_session):
    from app.models.candidate import Candidate

    c1 = Candidate(
        full_name="Arif Welder KSA",
        phone="+919800000001",
        current_job_title="6G Pipe Welder",
        preferred_country="Saudi Arabia",
        years_experience=7,
        passport_status="ready",
    )
    c2 = Candidate(
        full_name="Ravi Welder Junior",
        phone="+919800000002",
        current_job_title="6G Pipe Welder",
        preferred_country="UAE",
        years_experience=2,
        passport_status="ecr",
    )
    c3 = Candidate(
        full_name="Suresh HVAC KSA",
        phone="+919800000003",
        current_job_title="HVAC Technician",
        preferred_country="Saudi Arabia",
        years_experience=8,
        passport_status="ready",
    )
    db_session.add_all([c1, c2, c3])
    await db_session.commit()
    for cand in (c1, c2, c3):
        await db_session.refresh(cand)

    db_session.add_all([
        Application(candidate_id=c1.id, application_status=ApplicationStatus.new),
        Application(candidate_id=c2.id, application_status=ApplicationStatus.new),
        Application(candidate_id=c3.id, application_status=ApplicationStatus.shortlisted),
    ])
    await db_session.commit()

    # Filter by trade + min_experience + destination + passport_status
    res = await client.get(
        "/api/admin/ats/applications?trade=Welder&min_experience=5&destination=Saudi Arabia&passport_status=ready"
    )
    assert res.status_code == 200
    data = res.json()["data"]
    assert len(data) == 1
    assert data[0]["candidate_name"] == "Arif Welder KSA"

    # Filter by min_experience=5 & destination=Saudi Arabia (matches c1 and c3)
    res_exp = await client.get("/api/admin/ats/applications?min_experience=5&destination=Saudi Arabia")
    assert res_exp.status_code == 200
    assert len(res_exp.json()["data"]) == 2

    # Filter by passport_status=ecr (matches c2)
    res_ecr = await client.get("/api/admin/ats/applications?passport_status=ecr")
    assert res_ecr.status_code == 200
    ecr_data = res_ecr.json()["data"]
    assert len(ecr_data) == 1
    assert ecr_data[0]["candidate_name"] == "Ravi Welder Junior"

    # Export respects multi-criteria filters
    res_export = await client.get(
        "/api/admin/ats/applications/export?format=csv&trade=HVAC&min_experience=5"
    )
    assert res_export.status_code == 200
    export_lines = [line for line in res_export.text.strip().splitlines() if line]
    assert len(export_lines) == 2
    assert "Suresh HVAC KSA" in export_lines[1]



@pytest.mark.asyncio
async def test_ats_negative_min_experience_returns_422(client):
    response = await client.get("/api/admin/ats/applications?min_experience=-1")
    assert response.status_code == 422



@pytest.mark.asyncio
async def test_ats_sorting_controls(client, db_session):
    from datetime import datetime, timedelta, timezone
    from app.models.candidate import Candidate

    c_zaid = Candidate(full_name="Zaid Khan", phone="+919800000011", years_experience=2)
    c_ali = Candidate(full_name="Ali Ahmed", phone="+919800000012", years_experience=10)
    c_babu = Candidate(full_name="Babu Nair", phone="+919800000013", years_experience=5)
    db_session.add_all([c_zaid, c_ali, c_babu])
    await db_session.commit()
    for cand in (c_zaid, c_ali, c_babu):
        await db_session.refresh(cand)

    base_time = datetime(2026, 11, 1, 10, 0, tzinfo=timezone.utc)
    db_session.add_all([
        Application(candidate_id=c_zaid.id, created_at=base_time),
        Application(candidate_id=c_ali.id, created_at=base_time + timedelta(hours=1)),
        Application(candidate_id=c_babu.id, created_at=base_time + timedelta(hours=2)),
    ])
    await db_session.commit()

    # Experience: highest to lowest
    res_exp = await client.get("/api/admin/ats/applications?sort_by=experience_desc")
    assert res_exp.status_code == 200
    assert [row["candidate_name"] for row in res_exp.json()["data"]] == ["Ali Ahmed", "Babu Nair", "Zaid Khan"]

    # Name: A to Z
    res_name_asc = await client.get("/api/admin/ats/applications?sort_by=name_asc")
    assert res_name_asc.status_code == 200
    assert [row["candidate_name"] for row in res_name_asc.json()["data"]] == ["Ali Ahmed", "Babu Nair", "Zaid Khan"]

    # Name: Z to A
    res_name_desc = await client.get("/api/admin/ats/applications?sort_by=name_desc")
    assert res_name_desc.status_code == 200
    assert [row["candidate_name"] for row in res_name_desc.json()["data"]] == ["Zaid Khan", "Babu Nair", "Ali Ahmed"]

    # Date: oldest first
    res_date_asc = await client.get("/api/admin/ats/applications?sort_by=date_asc")
    assert res_date_asc.status_code == 200
    assert [row["candidate_name"] for row in res_date_asc.json()["data"]] == ["Zaid Khan", "Ali Ahmed", "Babu Nair"]

    # Export respects sort_by
    res_export = await client.get("/api/admin/ats/applications/export?format=csv&sort_by=experience_desc")
    assert res_export.status_code == 200
    lines = [line for line in res_export.text.strip().splitlines() if line]
    assert "Ali Ahmed" in lines[1]
    assert "Zaid Khan" in lines[3]



@pytest.mark.asyncio
async def test_ats_invalid_sort_by_returns_422(client):
    response = await client.get("/api/admin/ats/applications?sort_by=invalid_sort")
    assert response.status_code == 422



@pytest.mark.asyncio
async def test_ats_comprehensive_profile_keyword_search(client, db_session):
    from app.models.candidate import Candidate
    from app.models.ats_note import ATSNote

    category = await seed_category(db_session)
    job = await seed_job(db_session, category)
    job.company_name = "Al-Bawani Contracting"
    await db_session.commit()
    await db_session.refresh(job)

    c1 = Candidate(
        full_name="Imran Profile",
        phone="+919800000021",
        cover_letter="Worked 6 years at Saudi Aramco Ras Tanura refinery",
    )
    c2 = Candidate(
        full_name="Karan Remarks",
        phone="+919800000022",
        current_job_title="Pipe Fabricator",
    )
    c3 = Candidate(
        full_name="Nadeem AuditNote",
        phone="+919800000023",
        current_job_title="Civil Foreman",
    )
    db_session.add_all([c1, c2, c3])
    await db_session.commit()
    for cand in (c1, c2, c3):
        await db_session.refresh(cand)

    app1 = Application(candidate_id=c1.id, application_status=ApplicationStatus.new)
    app2 = Application(
        candidate_id=c2.id,
        job_id=job.id,
        application_status=ApplicationStatus.shortlisted,
        interview_notes="Certified TIG Argon specialist",
    )
    app3 = Application(candidate_id=c3.id, application_status=ApplicationStatus.contacted)
    db_session.add_all([app1, app2, app3])
    await db_session.commit()
    await db_session.refresh(app3)

    note = ATSNote(
        application_id=app3.id,
        author_name="Nouman",
        note="Previously employed with Larsen & Toubro Qatar",
    )
    db_session.add(note)
    await db_session.commit()

    # Match via candidate cover_letter
    res_cover = await client.get("/api/admin/ats/applications?search=Aramco")
    assert res_cover.status_code == 200
    assert [r["candidate_name"] for r in res_cover.json()["data"]] == ["Imran Profile"]

    # Match via job company_name
    res_company = await client.get("/api/admin/ats/applications?search=Al-Bawani")
    assert res_company.status_code == 200
    assert [r["candidate_name"] for r in res_company.json()["data"]] == ["Karan Remarks"]

    # Match via application interview_notes
    res_notes = await client.get("/api/admin/ats/applications?search=Argon")
    assert res_notes.status_code == 200
    assert [r["candidate_name"] for r in res_notes.json()["data"]] == ["Karan Remarks"]

    # Match via ATSNote remark
    res_audit = await client.get("/api/admin/ats/applications?search=Larsen")
    assert res_audit.status_code == 200
    assert [r["candidate_name"] for r in res_audit.json()["data"]] == ["Nadeem AuditNote"]



@pytest.mark.asyncio
async def test_ats_quick_contact_log_success(client, db_session):
    from sqlalchemy import select
    from app.models.ats_note import ATSNote

    candidate = await create_candidate(db_session)
    application = Application(candidate_id=candidate.id, application_status=ApplicationStatus.new)
    db_session.add(application)
    await db_session.commit()
    await db_session.refresh(application)

    # 1. Auto-log on WhatsApp click (no explicit outcome)
    res_wa = await client.post(
        f"/api/admin/ats/applications/{application.id}/contact-log",
        json={"channel": "whatsapp"},
    )
    assert res_wa.status_code == 200
    wa_data = res_wa.json()["data"]
    assert wa_data["last_contact_channel"] == "whatsapp"
    assert wa_data["last_contact_outcome"] == "Outreach initiated"
    assert wa_data["last_contacted_at"] is not None

    # 2. One-click outcome log on Phone call
    res_phone = await client.post(
        f"/api/admin/ats/applications/{application.id}/contact-log",
        json={"channel": "phone", "outcome": "Callback requested", "author_name": "Nouman"},
    )
    assert res_phone.status_code == 200
    phone_data = res_phone.json()["data"]
    assert phone_data["last_contact_channel"] == "phone"
    assert phone_data["last_contact_outcome"] == "Callback requested"

    # Verify ATSNote was also created for explicit outcome
    notes_res = await db_session.execute(select(ATSNote).where(ATSNote.application_id == application.id))
    notes = notes_res.scalars().all()
    assert len(notes) == 1
    assert "Callback requested" in notes[0].note

    # Verify list endpoint returns last_contacted_* fields
    list_res = await client.get("/api/admin/ats/applications")
    assert list_res.status_code == 200
    listed = next(item for item in list_res.json()["data"] if item["id"] == str(application.id))
    assert listed["last_contact_channel"] == "phone"
    assert listed["last_contact_outcome"] == "Callback requested"
    assert listed["last_contacted_at"] is not None



@pytest.mark.asyncio
async def test_ats_quick_contact_log_unknown_application_returns_404(client):
    response = await client.post(
        f"/api/admin/ats/applications/{uuid.uuid4()}/contact-log",
        json={"channel": "phone", "outcome": "Interested"},
    )
    assert response.status_code == 404



@pytest.mark.asyncio
async def test_ats_quick_contact_log_invalid_channel_returns_422(client, db_session):
    candidate = await create_candidate(db_session)
    application = Application(candidate_id=candidate.id)
    db_session.add(application)
    await db_session.commit()
    await db_session.refresh(application)

    response = await client.post(
        f"/api/admin/ats/applications/{application.id}/contact-log",
        json={"channel": "sms_carrier_pigeon"},
    )
    assert response.status_code == 422



@pytest.mark.asyncio
async def test_ats_quick_contact_log_unauthenticated_returns_401(unauthenticated_client):
    response = await unauthenticated_client.post(
        f"/api/admin/ats/applications/{uuid.uuid4()}/contact-log",
        json={"channel": "whatsapp"},
    )
    assert response.status_code == 401



@pytest.mark.asyncio
async def test_ats_attention_alerts_and_filtering(client, db_session):
    from datetime import datetime, timedelta, timezone

    now = datetime.now(timezone.utc)
    c_stale = await create_candidate(db_session)
    c_recent_contact = await create_candidate(db_session)
    c_hired = await create_candidate(db_session)

    app_stale = Application(
        candidate_id=c_stale.id,
        application_status=ApplicationStatus.new,
        created_at=now - timedelta(days=8),
        updated_at=now - timedelta(days=8),
    )
    app_recent_contact = Application(
        candidate_id=c_recent_contact.id,
        application_status=ApplicationStatus.contacted,
        created_at=now - timedelta(days=10),
        updated_at=now - timedelta(days=10),
        last_contacted_at=now - timedelta(days=1),
    )
    app_hired = Application(
        candidate_id=c_hired.id,
        application_status=ApplicationStatus.hired,
        created_at=now - timedelta(days=20),
        updated_at=now - timedelta(days=20),
    )
    db_session.add_all([app_stale, app_recent_contact, app_hired])
    await db_session.commit()
    await db_session.refresh(app_stale)

    # Dashboard stats should count 1 needing attention
    dash_res = await client.get("/api/admin/dashboard")
    assert dash_res.status_code == 200
    assert dash_res.json()["data"]["needs_attention"] == 1

    # Filter list with needs_attention_only=true
    list_res = await client.get("/api/admin/ats/applications?needs_attention_only=true")
    assert list_res.status_code == 200
    items = list_res.json()["data"]
    assert len(items) == 1
    assert items[0]["id"] == str(app_stale.id)
    assert items[0]["needs_attention"] is True
    assert items[0]["days_inactive"] >= 8
    assert items[0]["attention_reason"]

    # Export respects needs_attention_only=true
    exp_res = await client.get("/api/admin/ats/applications/export?format=csv&needs_attention_only=true")
    assert exp_res.status_code == 200
    lines = [line for line in exp_res.text.strip().splitlines() if line]
    assert len(lines) == 2



@pytest.mark.asyncio
async def test_ats_quick_shortlist_and_reason_based_rejection(client, db_session):
    from sqlalchemy import select
    from app.models.ats_note import ATSNote

    candidate = await create_candidate(db_session)
    application = Application(candidate_id=candidate.id, application_status=ApplicationStatus.new)
    db_session.add(application)
    await db_session.commit()
    await db_session.refresh(application)

    # 1. Reason-based rejection
    res_reject = await client.patch(
        f"/api/admin/ats/applications/{application.id}",
        json={"application_status": "rejected", "rejection_reason": "Salary Mismatch"},
    )
    assert res_reject.status_code == 200
    rej_data = res_reject.json()["data"]
    assert rej_data["application_status"] == "rejected"
    assert rej_data["rejection_reason"] == "Salary Mismatch"

    # Verify ATSNote created
    notes_res = await db_session.execute(select(ATSNote).where(ATSNote.application_id == application.id))
    notes = notes_res.scalars().all()
    assert len(notes) == 1
    assert "Salary Mismatch" in notes[0].note

    # Verify list endpoint returns rejection_reason
    list_res = await client.get("/api/admin/ats/applications")
    assert list_res.status_code == 200
    listed = next(item for item in list_res.json()["data"] if item["id"] == str(application.id))
    assert listed["rejection_reason"] == "Salary Mismatch"

    # 2. Quick shortlist clears rejection_reason
    res_shortlist = await client.patch(
        f"/api/admin/ats/applications/{application.id}",
        json={"application_status": "shortlisted"},
    )
    assert res_shortlist.status_code == 200
    sl_data = res_shortlist.json()["data"]
    assert sl_data["application_status"] == "shortlisted"
    assert sl_data["rejection_reason"] is None



@pytest.mark.asyncio
async def test_ats_rejection_reason_too_long_returns_422(client, db_session):
    candidate = await create_candidate(db_session)
    application = Application(candidate_id=candidate.id)
    db_session.add(application)
    await db_session.commit()
    await db_session.refresh(application)

    response = await client.patch(
        f"/api/admin/ats/applications/{application.id}",
        json={"application_status": "rejected", "rejection_reason": "x" * 121},
    )
    assert response.status_code == 422



@pytest.mark.asyncio
async def test_list_ats_notes_chronological(client, db_session):
    from datetime import datetime, timedelta, timezone
    from app.models.ats_note import ATSNote

    candidate = await create_candidate(db_session)
    application = Application(candidate_id=candidate.id)
    db_session.add(application)
    await db_session.commit()
    await db_session.refresh(application)

    t0 = datetime(2026, 11, 20, 9, 0, tzinfo=timezone.utc)
    n1 = ATSNote(
        application_id=application.id,
        author_name="Nouman",
        note="[Salary] Expected SAR 3,200 + food",
        created_at=t0,
    )
    n2 = ATSNote(
        application_id=application.id,
        author_name="Sarah",
        note="[Medical] GAMCA fit certificate uploaded",
        created_at=t0 + timedelta(hours=2),
    )
    db_session.add_all([n1, n2])
    await db_session.commit()

    res = await client.get(f"/api/admin/ats/applications/{application.id}/notes")
    assert res.status_code == 200
    notes = res.json()["data"]
    assert len(notes) == 2
    assert notes[0]["author_name"] == "Sarah"
    assert notes[0]["note"] == "[Medical] GAMCA fit certificate uploaded"
    assert notes[1]["author_name"] == "Nouman"



@pytest.mark.asyncio
async def test_ats_dashboard_includes_trade_and_destination_distributions(client, db_session):
    cat_tech = await seed_category(db_session, slug="technical", name="Technical")
    cat_hosp = await seed_category(db_session, slug="hospitality", name="Hospitality")

    j_saudi = await seed_job(
        db_session,
        cat_tech,
        title="6G Pipe Welder",
        company_name="Al-Harbi",
        location_country="Saudi Arabia",
    )
    j_uae = await seed_job(
        db_session,
        cat_hosp,
        title="Line Cook",
        company_name="Dubai Hospitality",
        location_country="UAE",
    )

    c1 = Candidate(full_name="Cand Tech 1", phone="+919000000101", email="t1@example.com")
    c2 = Candidate(full_name="Cand Tech 2", phone="+919000000102", email="t2@example.com")
    c3 = Candidate(full_name="Cand Hosp 1", phone="+919000000103", email="h1@example.com")
    db_session.add_all([c1, c2, c3])
    await db_session.commit()
    await db_session.refresh(c1)
    await db_session.refresh(c2)
    await db_session.refresh(c3)
    db_session.add_all([
        Application(candidate_id=c1.id, job_id=j_saudi.id),
        Application(candidate_id=c2.id, job_id=j_saudi.id),
        Application(candidate_id=c3.id, job_id=j_uae.id),
    ])
    await db_session.commit()

    res = await client.get("/api/admin/dashboard")
    assert res.status_code == 200
    data = res.json()["data"]

    trade_dist = {item["label"]: item["count"] for item in data["trade_distribution"]}
    dest_dist = {item["label"]: item["count"] for item in data["destination_distribution"]}

    assert trade_dist["Technical"] == 2
    assert trade_dist["Hospitality"] == 1
    assert dest_dist["Saudi Arabia"] == 2
    assert dest_dist["UAE"] == 1



@pytest.mark.asyncio
async def test_ats_dashboard_includes_pipeline_funnel(client, db_session):
    c1 = Candidate(full_name="Funnel New", phone="+919000000201", email="fn1@example.com")
    c2 = Candidate(full_name="Funnel Short 1", phone="+919000000202", email="fs1@example.com")
    c3 = Candidate(full_name="Funnel Short 2", phone="+919000000203", email="fs2@example.com")
    c4 = Candidate(full_name="Funnel Interview", phone="+919000000204", email="fi1@example.com")
    c5 = Candidate(full_name="Funnel Medical", phone="+919000000205", email="fm1@example.com")
    c6 = Candidate(full_name="Funnel Hired", phone="+919000000206", email="fh1@example.com")
    db_session.add_all([c1, c2, c3, c4, c5, c6])
    await db_session.commit()
    for c in (c1, c2, c3, c4, c5, c6):
        await db_session.refresh(c)

    db_session.add_all([
        Application(candidate_id=c1.id, application_status=ApplicationStatus.new),
        Application(candidate_id=c2.id, application_status=ApplicationStatus.shortlisted),
        Application(candidate_id=c3.id, application_status=ApplicationStatus.shortlisted),
        Application(candidate_id=c4.id, application_status=ApplicationStatus.interview_scheduled),
        Application(candidate_id=c5.id, application_status=ApplicationStatus.medical_pending),
        Application(candidate_id=c6.id, application_status=ApplicationStatus.hired),
    ])
    await db_session.commit()

    res = await client.get("/api/admin/dashboard")
    assert res.status_code == 200
    funnel = res.json()["data"]["pipeline_funnel"]
    assert [s["key"] for s in funnel] == [
        "new_applied",
        "shortlisted",
        "interview_set",
        "medical_visa",
        "deployed",
    ]
    by_key = {s["key"]: s for s in funnel}
    assert by_key["new_applied"]["count"] == 1
    assert by_key["shortlisted"]["count"] == 2
    assert by_key["interview_set"]["count"] == 1
    assert by_key["medical_visa"]["count"] == 1
    assert by_key["deployed"]["count"] == 1
    assert by_key["shortlisted"]["is_bottleneck"] is True
    assert by_key["deployed"]["is_bottleneck"] is False



@pytest.mark.asyncio
async def test_list_ats_notes_unknown_application_returns_404(client):
    response = await client.get(f"/api/admin/ats/applications/{uuid.uuid4()}/notes")
    assert response.status_code == 404



@pytest.mark.asyncio
async def test_list_ats_notes_unauthenticated_returns_401(unauthenticated_client):
    response = await unauthenticated_client.get(f"/api/admin/ats/applications/{uuid.uuid4()}/notes")
    assert response.status_code == 401



@pytest.mark.asyncio
async def test_add_ats_note(client, db_session):
    candidate = await create_candidate(db_session)
    application = Application(candidate_id=candidate.id)
    db_session.add(application)
    await db_session.commit()
    await db_session.refresh(application)

    response = await client.post(f"/api/admin/ats/applications/{application.id}/notes", json={
        "author_name": "Nouman", "note": "Suitable for UAE hospital project."
    })
    assert response.status_code == 200
    assert response.json()["data"]["note"] == "Suitable for UAE hospital project."



@pytest.mark.asyncio
async def test_dashboard_counts(client, db_session):
    candidate = await create_candidate(db_session)
    db_session.add_all([
        Application(candidate_id=candidate.id, application_status=ApplicationStatus.new),
        Application(candidate_id=candidate.id, application_status=ApplicationStatus.shortlisted),
        Application(candidate_id=candidate.id, application_status=ApplicationStatus.visa_pending),
        Application(candidate_id=candidate.id, application_status=ApplicationStatus.hired),
    ])
    await db_session.commit()

    response = await client.get("/api/admin/dashboard")
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["total_applications"] == 4
    assert data["new_applications"] == 1
    assert data["shortlisted"] == 1
    assert data["visa_pending"] == 1
    assert data["hired"] == 1



@pytest.mark.asyncio
async def test_dynamic_logging_status_and_toggle(client):
    # Check default status
    res = await client.get("/api/admin/logging")
    assert res.status_code == 200
    assert res.json()["success"] is True
    assert "detailed_logs_enabled" in res.json()

    # Toggle off
    toggle_res = await client.post("/api/admin/logging/toggle", json={"enabled": False})
    assert toggle_res.status_code == 200
    assert toggle_res.json()["detailed_logs_enabled"] is False

    # Check status reflects disabled
    status_off = await client.get("/api/admin/logging")
    assert status_off.json()["detailed_logs_enabled"] is False

    # Toggle back on
    toggle_on = await client.post("/api/admin/logging/toggle", json={"enabled": True})
    assert toggle_on.status_code == 200
    assert toggle_on.json()["detailed_logs_enabled"] is True


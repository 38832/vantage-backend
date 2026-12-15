from datetime import datetime, timezone
import uuid

import pytest
from app.models.job import JobCategory, Job, JobStatus
from app.models.candidate import Candidate
from app.models.application import Application, ApplicationStatus
from tests.helpers import seed_category, seed_job, create_candidate

@pytest.mark.asyncio
async def test_admin_route_unauthenticated_returns_401(unauthenticated_client):
    response = await unauthenticated_client.get("/api/admin/ats/applications")
    assert response.status_code == 401
    assert "Authorization" in response.json()["detail"] or "Authentication required" in response.json()["detail"]



@pytest.mark.asyncio
async def test_admin_route_invalid_token_returns_401(unauthenticated_client):
    response = await unauthenticated_client.get(
        "/api/admin/ats/applications",
        headers={"Authorization": "Bearer invalid.jwt.token"}
    )
    assert response.status_code == 401



@pytest.mark.asyncio
async def test_admin_route_non_recruiter_role_returns_403(unauthenticated_client):
    from app.core.auth import create_access_token
    candidate_token = create_access_token({
        "sub": "candidate-99",
        "email": "applicant@example.com",
        "role": "candidate"
    })
    response = await unauthenticated_client.get(
        "/api/admin/ats/applications",
        headers={"Authorization": f"Bearer {candidate_token}"}
    )
    assert response.status_code == 403
    assert "role" in response.json()["detail"].lower()



@pytest.mark.asyncio
async def test_admin_route_with_recruiter_jwt_succeeds(unauthenticated_client, db_session):
    from app.core.auth import create_access_token
    recruiter_token = create_access_token({
        "sub": "recruiter-nouman",
        "email": "nouman@ugetjob.com",
        "role": "recruiter",
        "name": "Nouman Qureshi"
    })
    response = await unauthenticated_client.get(
        "/api/admin/ats/applications",
        headers={"Authorization": f"Bearer {recruiter_token}"}
    )
    assert response.status_code == 200
    assert response.json()["success"] is True

    # Test /api/admin/me
    me_res = await unauthenticated_client.get(
        "/api/admin/me",
        headers={"Authorization": f"Bearer {recruiter_token}"}
    )
    assert me_res.status_code == 200
    assert me_res.json()["data"]["role"] == "recruiter"



@pytest.mark.asyncio
async def test_auth_login_issues_token_for_supabase_staff_account(
    unauthenticated_client, monkeypatch
):
    from types import SimpleNamespace
    from app.api.routes import auth as auth_routes

    user = SimpleNamespace(
        id="admin-123",
        email="admin@example.com",
        app_metadata={"role": "admin"},
        user_metadata={"full_name": "Example Admin"},
    )
    auth_response = SimpleNamespace(
        user=user,
        session=SimpleNamespace(access_token="supabase-token"),
    )
    fake_client = SimpleNamespace(
        auth=SimpleNamespace(
            sign_in_with_password=lambda credentials: auth_response
        )
    )
    monkeypatch.setattr(auth_routes, "create_client", lambda url, key: fake_client)
    monkeypatch.setattr(auth_routes.settings, "supabase_url", "https://example.supabase.co")
    monkeypatch.setattr(auth_routes.settings, "supabase_key", "valid-test-key")

    response = await unauthenticated_client.post(
        "/api/auth/login",
        json={"email": "admin@example.com", "password": "valid-password"},
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["role"] == "admin"
    assert data["user"]["id"] == "admin-123"
    assert data["user"]["full_name"] == "Example Admin"

    verify_response = await unauthenticated_client.get(
        "/api/auth/verify",
        headers={"Authorization": f"Bearer {data['access_token']}"},
    )
    assert verify_response.status_code == 200
    assert verify_response.json()["data"]["role"] == "admin"

    admin_response = await unauthenticated_client.get(
        "/api/admin/me",
        headers={"Authorization": f"Bearer {data['access_token']}"},
    )
    assert admin_response.status_code == 200



@pytest.mark.asyncio
async def test_auth_login_rejects_invalid_credentials(unauthenticated_client, monkeypatch):
    from types import SimpleNamespace
    from supabase import AuthInvalidCredentialsError
    from app.api.routes import auth as auth_routes

    auth_routes._reset_cached_client()

    def reject_credentials(credentials):
        raise AuthInvalidCredentialsError("Invalid login credentials")

    fake_client = SimpleNamespace(
        auth=SimpleNamespace(sign_in_with_password=reject_credentials)
    )
    monkeypatch.setattr(auth_routes, "create_client", lambda url, key: fake_client)
    monkeypatch.setattr(auth_routes.settings, "supabase_url", "https://example.supabase.co")
    monkeypatch.setattr(auth_routes.settings, "supabase_key", "valid-test-key")

    response = await unauthenticated_client.post(
        "/api/auth/login",
        json={"email": "admin@example.com", "password": "wrong-password"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password."



@pytest.mark.asyncio
async def test_auth_login_does_not_trust_user_metadata_role(
    unauthenticated_client, monkeypatch
):
    from types import SimpleNamespace
    from app.api.routes import auth as auth_routes

    auth_routes._reset_cached_client()

    user = SimpleNamespace(
        id="user-123",
        email="user@example.com",
        app_metadata={},
        user_metadata={"role": "admin"},
    )
    auth_response = SimpleNamespace(
        user=user,
        session=SimpleNamespace(access_token="supabase-token"),
    )
    fake_client = SimpleNamespace(
        auth=SimpleNamespace(
            sign_in_with_password=lambda credentials: auth_response
        )
    )
    monkeypatch.setattr(auth_routes, "create_client", lambda url, key: fake_client)
    monkeypatch.setattr(auth_routes.settings, "supabase_url", "https://example.supabase.co")
    monkeypatch.setattr(auth_routes.settings, "supabase_key", "valid-test-key")

    response = await unauthenticated_client.post(
        "/api/auth/login",
        json={
            "email": "user@example.com",
            "password": "valid-password",
            "role": "admin",
        },
    )
    assert response.status_code == 403



@pytest.mark.asyncio
async def test_auth_login_requires_supabase_configuration(unauthenticated_client, monkeypatch):
    from app.api.routes import auth as auth_routes

    monkeypatch.setattr(auth_routes.settings, "supabase_url", "")
    monkeypatch.setattr(auth_routes.settings, "supabase_key", "")

    response = await unauthenticated_client.post(
        "/api/auth/login",
        json={"email": "admin@example.com", "password": "valid-password"},
    )
    assert response.status_code == 503



@pytest.mark.asyncio
async def test_demo_token_endpoint_is_removed(unauthenticated_client):
    response = await unauthenticated_client.post(
        "/api/auth/demo-token",
        json={"role": "admin"},
    )
    assert response.status_code == 404



def test_sanitize_payload_redacts_credentials_and_tokens():
    from app.core.logger import sanitize_payload

    data = {
        "email": "admin@example.com",
        "password": "SuperSecretPassword123!",
        "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.doNotLeakMe",
        "nested": {
            "api_key": "secret-api-key",
            "authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.token.part",
            "safe_number": 42,
            "items": ["safe_string", {"sub_password": "nested-secret"}],
        },
    }
    sanitized = sanitize_payload(data)

    assert sanitized["email"] == "admin@example.com"
    assert sanitized["password"] == "[REDACTED]"
    assert sanitized["access_token"] == "[REDACTED]"
    assert sanitized["nested"]["api_key"] == "[REDACTED]"
    assert sanitized["nested"]["authorization"] == "[REDACTED]"
    assert sanitized["nested"]["safe_number"] == 42
    assert sanitized["nested"]["items"][0] == "safe_string"
    assert sanitized["nested"]["items"][1]["sub_password"] == "[REDACTED]"
    # Verify original dictionary was not mutated
    assert data["password"] == "SuperSecretPassword123!"



def test_supabase_auth_client_caching_and_smart_key_resolution(monkeypatch):
    from types import SimpleNamespace
    from app.api.routes import auth as auth_routes

    auth_routes._reset_cached_client()

    create_client_calls = []

    def mock_create_client(url, key):
        create_client_calls.append((url, key))
        return SimpleNamespace(url=url, key=key)

    monkeypatch.setattr(auth_routes, "create_client", mock_create_client)
    monkeypatch.setattr(auth_routes.settings, "supabase_url", "https://example.supabase.co")
    # Simulate publishable key that should be bypassed when service role key is present
    monkeypatch.setattr(auth_routes.settings, "supabase_key", "sb_publishable_dummy_key")
    monkeypatch.setattr(auth_routes.settings, "supabase_service_role_key", "eyJ_service_role_secret")

    # 1. Calling get_supabase_auth_client should pick service role key directly
    client1 = auth_routes.get_supabase_auth_client()
    assert len(create_client_calls) == 1
    assert create_client_calls[0][1] == "eyJ_service_role_secret"

    # 2. Calling it again should return the exact cached instance without re-calling create_client
    client2 = auth_routes.get_supabase_auth_client()
    assert client2 is client1
    assert len(create_client_calls) == 1

    # Cleanup
    auth_routes._reset_cached_client()



@pytest.mark.asyncio
async def test_post_jobs_unauthenticated_returns_401(unauthenticated_client, db_session):
    category = await seed_category(db_session)
    response = await unauthenticated_client.post("/api/admin/jobs", json={
        "category_id": str(category.id),
        "title": "Unauthorized Vacancy",
        "company_name": "Rogue Corp",
        "location_country": "UAE",
        "job_description": "Should fail",
    })
    assert response.status_code == 401
    assert "authentication required" in response.json()["detail"].lower()



@pytest.mark.asyncio
async def test_post_jobs_candidate_role_returns_403(unauthenticated_client, db_session):
    from app.core.auth import create_access_token
    candidate_token = create_access_token({
        "sub": "candidate-123",
        "email": "candidate@example.com",
        "role": "candidate",
    })
    category = await seed_category(db_session)
    response = await unauthenticated_client.post(
        "/api/admin/jobs",
        json={
            "category_id": str(category.id),
            "title": "Unauthorized Vacancy",
            "company_name": "Rogue Corp",
            "location_country": "UAE",
            "job_description": "Should fail",
        },
        headers={"Authorization": f"Bearer {candidate_token}"}
    )
    assert response.status_code == 403
    assert "access denied" in response.json()["detail"].lower()



@pytest.mark.asyncio
async def test_post_jobs_admin_role_succeeds(unauthenticated_client, db_session):
    from app.core.auth import create_access_token
    admin_token = create_access_token({
        "sub": "admin-123",
        "email": "recruiter@ugetjob.com",
        "role": "recruiter",
    })
    category = await seed_category(db_session)
    response = await unauthenticated_client.post(
        "/api/admin/jobs",
        json={
            "category_id": str(category.id),
            "title": "Certified Crane Operator",
            "company_name": "Gulf Heavy Logistics",
            "location_country": "Qatar",
            "location_city": "Doha",
            "job_description": "Heavy machinery operation.",
            "salary": "QAR 4500",
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["data"]["title"] == "Certified Crane Operator"
    assert body["data"]["status"] == "published"



@pytest.mark.asyncio
async def test_post_admin_jobs_succeeds(unauthenticated_client, db_session):
    from app.core.auth import create_access_token
    admin_token = create_access_token({
        "sub": "admin-999",
        "email": "admin@ugetjob.com",
        "role": "admin",
    })
    category = await seed_category(db_session)
    response = await unauthenticated_client.post(
        "/api/admin/jobs",
        json={
            "category_id": str(category.id),
            "title": "Substation Engineer",
            "company_name": "Saudi Electricity Co.",
            "location_country": "Saudi Arabia",
            "job_description": "High voltage substation testing.",
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["data"]["title"] == "Substation Engineer"



@pytest.mark.asyncio
async def test_get_candidate_resumes_unauthenticated_returns_401(unauthenticated_client, db_session):
    candidate = await create_candidate(db_session)
    response = await unauthenticated_client.get(f"/api/applications/candidates/{candidate.id}/resumes")
    assert response.status_code == 401
    assert "authentication required" in response.json()["detail"].lower()



@pytest.mark.asyncio
async def test_get_candidate_resumes_candidate_role_returns_403(unauthenticated_client, db_session):
    from app.core.auth import create_access_token
    candidate_token = create_access_token({
        "sub": "cand-user-1",
        "email": "cand@example.com",
        "role": "candidate",
    })
    candidate = await create_candidate(db_session)
    response = await unauthenticated_client.get(
        f"/api/applications/candidates/{candidate.id}/resumes",
        headers={"Authorization": f"Bearer {candidate_token}"}
    )
    assert response.status_code == 403
    assert "access denied" in response.json()["detail"].lower()


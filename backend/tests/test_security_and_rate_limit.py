from datetime import datetime, timezone
import uuid

import pytest
from app.models.job import JobCategory, Job, JobStatus
from app.models.candidate import Candidate
from app.models.application import Application, ApplicationStatus
from tests.helpers import seed_category, seed_job, create_candidate

@pytest.mark.asyncio
async def test_cors_strict_policy(unauthenticated_client):
    # 1. Untrusted multi-tenant origins (malicious Vercel/Render instances) must be rejected
    untrusted_origins = [
        "https://attacker.vercel.app",
        "https://evil-phishing.onrender.com",
        "https://random-tenant.vercel.app",
        "https://not-ugetjob.com",
    ]
    for origin in untrusted_origins:
        res = await unauthenticated_client.options(
            "/api/health",
            headers={
                "Origin": origin,
                "Access-Control-Request-Method": "GET",
            }
        )
        assert res.headers.get("access-control-allow-origin") != origin, f"Origin {origin} should not be allowed"

    # 2. Trusted origins must be permitted
    trusted_origins = [
        "https://ugetjob365.com",
        "https://www.ugetjob365.com",
        "https://ugetjob.com",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]
    for origin in trusted_origins:
        res = await unauthenticated_client.options(
            "/api/health",
            headers={
                "Origin": origin,
                "Access-Control-Request-Method": "GET",
            }
        )
        assert res.headers.get("access-control-allow-origin") == origin, f"Origin {origin} should be allowed"



@pytest.mark.asyncio
async def test_quick_apply_phone_matching_prevents_idor_overwrite(client, db_session):
    # Initial application creates candidate profile
    res1 = await client.post("/api/applications/quick-apply", json={
        "full_name": "Original Name",
        "phone": "+971551122334",
        "email": "original@example.com",
        "current_job_title": "Senior MEP Engineer",
        "years_experience": 8,
        "consent_to_contact": True,
    })
    assert res1.status_code == 200
    cand_id = res1.json()["data"]["candidate_id"]

    # Second application from another entity trying to overwrite name/email/experience with same phone
    res2 = await client.post("/api/applications/quick-apply", json={
        "full_name": "Attacker Impersonator",
        "phone": "+971551122334",
        "email": "hacked@example.com",
        "current_job_title": "Fake Title",
        "years_experience": 1,
        "consent_to_contact": True,
    })
    assert res2.status_code == 200
    assert res2.json()["data"]["candidate_id"] == cand_id

    # Verify candidate identity in DB was not hijacked
    cand_in_db = await db_session.get(Candidate, uuid.UUID(cand_id))
    assert cand_in_db.full_name == "Original Name"
    assert cand_in_db.email == "original@example.com"
    assert cand_in_db.current_job_title == "Senior MEP Engineer"
    assert cand_in_db.years_experience == 8



@pytest.mark.asyncio
async def test_quick_apply_does_not_leak_or_overwrite_existing_candidate_resume(client, db_session):
    # Legitimate applicant submits with private Drive resume
    res1 = await client.post("/api/applications/quick-apply", json={
        "full_name": "Private Candidate",
        "phone": "+971509988776",
        "email": "private@example.com",
        "resume_link": "https://drive.google.com/file/d/VICTIM_PRIVATE_CV/view",
        "consent_to_contact": True,
    })
    assert res1.status_code == 200
    cand_id = res1.json()["data"]["candidate_id"]
    assert res1.json()["data"]["resume_url"] == "https://drive.google.com/file/d/VICTIM_PRIVATE_CV/view"

    # Attacker queries quick-apply with victim's phone number and NO resume link
    res_probe = await client.post("/api/applications/quick-apply", json={
        "full_name": "Probing Attacker",
        "phone": "+971509988776",
        "consent_to_contact": True,
    })
    assert res_probe.status_code == 200
    # Response MUST NOT leak victim's stored resume URL
    assert res_probe.json()["data"]["resume_url"] is None
    assert res_probe.json()["data"]["resume_source"] is None

    # Attacker attempts to overwrite canonical resume with attacker link
    res_overwrite = await client.post("/api/applications/quick-apply", json={
        "full_name": "Attacker",
        "phone": "+971509988776",
        "resume_link": "https://attacker.com/malicious.pdf",
        "consent_to_contact": True,
    })
    assert res_overwrite.status_code == 200
    # Returned URL matches attacker's current submission
    assert res_overwrite.json()["data"]["resume_url"] == "https://attacker.com/malicious.pdf"

    # Verify canonical resume in Candidate table remains unchanged
    cand = await db_session.get(Candidate, uuid.UUID(cand_id))
    assert cand.resume_url == "https://drive.google.com/file/d/VICTIM_PRIVATE_CV/view"



@pytest.mark.asyncio
async def test_quick_apply_rejects_disallowed_url_schemes_xss(client):
    # Test javascript: pseudo-protocol scheme is rejected
    res_xss = await client.post("/api/applications/quick-apply", json={
        "full_name": "XSS Attacker",
        "phone": "+971501112244",
        "resume_link": "javascript:alert(document.cookie)",
        "consent_to_contact": True,
    })
    assert res_xss.status_code == 422
    assert "scheme" in str(res_xss.json()).lower()

    # Test data: scheme is rejected
    res_data = await client.post("/api/applications/quick-apply", json={
        "full_name": "XSS Attacker",
        "phone": "+971501112245",
        "drive_link": "data:text/html,<script>alert(1)</script>",
        "consent_to_contact": True,
    })
    assert res_data.status_code == 422

    # Test vbscript: scheme is rejected
    res_vb = await client.post("/api/applications/quick-apply", json={
        "full_name": "XSS Attacker",
        "phone": "+971501112246",
        "resume_url": "vbscript:msgbox(1)",
        "consent_to_contact": True,
    })
    assert res_vb.status_code == 422

    # Test valid https url is accepted
    res_valid = await client.post("/api/applications/quick-apply", json={
        "full_name": "Valid Applicant",
        "phone": "+971501112247",
        "resume_link": "https://drive.google.com/file/d/valid-cv/view",
        "consent_to_contact": True,
    })
    assert res_valid.status_code == 200
    assert res_valid.json()["data"]["resume_url"] == "https://drive.google.com/file/d/valid-cv/view"



@pytest.mark.asyncio
async def test_quick_apply_multipart_rejects_disallowed_url_schemes(client):
    # Test multipart endpoint rejects javascript: scheme in drive_link
    res_xss = await client.post(
        "/api/applications/quick-apply-multipart",
        data={
            "full_name": "Multipart XSS Attacker",
            "phone": "+971501112248",
            "drive_link": "javascript:alert(1)",
        }
    )
    assert res_xss.status_code == 422
    assert "scheme" in str(res_xss.json()).lower()

    # Test multipart endpoint rejects data: scheme
    res_data = await client.post(
        "/api/applications/quick-apply-multipart",
        data={
            "full_name": "Multipart XSS Attacker",
            "phone": "+971501112249",
            "drive_link": "data:text/html,<script>alert(1)</script>",
        }
    )
    assert res_data.status_code == 422

    # Test multipart endpoint rejects protocol-relative URL
    res_proto = await client.post(
        "/api/applications/quick-apply-multipart",
        data={
            "full_name": "Multipart Attacker",
            "phone": "+971501112250",
            "drive_link": "//evil.com/payload",
        }
    )
    assert res_proto.status_code == 422

    # Test multipart endpoint accepts valid https URL
    res_valid = await client.post(
        "/api/applications/quick-apply-multipart",
        data={
            "full_name": "Valid Multipart",
            "phone": "+971501112251",
            "drive_link": "https://drive.google.com/file/d/valid-cv-multipart/view",
        }
    )
    assert res_valid.status_code == 200
    assert res_valid.json()["data"]["resume_url"] == "https://drive.google.com/file/d/valid-cv-multipart/view"



@pytest.mark.asyncio
async def test_file_upload_rejects_spoofed_magic_bytes_and_invalid_extensions(client):
    # 1. Attacker attempts uploading an executable with a .pdf extension (spoofed MIME)
    res_spoof = await client.post(
        "/api/applications/quick-apply-multipart",
        data={
            "full_name": "Malicious Uploader",
            "phone": "+971501119901",
        },
        files={"resume": ("malicious.pdf", b"MZ\x90\x00\x03\x00\x00\x00FakePEHeader", "application/pdf")}
    )
    assert res_spoof.status_code == 422
    assert "signature does not match" in res_spoof.json()["detail"].lower()

    # 2. Attacker attempts uploading disallowed extension (.sh, .exe, .html)
    res_ext = await client.post(
        "/api/applications/quick-apply-multipart",
        data={
            "full_name": "Script Uploader",
            "phone": "+971501119902",
        },
        files={"resume": ("exploit.sh", b"#!/bin/bash\nrm -rf /", "application/x-sh")}
    )
    assert res_ext.status_code == 422
    assert "not permitted" in res_ext.json()["detail"].lower()

    # 3. Attacker attempts uploading an empty file
    res_empty = await client.post(
        "/api/applications/quick-apply-multipart",
        data={
            "full_name": "Empty Uploader",
            "phone": "+971501119903",
        },
        files={"resume": ("empty.pdf", b"", "application/pdf")}
    )
    assert res_empty.status_code == 422
    assert "empty" in res_empty.json()["detail"].lower()

    # 4. Valid DOCX file upload with PK\x03\x04 zip header succeeds
    res_docx = await client.post(
        "/api/applications/quick-apply-multipart",
        data={
            "full_name": "DOCX Candidate",
            "phone": "+971501119904",
        },
        files={"resume": ("resume.docx", b"PK\x03\x04\x14\x00FakeDocxZipStream", "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
    )
    assert res_docx.status_code == 200
    assert res_docx.json()["data"]["resume_source"] == "uploaded_file"



@pytest.mark.asyncio
async def test_file_upload_rejects_oversized_payload(client):
    from app.core.file_validator import MAX_UPLOAD_SIZE_BYTES
    # Generate payload exceeding MAX_UPLOAD_SIZE_BYTES (10MB + 1KB) with valid PDF header
    oversized_bytes = b"%PDF-1.4" + (b"A" * (MAX_UPLOAD_SIZE_BYTES + 1024))
    res_oversized = await client.post(
        "/api/applications/quick-apply-multipart",
        data={
            "full_name": "Oversized Candidate",
            "phone": "+971501119905",
        },
        files={"resume": ("huge.pdf", oversized_bytes, "application/pdf")}
    )
    assert res_oversized.status_code == 413
    assert "exceeds maximum allowed size" in res_oversized.json()["detail"].lower()



@pytest.mark.asyncio
async def test_file_upload_sanitizes_path_traversal_filenames(client):
    # Upload with directory traversal and control characters in filename
    res_traversal = await client.post(
        "/api/applications/quick-apply-multipart",
        data={
            "full_name": "Traversal Candidate",
            "phone": "+971501119906",
        },
        files={"resume": ("../../../../etc/passwd\x00.pdf", b"%PDF-1.4 valid content", "application/pdf")}
    )
    assert res_traversal.status_code == 200
    # Query resumes to verify stored filename is sanitized
    cand_id = res_traversal.json()["data"]["candidate_id"]
    resumes_resp = await client.get(f"/api/applications/candidates/{cand_id}/resumes")
    assert resumes_resp.status_code == 200
    stored_name = resumes_resp.json()["data"][0]["original_filename"]
    assert ".." not in stored_name
    assert "/" not in stored_name
    assert "\x00" not in stored_name
    assert stored_name.endswith(".pdf")



@pytest.mark.asyncio
async def test_supporting_document_upload_validates_magic_bytes(client, db_session):
    application = Application(
        candidate_id=(await create_candidate(db_session)).id,
        application_status=ApplicationStatus.new
    )
    db_session.add(application)
    await db_session.commit()
    await db_session.refresh(application)

    # Reject executable disguised as passport.pdf
    res_bad = await client.post(
        f"/api/applications/{application.id}/documents",
        data={"document_type": "passport"},
        files={"file": ("passport.pdf", b"MZThisIsNotAPdf", "application/pdf")}
    )
    assert res_bad.status_code == 422
    assert "signature does not match" in res_bad.json()["detail"].lower()

    # Accept valid image upload (JPEG)
    res_good = await client.post(
        f"/api/applications/{application.id}/documents",
        data={"document_type": "passport"},
        files={"file": ("passport.jpg", b"\xff\xd8\xff\xe0\x00\x10JFIFValidJpeg", "image/jpeg")}
    )
    assert res_good.status_code == 200
    assert res_good.json()["data"]["document_type"] == "passport"



@pytest.mark.asyncio
async def test_public_api_rate_limiting_enforcement(client):
    from app.core.rate_limiter import public_submission_limiter

    # Reset limiter for test isolation
    public_submission_limiter.reset()

    # 1. First 10 requests within window succeed
    for i in range(10):
        res = await client.post(
            "/api/inquiries/service",
            json={
                "service_type": "Recruitment",
                "company_name": f"Test Corp {i}",
                "contact_name": "Test Contact",
                "email": f"test{i}@example.com",
                "phone": "+971501110000",
            },
            headers={"X-Forwarded-For": "203.0.113.195"}
        )
        assert res.status_code == 200, f"Request {i+1} should succeed"

    # 2. 11th request from the same IP is blocked with HTTP 429 and Retry-After header
    res_blocked = await client.post(
        "/api/inquiries/service",
        json={
            "service_type": "Recruitment",
            "company_name": "Spam Corp",
            "contact_name": "Spammer",
            "email": "spam@example.com",
            "phone": "+971501110000",
        },
        headers={"X-Forwarded-For": "203.0.113.195"}
    )
    assert res_blocked.status_code == 429
    assert "too many requests" in res_blocked.json()["detail"].lower()
    assert "retry-after" in res_blocked.headers

    # 3. A different IP address is NOT affected by the first IP's rate limit
    res_other_ip = await client.post(
        "/api/inquiries/service",
        json={
            "service_type": "Recruitment",
            "company_name": "Innocent Corp",
            "contact_name": "Legit Contact",
            "email": "legit@example.com",
            "phone": "+971501110001",
        },
        headers={"X-Forwarded-For": "198.51.100.42"}
    )
    assert res_other_ip.status_code == 200

    # 4. Unit validation for IP parsing and LRU bounded cache
    from app.core.rate_limiter import InMemoryRateLimiter
    bounded_limiter = InMemoryRateLimiter(requests_limit=2, window_seconds=60, max_tracked_ips=2)
    assert bounded_limiter._is_valid_ip("198.51.100.42") is True
    assert bounded_limiter._is_valid_ip("invalid-ip-string") is False
    assert bounded_limiter._is_valid_ip("1.2.3.4.5") is False



def test_production_secrets_validation():
    from app.core.config import Settings
    from pydantic import ValidationError

    # 1. Rejects weak placeholder JWT secret even in development
    with pytest.raises(ValidationError, match="JWT_SECRET cannot be a known default placeholder"):
        Settings(jwt_secret="replace-with-a-long-random-secret")

    # 2. In production, rejects short or default secrets
    with pytest.raises(ValidationError, match="In production, SECRET_KEY must be configured"):
        Settings(
            environment="production",
            jwt_secret="a_sufficiently_long_random_jwt_secret_value_12345",
            secret_key="secret-key-change-me"
        )

    # 3. In production, rejects short JWT secret (< 32 chars)
    with pytest.raises(ValidationError, match="at least 32 characters"):
        Settings(
            environment="production",
            jwt_secret="too_short_secret",
            secret_key="a_strong_production_secret_key_value"
        )

    # 4. Valid strong production configuration succeeds
    prod_settings = Settings(
        environment="production",
        jwt_secret="a_cryptographically_strong_production_jwt_secret_value_with_high_entropy_12345",
        secret_key="a_cryptographically_strong_production_session_secret_key_12345",
        supabase_service_role_key="eyJh_valid_service_role_key_value"
    )
    assert prod_settings.environment == "production"



@pytest.mark.asyncio
async def test_security_headers_present_on_every_response(client):
    """SEC-08: Every API response must include defense-in-depth headers."""
    response = await client.get("/api/health")
    assert response.status_code == 200

    # Clickjacking prevention
    assert response.headers["x-frame-options"] == "DENY"
    # MIME-sniff prevention
    assert response.headers["x-content-type-options"] == "nosniff"
    # Legacy XSS auditor disabled (rely on CSP)
    assert response.headers["x-xss-protection"] == "0"
    # Referrer policy
    assert response.headers["referrer-policy"] == "strict-origin-when-cross-origin"
    # Permissions policy blocks sensitive APIs
    assert "camera=()" in response.headers["permissions-policy"]
    assert "microphone=()" in response.headers["permissions-policy"]
    # Content-Security-Policy present and restrictive
    csp = response.headers["content-security-policy"]
    assert "default-src 'self'" in csp
    assert "frame-ancestors 'none'" in csp



@pytest.mark.asyncio
async def test_security_headers_on_error_responses(unauthenticated_client):
    """SEC-08: Security headers must be present even on 401/404 error responses."""
    # 401 — admin route without token
    res_401 = await unauthenticated_client.get("/api/admin/ats/applications")
    assert res_401.status_code == 401
    assert res_401.headers["x-frame-options"] == "DENY"
    assert res_401.headers["x-content-type-options"] == "nosniff"

    # 404 — non-existent route
    res_404 = await unauthenticated_client.get(f"/api/jobs/{uuid.uuid4()}")
    assert res_404.status_code == 404
    assert res_404.headers["x-frame-options"] == "DENY"
    assert "content-security-policy" in res_404.headers



def test_production_rejects_mock_storage():
    from pydantic import ValidationError
    from app.core.config import Settings

    with pytest.raises(ValidationError, match="MOCK_STORAGE cannot be enabled in production"):
        Settings(
            environment="production",
            mock_storage=True,
            jwt_secret="a_cryptographically_strong_production_jwt_secret_value_with_high_entropy_12345",
            secret_key="a_cryptographically_strong_production_session_secret_key_12345",
            supabase_service_role_key="eyJh_valid_service_role_key_value",
        )



@pytest.mark.asyncio
async def test_rate_limiter_shares_state_across_worker_instances(db_session):
    from starlette.requests import Request
    from fastapi import HTTPException
    from app.core.rate_limiter import DatabaseRateLimiter

    worker_1 = DatabaseRateLimiter(requests_limit=3, window_seconds=60, namespace="multi_worker_test")
    worker_2 = DatabaseRateLimiter(requests_limit=3, window_seconds=60, namespace="multi_worker_test")

    scope = {
        "type": "http",
        "method": "POST",
        "path": "/api/inquiries/service",
        "headers": [(b"x-forwarded-for", b"203.0.113.77")],
        "client": ("127.0.0.1", 12345),
    }
    req = Request(scope)

    # 2 requests hit worker 1, 1 hits worker 2 -> total 3 allowed
    await worker_1.check_rate_limit(req, db=db_session)
    await worker_1.check_rate_limit(req, db=db_session)
    await worker_2.check_rate_limit(req, db=db_session)

    # 4th request hits worker 2 -> blocked because DB state is shared
    with pytest.raises(HTTPException) as exc_info:
        await worker_2.check_rate_limit(req, db=db_session)
    assert exc_info.value.status_code == 429
    assert "retry-after" in {k.lower() for k in exc_info.value.headers.keys()}



@pytest.mark.asyncio
async def test_quick_apply_multipart_reuses_candidate_without_idor_overwrite(client, db_session):
    res1 = await client.post(
        "/api/applications/quick-apply",
        json={
            "full_name": "Original Multipart Protected",
            "phone": "+971503332211",
            "email": "protected@example.com",
            "resume_link": "https://drive.google.com/file/d/ORIGINAL_RESUME/view",
            "consent_to_contact": True,
        },
    )
    assert res1.status_code == 200
    cand_id = res1.json()["data"]["candidate_id"]

    res2 = await client.post(
        "/api/applications/quick-apply-multipart",
        data={
            "full_name": "Impersonator Name",
            "phone": "+971503332211",
            "email": "attacker@example.com",
            "consent_to_contact": "true",
        },
        files={"resume": ("fake.pdf", b"%PDF-1.4 attacker", "application/pdf")},
    )
    assert res2.status_code == 200, res2.text
    assert res2.json()["data"]["candidate_id"] == cand_id

    cand = await db_session.get(Candidate, uuid.UUID(cand_id))
    assert cand.full_name == "Original Multipart Protected"
    assert cand.email == "protected@example.com"
    assert cand.resume_url == "https://drive.google.com/file/d/ORIGINAL_RESUME/view"


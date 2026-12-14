import uuid
from datetime import datetime, timezone
from typing import Optional, List
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, status, Request
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.api.deps import get_db, get_current_admin, AdminUser
from app.models.candidate import Candidate, CandidateResume, ResumeSource
from app.models.application import Application, ApplicationStatus
from app.models.document import ApplicationDocument
from app.models.job import Job
from app.schemas.response import ApiResponse
from app.schemas.application import CandidateApplicationCreate, CandidateResumeOut
from app.services.supabase_storage import supabase_storage, StorageUploadError
from app.core.file_validator import validate_uploaded_file, MAX_UPLOAD_SIZE_BYTES
from app.core.rate_limiter import public_submission_limiter
from app.core.logger import log_mutation_details, log_query_details

router = APIRouter()


async def _verify_job_exists(db: AsyncSession, job_id: Optional[uuid.UUID]) -> None:
    """Raise 404 if a job_id is supplied but does not exist."""
    if not job_id:
        return
    job_check = await db.execute(select(Job.id).where(Job.id == job_id))
    if not job_check.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found",
        )


async def _get_or_create_candidate(
    db: AsyncSession,
    payload: CandidateApplicationCreate,
    effective_resume_url: Optional[str],
    effective_source: ResumeSource,
) -> tuple[Candidate, bool, bool]:
    """
    Find an existing candidate by phone or create a new one.
    Preserves SEC-05 IDOR mitigation: existing candidate identity and canonical resume
    are never overwritten by unauthenticated public submissions.
    """
    cand_res = await db.execute(select(Candidate).where(Candidate.phone == payload.phone))
    candidate = cand_res.scalar_one_or_none()
    cand_had_prior_resume = bool(candidate.has_resume or candidate.resume_url) if candidate else False

    job_title = payload.current_job_title or payload.current_role
    has_resume = bool(effective_resume_url)

    if not candidate:
        candidate = Candidate(
            full_name=payload.full_name,
            email=payload.email,
            phone=payload.phone,
            whatsapp=payload.whatsapp or payload.phone,
            nationality=payload.nationality,
            current_country=payload.current_country,
            current_city=payload.current_city,
            passport_status=payload.passport_status,
            passport_number=payload.passport_number,
            passport_expiry=payload.passport_expiry,
            years_experience=payload.years_experience or 0,
            current_job_title=job_title,
            current_salary=payload.current_salary,
            preferred_country=payload.preferred_country,
            preferred_city=payload.preferred_city,
            preferred_job_category=payload.preferred_job_category,
            visa_status=payload.visa_status,
            notice_period=payload.notice_period,
            willing_to_relocate=payload.willing_to_relocate,
            has_resume=has_resume,
            resume_url=effective_resume_url,
            resume_source=effective_source if has_resume else ResumeSource.drive_link,
            cover_letter=payload.cover_letter,
            consent_to_contact=payload.consent_to_contact,
        )
        db.add(candidate)
        await db.flush()
        return candidate, True, False

    if effective_resume_url and not candidate.resume_url:
        candidate.resume_url = effective_resume_url
        candidate.has_resume = True
        candidate.resume_source = effective_source
    if job_title and not candidate.current_job_title:
        candidate.current_job_title = job_title
    if payload.years_experience is not None and not candidate.years_experience:
        candidate.years_experience = payload.years_experience

    return candidate, False, cand_had_prior_resume


async def _ensure_no_duplicate_application(
    db: AsyncSession,
    candidate_id: uuid.UUID,
    job_id: Optional[uuid.UUID],
) -> None:
    """Reject duplicate applications for the same (candidate_id, job_id) pair."""
    if not job_id:
        return
    existing = await db.execute(
        select(Application.id)
        .where(Application.candidate_id == candidate_id, Application.job_id == job_id)
        .limit(1)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You have already applied for this job.",
        )


def _add_drive_resume_record(
    db: AsyncSession,
    candidate_id: uuid.UUID,
    resume_url: str,
    source: ResumeSource,
    is_primary: bool,
) -> None:
    db.add(
        CandidateResume(
            candidate_id=candidate_id,
            original_filename="Google_Drive_Resume_Link",
            storage_bucket="external",
            storage_path=resume_url,
            mime_type="text/uri-list",
            file_size_bytes=0,
            source=source,
            drive_link=resume_url,
            is_primary=is_primary,
            uploaded_at=datetime.now(timezone.utc),
        )
    )


def _log_application_submission(
    candidate: Candidate,
    application: Application,
    is_new_candidate: bool,
    source_channel: str,
) -> None:
    log_mutation_details(
        entity_name="Candidate",
        entity_id=candidate.id,
        operation="INSERT" if is_new_candidate else "UPDATE",
        changes={
            "full_name": candidate.full_name,
            "phone": candidate.phone,
            "job_title": candidate.current_job_title,
            "resume_source": candidate.resume_source.value,
            "has_resume": candidate.has_resume,
            "resume_file_name": candidate.resume_file_name,
        },
    )
    log_mutation_details(
        entity_name="Application",
        entity_id=application.id,
        operation="INSERT",
        changes={
            "candidate_id": str(candidate.id),
            "job_id": str(application.job_id) if application.job_id else None,
            "source_channel": source_channel,
            "status": application.application_status.value,
        },
    )


@router.post("/applications/quick-apply")
async def quick_apply(
    payload: CandidateApplicationCreate,
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """
    Standard JSON candidate quick-apply route supporting Drive links and external URLs
    """
    await public_submission_limiter.check_rate_limit(request, db=db)
    await _verify_job_exists(db, payload.job_id)

    effective_resume_url = payload.drive_link or payload.resume_url
    effective_source = payload.resume_source or ResumeSource.drive_link

    candidate, is_new_candidate, cand_had_prior_resume = await _get_or_create_candidate(
        db=db,
        payload=payload,
        effective_resume_url=effective_resume_url,
        effective_source=effective_source,
    )
    await _ensure_no_duplicate_application(db, candidate.id, payload.job_id)

    if effective_resume_url:
        _add_drive_resume_record(
            db=db,
            candidate_id=candidate.id,
            resume_url=effective_resume_url,
            source=effective_source,
            is_primary=not cand_had_prior_resume,
        )

    application = Application(
        candidate_id=candidate.id,
        job_id=payload.job_id,
        source_channel="quick_apply",
        application_status=ApplicationStatus.new,
        document_status="pending" if not effective_resume_url else "ready",
        notes=f"Applied online for overseas placement. Target: {payload.preferred_country or 'GCC'}",
    )
    db.add(application)
    await db.commit()
    await db.refresh(application)

    _log_application_submission(candidate, application, is_new_candidate, "quick_apply")

    # Prevent leaking previously stored candidate resume URLs in the public response
    return ApiResponse.ok({
        "application_id": str(application.id),
        "candidate_id": str(candidate.id),
        "status": application.application_status.value,
        "resume_url": effective_resume_url,
        "resume_source": effective_source.value if effective_resume_url else None,
        "message": "Application submitted successfully. Our recruitment team will review your profile.",
    })


@router.post("/applications/quick-apply-multipart")
async def quick_apply_multipart(
    request: Request,
    full_name: str = Form(...),
    phone: str = Form(...),
    email: Optional[str] = Form(None),
    whatsapp: Optional[str] = Form(None),
    job_id: Optional[str] = Form(None),
    nationality: Optional[str] = Form(None),
    current_country: Optional[str] = Form(None),
    current_city: Optional[str] = Form(None),
    passport_status: Optional[str] = Form("ready"),
    passport_number: Optional[str] = Form(None),
    years_experience: Optional[int] = Form(0),
    current_job_title: Optional[str] = Form(None),
    current_role: Optional[str] = Form(None),
    drive_link: Optional[str] = Form(None),
    resume_source: Optional[str] = Form(None),
    preferred_country: Optional[str] = Form(None),
    preferred_job_category: Optional[str] = Form(None),
    visa_status: Optional[str] = Form("required"),
    notice_period: Optional[str] = Form(None),
    willing_to_relocate: bool = Form(True),
    cover_letter: Optional[str] = Form(None),
    consent_to_contact: bool = Form(True),
    resume: Optional[UploadFile] = File(None),
    db: AsyncSession = Depends(get_db)
):
    """
    Multipart quick-apply route accepting direct PDF/DOCX file upload to Supabase Storage or external drive link
    """
    await public_submission_limiter.check_rate_limit(request, db=db)

    parsed_job_id: Optional[uuid.UUID] = None
    if job_id and job_id.strip():
        try:
            parsed_job_id = uuid.UUID(job_id.strip())
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Invalid job_id format",
            )

    try:
        payload = CandidateApplicationCreate(
            full_name=full_name,
            phone=phone,
            email=email.strip() if email and email.strip() else None,
            whatsapp=whatsapp,
            job_id=parsed_job_id,
            nationality=nationality,
            current_country=current_country,
            current_city=current_city,
            passport_status=passport_status,
            passport_number=passport_number,
            years_experience=years_experience,
            current_job_title=current_job_title,
            current_role=current_role,
            drive_link=drive_link,
            resume_source=ResumeSource(resume_source) if resume_source else ResumeSource.drive_link,
            preferred_country=preferred_country,
            preferred_job_category=preferred_job_category,
            visa_status=visa_status,
            notice_period=notice_period,
            willing_to_relocate=willing_to_relocate,
            cover_letter=cover_letter,
            consent_to_contact=consent_to_contact,
        )
    except (ValidationError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid application payload: {exc}",
        )

    await _verify_job_exists(db, payload.job_id)

    has_uploaded_file = bool(resume and resume.filename)
    effective_link = None if has_uploaded_file else (payload.drive_link or payload.resume_url)
    effective_source = payload.resume_source or ResumeSource.drive_link

    candidate, is_new_candidate, cand_had_prior_resume = await _get_or_create_candidate(
        db=db,
        payload=payload,
        effective_resume_url=effective_link,
        effective_source=effective_source,
    )
    await _ensure_no_duplicate_application(db, candidate.id, payload.job_id)

    application = Application(
        candidate_id=candidate.id,
        job_id=payload.job_id,
        source_channel="portal_multipart",
        application_status=ApplicationStatus.new,
        document_status="pending" if not (has_uploaded_file or effective_link) else "ready",
    )
    db.add(application)
    await db.flush()

    resume_url = effective_link
    if has_uploaded_file:
        assert resume is not None and resume.filename is not None
        file_bytes = await resume.read(MAX_UPLOAD_SIZE_BYTES + 1)
        canonical_mime, safe_filename = validate_uploaded_file(
            file_bytes=file_bytes,
            filename=resume.filename,
            declared_content_type=resume.content_type,
            max_size_bytes=MAX_UPLOAD_SIZE_BYTES,
        )
        try:
            storage_res = await supabase_storage.upload_resume(
                file_bytes=file_bytes,
                filename=safe_filename,
                application_id=str(application.id),
                content_type=canonical_mime,
            )
        except StorageUploadError:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Resume storage upload failed. Please try again later.",
            )
        resume_url = storage_res.get("signed_url")
        now_utc = datetime.now(timezone.utc)
        bucket = storage_res.get("bucket", "candidate-resumes")
        storage_path = storage_res.get("storage_path", "")

        if not cand_had_prior_resume:
            candidate.resume_url = resume_url
            candidate.has_resume = True
            candidate.resume_source = ResumeSource.uploaded_file
            candidate.resume_file_name = safe_filename
            candidate.resume_storage_bucket = bucket
            candidate.resume_storage_path = storage_path
            candidate.resume_mime_type = canonical_mime
            candidate.resume_file_size_bytes = len(file_bytes)
            candidate.resume_uploaded_at = now_utc

        db.add(
            CandidateResume(
                candidate_id=candidate.id,
                original_filename=safe_filename,
                storage_bucket=bucket,
                storage_path=storage_path,
                mime_type=canonical_mime,
                file_size_bytes=len(file_bytes),
                source=ResumeSource.uploaded_file,
                drive_link=None,
                is_primary=not cand_had_prior_resume,
                uploaded_at=now_utc,
            )
        )
        db.add(
            ApplicationDocument(
                application_id=application.id,
                candidate_id=candidate.id,
                document_type="resume",
                original_filename=safe_filename,
                storage_bucket=bucket,
                storage_path=storage_path,
                mime_type=canonical_mime,
                file_size_bytes=len(file_bytes),
            )
        )
    elif effective_link:
        _add_drive_resume_record(
            db=db,
            candidate_id=candidate.id,
            resume_url=effective_link,
            source=effective_source,
            is_primary=not cand_had_prior_resume,
        )

    await db.commit()
    await db.refresh(application)

    _log_application_submission(candidate, application, is_new_candidate, "portal_multipart")

    return ApiResponse.ok({
        "application_id": str(application.id),
        "candidate_id": str(candidate.id),
        "status": application.application_status.value,
        "resume_url": resume_url,
        "resume_source": (
            ResumeSource.uploaded_file.value
            if has_uploaded_file
            else (effective_source.value if effective_link else None)
        ),
        "message": "Candidate applied successfully with resume registered.",
    })


@router.get("/applications/candidates/{candidate_id}/resumes", response_model=ApiResponse[List[CandidateResumeOut]])
async def get_candidate_resumes(
    candidate_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_admin: AdminUser = Depends(get_current_admin),
):
    """
    List all resumes associated with a candidate from the candidate_resumes table (Protected: Staff only)
    """
    sorting_fields = ["is_primary DESC", "created_at DESC"]
    query = (
        select(CandidateResume)
        .where(CandidateResume.candidate_id == candidate_id)
        .order_by(CandidateResume.is_primary.desc(), CandidateResume.created_at.desc())
    )
    result = await db.execute(query)
    resumes = result.scalars().all()
    log_query_details(
        entity="CandidateResume",
        operation="SELECT (Candidate Resumes)",
        filters=[f"candidate_id = '{candidate_id}'"],
        sorting=sorting_fields,
        returned_count=len(resumes),
        sample_preview=[f"{r.original_filename} (primary={r.is_primary}, src={r.source.value})" for r in resumes] if resumes else None
    )
    return ApiResponse.ok(resumes)


@router.post("/applications/{application_id}/documents")
async def upload_application_document(
    application_id: uuid.UUID,
    request: Request,
    document_type: str = Form("resume"),
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Upload supporting document (passport copy, medical clearance, trade certification)
    """
    await public_submission_limiter.check_rate_limit(request, db=db)
    app_query = select(Application).where(Application.id == application_id)
    app_res = await db.execute(app_query)
    application = app_res.scalar_one_or_none()
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    file_bytes = await file.read(MAX_UPLOAD_SIZE_BYTES + 1)
    canonical_mime, safe_filename = validate_uploaded_file(
        file_bytes=file_bytes,
        filename=file.filename,
        declared_content_type=file.content_type,
        max_size_bytes=MAX_UPLOAD_SIZE_BYTES
    )
    try:
        storage_res = await supabase_storage.upload_resume(
            file_bytes=file_bytes,
            filename=safe_filename,
            application_id=str(application_id),
            content_type=canonical_mime
        )
    except StorageUploadError:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Document storage upload failed. Please try again later."
        )

    doc = ApplicationDocument(
        application_id=application.id,
        candidate_id=application.candidate_id,
        document_type=document_type,
        original_filename=safe_filename,
        storage_bucket=storage_res.get("bucket", "candidate-resumes"),
        storage_path=storage_res.get("storage_path", ""),
        mime_type=canonical_mime,
        file_size_bytes=len(file_bytes)
    )
    db.add(doc)
    await db.commit()
    await db.refresh(doc)

    log_mutation_details(
        entity_name="ApplicationDocument",
        entity_id=doc.id,
        operation="INSERT",
        changes={
            "application_id": str(application_id),
            "candidate_id": str(application.candidate_id),
            "document_type": document_type,
            "filename": safe_filename,
            "storage_path": storage_res.get("storage_path"),
            "file_size_bytes": len(file_bytes)
        }
    )

    return ApiResponse.ok({
        "id": str(doc.id),
        "application_id": str(application_id),
        "document_type": document_type,
        "storage_path": storage_res.get("storage_path"),
        "url": storage_res.get("signed_url")
    })

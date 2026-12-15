# Graph Report - vantage-backend  (2026-12-15)

## Corpus Check
- 62 files · ~43,757 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: (none) 4, .ini 2, .example 1)

## Summary
- 671 nodes · 1688 edges · 35 communities (20 shown, 15 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 41 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `a1a1e492`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- schemas/application.py
- rate_limiter.py
- models/__init__.py
- applications.py
- main.py
- package.json
- api
- services
- compilerOptions
- AdminDashboardView.tsx
- routes/auth.py
- with
- Application
- test_applications.py
- test_security_and_rate_limit.py
- test_auth_and_rbac.py
- admin.py
- SupabaseStorageService
- log_mutation_details
- .ok
- config.py
- create_job
- conftest.py
- deps.py

## God Nodes (most connected - your core abstractions)
1. `Application` - 50 edges
2. `seed_category()` - 28 edges
3. `create_candidate()` - 27 edges
4. `Base` - 26 edges
5. `seed_job()` - 22 edges
6. `Candidate` - 21 edges
7. `ApplicationStatus` - 19 edges
8. `log_mutation_details()` - 19 edges
9. `quick_apply_multipart()` - 18 edges
10. `log_query_details()` - 17 edges

## Surprising Connections (you probably didn't know these)
- `test_sanitize_payload_redacts_credentials_and_tokens()` --calls--> `sanitize_payload()`  [EXTRACTED]
  backend/tests/test_auth_and_rbac.py → backend/app/core/logger.py
- `test_health_returns_503_when_db_unreachable()` --indirect_call--> `get_db()`  [INFERRED]
  backend/tests/test_jobs_and_health.py → backend/app/db/session.py
- `_build_ats_filter_conditions()` --uses--> `ApplicationStatus`  [INFERRED]
  backend/app/api/routes/admin.py → backend/app/models/application.py
- `export_ats_applications()` --uses--> `ApplicationStatus`  [INFERRED]
  backend/app/api/routes/admin.py → backend/app/models/application.py
- `get_ats_dashboard_stats()` --uses--> `ApplicationStatus`  [INFERRED]
  backend/app/api/routes/admin.py → backend/app/models/application.py

## Import Cycles
- None detected.

## Communities (35 total, 15 thin omitted)

### Community 0 - "schemas/application.py"
Cohesion: 0.18
Nodes (17): log_candidate_contact(), ApplicationStatus, ApplicationOut, ApplicationUpdate, ATSDashboardStats, ATSNoteCreate, ATSNoteOut, BulkApplicationStatusOut (+9 more)

### Community 3 - "models/__init__.py"
Cohesion: 0.10
Nodes (24): do_run_migrations(), run_async_migrations(), run_migrations_online(), create_employer_inquiry(), create_service_request(), Base, AdminUser, Employer (+16 more)

### Community 4 - "applications.py"
Cohesion: 0.10
Nodes (15): _add_drive_resume_record(), _ensure_no_duplicate_application(), get_candidate_resumes(), _get_or_create_candidate(), _log_application_submission(), quick_apply(), quick_apply_multipart(), upload_application_document() (+7 more)

### Community 5 - "main.py"
Cohesion: 0.12
Nodes (10): _format_json_safely(), is_detailed_logging_enabled(), is_sensitive_key(), log_http_request(), log_http_response(), sanitize_payload(), set_detailed_logging(), detailed_terminal_logging_middleware() (+2 more)

### Community 6 - "package.json"
Cohesion: 0.05
Nodes (48): dependencies, dotenv@^17.2.3, express@^4.21.2, @google/genai@^2.4.0, lucide-react@^0.546.0, motion@^12.23.24, react@^19.0.1, react-dom@^19.0.1 (+40 more)

### Community 7 - "api"
Cohesion: 0.10
Nodes (20): build, container_name, depends_on, environment, ports, restart, POSTGRES_DB, POSTGRES_PASSWORD (+12 more)

### Community 8 - "services"
Cohesion: 0.10
Nodes (19): generateValue, key, sync, value, destination, source, type, services (+11 more)

### Community 9 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowImportingTsExtensions, allowJs, experimentalDecorators, isolatedModules, jsx, lib, module (+9 more)

### Community 10 - "AdminDashboardView.tsx"
Cohesion: 0.10
Nodes (39): lucide-react, react, ExportButtons(), PassportBadge(), StatusBadge(), ATSFilters(), ATSFiltersProps, ATSKpiAndFunnel() (+31 more)

### Community 11 - "routes/auth.py"
Cohesion: 0.16
Nodes (9): login(), LoginPayload, mask_email(), verify_token(), AdminUser, decode_jwt_token(), get_current_admin(), TokenResponse (+1 more)

### Community 13 - "with"
Cohesion: 0.06
Nodes (31): jobs, security-scan, name, on, pull_request, push, workflow_dispatch, permissions (+23 more)

### Community 14 - "Application"
Cohesion: 0.16
Nodes (36): Application, Candidate, create_candidate(), test_add_ats_note(), test_ats_attention_alerts_and_filtering(), test_ats_bulk_update_applications_all_missing_returns_404(), test_ats_bulk_update_applications_empty_list_returns_422(), test_ats_bulk_update_applications_partial_missing() (+28 more)

### Community 15 - "test_applications.py"
Cohesion: 0.10
Nodes (40): ensure_default_categories(), seed_category(), seed_job(), test_document_upload_returns_502_on_storage_failure(), test_document_upload_unknown_application(), test_employer_inquiry(), test_employer_inquiry_validation(), test_quick_apply_drive_link_creates_candidate_resume() (+32 more)

### Community 16 - "test_security_and_rate_limit.py"
Cohesion: 0.08
Nodes (19): Settings, Config, DatabaseRateLimiter, test_cors_strict_policy(), test_file_upload_rejects_oversized_payload(), test_file_upload_rejects_spoofed_magic_bytes_and_invalid_extensions(), test_file_upload_sanitizes_path_traversal_filenames(), test_production_rejects_mock_storage() (+11 more)

### Community 20 - "test_auth_and_rbac.py"
Cohesion: 0.11
Nodes (21): get_supabase_auth_client(), _reset_cached_client(), _resolve_supabase_auth_key(), create_access_token(), test_admin_route_invalid_token_returns_401(), test_admin_route_non_recruiter_role_returns_403(), test_admin_route_unauthenticated_returns_401(), test_admin_route_with_recruiter_jwt_succeeds() (+13 more)

### Community 21 - "admin.py"
Cohesion: 0.15
Nodes (12): _application_to_export_row(), _attention_sql_condition(), _compute_attention_info(), _ensure_utc(), export_ats_applications(), get_ats_dashboard_stats(), get_logging_status(), list_ats_applications() (+4 more)

### Community 23 - "log_mutation_details"
Cohesion: 0.15
Nodes (10): add_ats_note(), _build_ats_filter_conditions(), bulk_update_application_status(), delete_or_archive_job(), duplicate_job(), list_ats_notes(), update_application_status(), update_job() (+2 more)

### Community 27 - ".ok"
Cohesion: 0.18
Nodes (9): get_categories(), get_featured_jobs(), get_job_detail(), get_urgent_jobs(), list_jobs(), log_query_details(), ApiResponse, ErrorDetail (+1 more)

### Community 29 - "create_job"
Cohesion: 0.15
Nodes (5): AdminLogTogglePayload, create_job(), get_admin_profile(), toggle_logging(), JobCreate

### Community 30 - "conftest.py"
Cohesion: 0.21
Nodes (6): client(), override_db(), compile_array(), db_session(), reset_rate_limiter_and_mock_storage(), unauthenticated_client()

## Knowledge Gaps
- **15 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Application` connect `Application` to `schemas/application.py`, `models/__init__.py`, `applications.py`, `test_applications.py`, `test_security_and_rate_limit.py`, `test_auth_and_rbac.py`, `admin.py`, `log_mutation_details`?**
  _High betweenness centrality (0.053) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `Application` (e.g. with `add_ats_note()` and `_application_to_export_row()`) actually correct?**
  _`Application` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `models/__init__.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09890710382513661 - nodes in this community are weakly interconnected._
- **Why does `DatabaseRateLimiter` connect `test_security_and_rate_limit.py` to `rate_limiter.py`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._
- **Should `applications.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09743589743589744 - nodes in this community are weakly interconnected._
- **Why does `ApplicationStatus` connect `schemas/application.py` to `models/__init__.py`, `applications.py`, `Application`, `test_applications.py`, `test_security_and_rate_limit.py`, `test_auth_and_rbac.py`, `admin.py`, `log_mutation_details`?**
  _High betweenness centrality (0.014) - this node is a cross-community bridge._
- **Should `main.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11954022988505747 - nodes in this community are weakly interconnected._
# Graph Report - vantage-backend  (2026-12-15)

## Corpus Check
- 61 files · ~39,065 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: (none) 4, .ini 2, .example 1)

## Summary
- 649 nodes · 1775 edges · 23 communities (17 shown, 6 thin omitted)
- Extraction: 89% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 197 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ac041cfc`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- schemas/application.py
- main.py
- get_supabase_auth_client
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
- DatabaseRateLimiter
- test_auth_and_rbac.py
- admin.py
- SupabaseStorageService
- config.py
- conftest.py
- typing

## God Nodes (most connected - your core abstractions)
1. `Application` - 52 edges
2. `ApplicationStatus` - 38 edges
3. `ApiResponse` - 35 edges
4. `Candidate` - 30 edges
5. `seed_category()` - 28 edges
6. `Base` - 27 edges
7. `create_candidate()` - 27 edges
8. `Job` - 26 edges
9. `JobStatus` - 23 edges
10. `seed_job()` - 23 edges

## Surprising Connections (you probably didn't know these)
- `_attention_sql_condition()` --uses--> `Application`  [INFERRED]
  backend/app/api/routes/admin.py → backend/app/models/application.py
- `_compute_attention_info()` --uses--> `Application`  [INFERRED]
  backend/app/api/routes/admin.py → backend/app/models/application.py
- `get_ats_dashboard_stats()` --uses--> `Application`  [INFERRED]
  backend/app/api/routes/admin.py → backend/app/models/application.py
- `get_ats_dashboard_stats()` --uses--> `ApplicationStatus`  [INFERRED]
  backend/app/api/routes/admin.py → backend/app/models/application.py
- `get_ats_dashboard_stats()` --uses--> `Candidate`  [INFERRED]
  backend/app/api/routes/admin.py → backend/app/models/candidate.py

## Import Cycles
- None detected.

## Communities (23 total, 6 thin omitted)

### Community 0 - "schemas/application.py"
Cohesion: 0.15
Nodes (18): ApplicationOut, ApplicationUpdate, ATSDashboardStats, ATSNoteCreate, ATSNoteOut, BulkApplicationStatusOut, BulkApplicationStatusUpdate, CandidateBase (+10 more)

### Community 2 - "get_supabase_auth_client"
Cohesion: 0.33
Nodes (3): _create_cached_supabase_client(), get_supabase_auth_client(), _resolve_supabase_auth_key()

### Community 3 - "models/__init__.py"
Cohesion: 0.14
Nodes (13): do_run_migrations(), run_async_migrations(), run_migrations_online(), create_employer_inquiry(), create_service_request(), Base, utc_now(), AdminUser (+5 more)

### Community 4 - "applications.py"
Cohesion: 0.12
Nodes (14): _add_drive_resume_record(), _ensure_no_duplicate_application(), get_candidate_resumes(), _get_or_create_candidate(), _log_application_submission(), quick_apply(), quick_apply_multipart(), upload_application_document() (+6 more)

### Community 5 - "main.py"
Cohesion: 0.16
Nodes (8): _format_json_safely(), is_detailed_logging_enabled(), is_sensitive_key(), log_http_request(), log_http_response(), sanitize_payload(), detailed_terminal_logging_middleware(), security_headers_middleware()

### Community 6 - "package.json"
Cohesion: 0.07
Nodes (38): dependencies, lucide-react@^0.546.0, react@^19.0.1, react-dom@^19.0.1, @tailwindcss/vite@^4.3.3, vite@^8.3.0, @vitejs/plugin-react@^6.1.1, devDependencies (+30 more)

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
Cohesion: 0.14
Nodes (30): lucide-react, react, ExportButtons(), PassportBadge(), StatusBadge(), ATSFilters(), ATSFiltersProps, ATSKpiAndFunnel() (+22 more)

### Community 11 - "routes/auth.py"
Cohesion: 0.14
Nodes (9): login(), LoginPayload, mask_email(), verify_token(), AdminUser, decode_jwt_token(), get_current_admin(), TokenResponse (+1 more)

### Community 13 - "with"
Cohesion: 0.06
Nodes (31): jobs, security-scan, name, on, pull_request, push, workflow_dispatch, permissions (+23 more)

### Community 14 - "Application"
Cohesion: 0.08
Nodes (57): Settings, Config, Application, ApplicationStatus, Candidate, create_candidate(), test_add_ats_note(), test_ats_attention_alerts_and_filtering() (+49 more)

### Community 15 - "test_applications.py"
Cohesion: 0.09
Nodes (40): ensure_default_categories(), JobCategory, StorageUploadError, seed_category(), seed_job(), test_document_upload_unknown_application(), test_employer_inquiry(), test_employer_inquiry_validation() (+32 more)

### Community 20 - "test_auth_and_rbac.py"
Cohesion: 0.14
Nodes (19): _reset_cached_client(), create_access_token(), test_admin_route_invalid_token_returns_401(), test_admin_route_non_recruiter_role_returns_403(), test_admin_route_unauthenticated_returns_401(), test_admin_route_with_recruiter_jwt_succeeds(), test_auth_login_does_not_trust_user_metadata_role(), test_auth_login_issues_token_for_supabase_staff_account() (+11 more)

### Community 21 - "admin.py"
Cohesion: 0.06
Nodes (47): add_ats_note(), AdminLogTogglePayload, _application_to_export_row(), _attention_sql_condition(), _build_ats_filter_conditions(), bulk_update_application_status(), _compute_attention_info(), create_job() (+39 more)

### Community 30 - "conftest.py"
Cohesion: 0.21
Nodes (6): client(), override_db(), compile_array(), db_session(), reset_rate_limiter_and_mock_storage(), unauthenticated_client()

## Knowledge Gaps
- **6 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Application` connect `Application` to `models/__init__.py`, `applications.py`, `test_applications.py`, `test_auth_and_rbac.py`, `admin.py`?**
  _High betweenness centrality (0.047) - this node is a cross-community bridge._
- **Are the 42 inferred relationships involving `Application` (e.g. with `add_ats_note()` and `_application_to_export_row()`) actually correct?**
  _`Application` has 42 INFERRED edges - model-reasoned connections that need verification._
- **Should `schemas/application.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14814814814814814 - nodes in this community are weakly interconnected._
- **Why does `ApiResponse` connect `admin.py` to `models/__init__.py`, `schemas/application.py`, `routes/auth.py`, `applications.py`?**
  _High betweenness centrality (0.031) - this node is a cross-community bridge._
- **Are the 27 inferred relationships involving `ApplicationStatus` (e.g. with `_build_ats_filter_conditions()` and `export_ats_applications()`) actually correct?**
  _`ApplicationStatus` has 27 INFERRED edges - model-reasoned connections that need verification._
- **Should `models/__init__.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13953488372093023 - nodes in this community are weakly interconnected._
- **Why does `ApplicationStatus` connect `Application` to `schemas/application.py`, `models/__init__.py`, `applications.py`, `test_applications.py`, `test_auth_and_rbac.py`, `admin.py`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._
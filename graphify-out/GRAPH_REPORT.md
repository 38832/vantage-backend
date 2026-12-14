# Graph Report - vantage-backend  (2026-12-14)

## Corpus Check
- 57 files · ~46,259 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: (none) 4, .ini 2, .example 1)

## Summary
- 661 nodes · 1594 edges · 32 communities (17 shown, 15 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 41 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `8e489810`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- ApiResponse
- test_api.py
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
- seed_category
- DatabaseRateLimiter
- create_access_token
- Settings
- SupabaseStorageService
- _reset_cached_client
- test_health_returns_503_when_db_unreachable
- test_supabase_storage_upload_failure_raises_without_mock_fallback

## God Nodes (most connected - your core abstractions)
1. `Application` - 46 edges
2. `Base` - 26 edges
3. `seed_category()` - 23 edges
4. `_create_candidate()` - 22 edges
5. `log_mutation_details()` - 19 edges
6. `quick_apply_multipart()` - 18 edges
7. `seed_job()` - 17 edges
8. `log_query_details()` - 17 edges
9. `Candidate` - 16 edges
10. `compilerOptions` - 16 edges

## Surprising Connections (you probably didn't know these)
- `test_health_returns_503_when_db_unreachable()` --indirect_call--> `get_db()`  [INFERRED]
  backend/tests/test_api.py → backend/app/db/session.py
- `add_ats_note()` --uses--> `Application`  [INFERRED]
  backend/app/api/routes/admin.py → backend/app/models/application.py
- `_application_to_export_row()` --uses--> `Application`  [INFERRED]
  backend/app/api/routes/admin.py → backend/app/models/application.py
- `_attention_sql_condition()` --uses--> `Application`  [INFERRED]
  backend/app/api/routes/admin.py → backend/app/models/application.py
- `_build_ats_filter_conditions()` --uses--> `Application`  [INFERRED]
  backend/app/api/routes/admin.py → backend/app/models/application.py

## Import Cycles
- None detected.

## Communities (32 total, 15 thin omitted)

### Community 0 - "ApiResponse"
Cohesion: 0.05
Nodes (53): add_ats_note(), AdminLogTogglePayload, _application_to_export_row(), _attention_sql_condition(), _build_ats_filter_conditions(), bulk_update_application_status(), _compute_attention_info(), create_job() (+45 more)

### Community 1 - "test_api.py"
Cohesion: 0.07
Nodes (48): test_admin_duplicate_job_unauthenticated_returns_401(), test_admin_duplicate_unknown_job_returns_404(), test_admin_route_invalid_token_returns_401(), test_admin_route_unauthenticated_returns_401(), test_admin_update_unknown_job(), test_ats_bulk_update_applications_all_missing_returns_404(), test_ats_bulk_update_applications_empty_list_returns_422(), test_ats_bulk_update_applications_unauthenticated_returns_401() (+40 more)

### Community 3 - "models/__init__.py"
Cohesion: 0.11
Nodes (18): do_run_migrations(), run_async_migrations(), run_migrations_online(), create_employer_inquiry(), create_service_request(), Base, AdminUser, Employer (+10 more)

### Community 4 - "applications.py"
Cohesion: 0.10
Nodes (15): _add_drive_resume_record(), _ensure_no_duplicate_application(), get_candidate_resumes(), _get_or_create_candidate(), _log_application_submission(), quick_apply(), quick_apply_multipart(), upload_application_document() (+7 more)

### Community 5 - "main.py"
Cohesion: 0.08
Nodes (19): ensure_default_categories(), get_categories(), get_featured_jobs(), get_job_detail(), get_urgent_jobs(), list_jobs(), _format_json_safely(), is_detailed_logging_enabled() (+11 more)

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
Cohesion: 0.05
Nodes (20): get_supabase_auth_client(), login(), LoginPayload, mask_email(), _resolve_supabase_auth_key(), verify_token(), health_check(), AdminUser (+12 more)

### Community 13 - "with"
Cohesion: 0.06
Nodes (31): jobs, security-scan, name, on, pull_request, push, workflow_dispatch, permissions (+23 more)

### Community 14 - "Application"
Cohesion: 0.14
Nodes (25): Application, Candidate, _create_candidate(), test_add_ats_note(), test_ats_attention_alerts_and_filtering(), test_ats_bulk_update_applications_partial_missing(), test_ats_bulk_update_applications_success(), test_ats_dashboard_includes_pipeline_funnel() (+17 more)

### Community 15 - "seed_category"
Cohesion: 0.17
Nodes (20): seed_category(), seed_job(), test_admin_delete_and_archive_job(), test_admin_duplicate_job_success(), test_admin_hard_delete_job(), test_admin_update_job(), test_ats_comprehensive_profile_keyword_search(), test_ats_dashboard_includes_trade_and_destination_distributions() (+12 more)

### Community 20 - "create_access_token"
Cohesion: 0.25
Nodes (7): create_access_token(), test_admin_route_non_recruiter_role_returns_403(), test_admin_route_with_recruiter_jwt_succeeds(), test_get_candidate_resumes_candidate_role_returns_403(), test_post_admin_jobs_succeeds(), test_post_jobs_admin_role_succeeds(), test_post_jobs_candidate_role_returns_403()

### Community 21 - "Settings"
Cohesion: 0.25
Nodes (4): Settings, Config, test_production_rejects_mock_storage(), test_production_secrets_validation()

### Community 23 - "_reset_cached_client"
Cohesion: 0.29
Nodes (4): _reset_cached_client(), test_auth_login_does_not_trust_user_metadata_role(), test_auth_login_rejects_invalid_credentials(), test_supabase_auth_client_caching_and_smart_key_resolution()

## Knowledge Gaps
- **15 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Application` connect `Application` to `ApiResponse`, `test_api.py`, `models/__init__.py`, `applications.py`, `seed_category`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `Application` (e.g. with `add_ats_note()` and `_application_to_export_row()`) actually correct?**
  _`Application` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `ApiResponse` be split into smaller, more focused modules?**
  _Cohesion score 0.05350877192982456 - nodes in this community are weakly interconnected._
- **Why does `DatabaseRateLimiter` connect `DatabaseRateLimiter` to `test_api.py`, `models/__init__.py`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._
- **Should `test_api.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07390648567119155 - nodes in this community are weakly interconnected._
- **Why does `StorageUploadError` connect `SupabaseStorageService` to `test_api.py`, `routes/auth.py`, `applications.py`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._
- **Should `models/__init__.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10909090909090909 - nodes in this community are weakly interconnected._
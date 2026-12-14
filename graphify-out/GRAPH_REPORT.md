# Graph Report - vantage-backend  (2026-12-14)

## Corpus Check
- 57 files · ~45,883 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: (none) 4, .ini 2, .example 1)

## Summary
- 647 nodes · 1577 edges · 36 communities (19 shown, 17 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 94 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1b0aad37`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- ApiResponse
- test_api.py
- conftest.py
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
- config.py
- core/auth.py
- create_access_token
- Settings
- SupabaseStorageService
- _reset_cached_client
- create_admin.py
- rate_limiter.py
- verify_token
- health_check
- test_health_returns_503_when_db_unreachable
- test_supabase_storage_upload_failure_raises_without_mock_fallback

## God Nodes (most connected - your core abstractions)
1. `Application` - 46 edges
2. `ApplicationStatus` - 34 edges
3. `Base` - 26 edges
4. `_create_candidate()` - 22 edges
5. `seed_category()` - 21 edges
6. `log_mutation_details()` - 20 edges
7. `quick_apply_multipart()` - 17 edges
8. `log_query_details()` - 17 edges
9. `Candidate` - 16 edges
10. `compilerOptions` - 16 edges

## Surprising Connections (you probably didn't know these)
- `_attention_sql_condition()` --uses--> `Application`  [INFERRED]
  backend/app/api/routes/admin.py → backend/app/models/application.py
- `_compute_attention_info()` --uses--> `Application`  [INFERRED]
  backend/app/api/routes/admin.py → backend/app/models/application.py
- `get_ats_dashboard_stats()` --uses--> `Application`  [INFERRED]
  backend/app/api/routes/admin.py → backend/app/models/application.py
- `get_ats_dashboard_stats()` --uses--> `ApplicationStatus`  [INFERRED]
  backend/app/api/routes/admin.py → backend/app/models/application.py
- `_build_ats_filter_conditions()` --uses--> `Application`  [INFERRED]
  backend/app/api/routes/admin.py → backend/app/models/application.py

## Import Cycles
- None detected.

## Communities (36 total, 17 thin omitted)

### Community 0 - "ApiResponse"
Cohesion: 0.06
Nodes (48): add_ats_note(), _application_to_export_row(), _attention_sql_condition(), _build_ats_filter_conditions(), bulk_update_application_status(), _compute_attention_info(), delete_or_archive_job(), _ensure_utc() (+40 more)

### Community 1 - "test_api.py"
Cohesion: 0.07
Nodes (49): ensure_default_categories(), test_admin_duplicate_job_unauthenticated_returns_401(), test_admin_duplicate_unknown_job_returns_404(), test_admin_route_invalid_token_returns_401(), test_admin_route_unauthenticated_returns_401(), test_admin_update_unknown_job(), test_ats_bulk_update_applications_all_missing_returns_404(), test_ats_bulk_update_applications_empty_list_returns_422() (+41 more)

### Community 2 - "conftest.py"
Cohesion: 0.19
Nodes (6): client(), override_db(), compile_array(), db_session(), reset_rate_limiter_and_mock_storage(), unauthenticated_client()

### Community 3 - "models/__init__.py"
Cohesion: 0.12
Nodes (17): do_run_migrations(), run_async_migrations(), run_migrations_online(), create_employer_inquiry(), create_service_request(), Base, AdminUser, ResumeSource (+9 more)

### Community 4 - "applications.py"
Cohesion: 0.08
Nodes (14): create_job(), duplicate_job(), get_candidate_resumes(), quick_apply(), quick_apply_multipart(), upload_application_document(), detect_file_type(), validate_uploaded_file() (+6 more)

### Community 5 - "main.py"
Cohesion: 0.07
Nodes (19): AdminLogTogglePayload, toggle_logging(), get_categories(), get_featured_jobs(), get_job_detail(), get_urgent_jobs(), list_jobs(), _format_json_safely() (+11 more)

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
Cohesion: 0.15
Nodes (6): get_supabase_auth_client(), login(), LoginPayload, mask_email(), _resolve_supabase_auth_key(), TokenResponse

### Community 13 - "with"
Cohesion: 0.06
Nodes (31): jobs, security-scan, name, on, pull_request, push, workflow_dispatch, permissions (+23 more)

### Community 14 - "Application"
Cohesion: 0.16
Nodes (27): Application, ApplicationStatus, Candidate, _create_candidate(), test_add_ats_note(), test_ats_attention_alerts_and_filtering(), test_ats_bulk_update_applications_partial_missing(), test_ats_bulk_update_applications_success() (+19 more)

### Community 15 - "seed_category"
Cohesion: 0.22
Nodes (16): seed_category(), seed_job(), test_admin_delete_and_archive_job(), test_admin_duplicate_job_success(), test_admin_hard_delete_job(), test_admin_update_job(), test_ats_comprehensive_profile_keyword_search(), test_ats_dashboard_includes_trade_and_destination_distributions() (+8 more)

### Community 19 - "core/auth.py"
Cohesion: 0.43
Nodes (4): AdminUser, decode_jwt_token(), get_current_admin(), verify_admin_token()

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
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Application` connect `Application` to `ApiResponse`, `test_api.py`, `models/__init__.py`, `applications.py`, `seed_category`?**
  _High betweenness centrality (0.032) - this node is a cross-community bridge._
- **Are the 40 inferred relationships involving `Application` (e.g. with `add_ats_note()` and `_application_to_export_row()`) actually correct?**
  _`Application` has 40 INFERRED edges - model-reasoned connections that need verification._
- **Should `ApiResponse` be split into smaller, more focused modules?**
  _Cohesion score 0.058276333789329685 - nodes in this community are weakly interconnected._
- **Why does `DatabaseRateLimiter` connect `DatabaseRateLimiter` to `rate_limiter.py`, `test_api.py`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._
- **Are the 27 inferred relationships involving `ApplicationStatus` (e.g. with `_build_ats_filter_conditions()` and `export_ats_applications()`) actually correct?**
  _`ApplicationStatus` has 27 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_api.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07329462989840348 - nodes in this community are weakly interconnected._
- **Why does `ApplicationStatus` connect `Application` to `ApiResponse`, `test_api.py`, `models/__init__.py`, `applications.py`, `seed_category`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
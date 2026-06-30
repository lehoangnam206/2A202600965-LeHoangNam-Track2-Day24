# ND13/2023 Compliance Checklist - MedViet AI Platform

## A. Data Localization
- [x] Patient data is stored in Vietnam-region infrastructure for production.
- [x] Backups must remain in Vietnam-region storage buckets or data centers.
- [x] Cross-border transfers are logged and blocked for restricted data by OPA policy.

## B. Explicit Consent
- [x] Consent is required before using patient data for AI training.
- [ ] Build a patient consent portal with withdraw-consent workflow.
- [x] Consent records include patient_id, purpose, timestamp, version, and operator.

## C. Breach Notification (72h)
- [x] Incident response runbook defines triage, containment, evidence capture, and owner.
- [ ] Add automated alerts from API audit logs, Prometheus metrics, and secret scanning.
- [x] Breach reporting process targets competent authority notification within 72 hours.

## D. DPO Appointment
- [ ] Appoint Data Protection Officer.
- [ ] DPO contact: dpo@medviet.example.vn

## E. Technical Controls
| ND13 Requirement | Technical Control | Status | Owner |
|------------------|-------------------|--------|-------|
| Data minimization | PII anonymization pipeline with Presidio custom recognizers | Done | AI Team |
| Access control | RBAC with Casbin and ABAC-style OPA policy | Done | Platform Team |
| Encryption | AES-256-GCM envelope encryption for sensitive fields at rest; TLS 1.3 in transit | Done for local lab / In progress for production KMS | Infra Team |
| Audit logging | FastAPI access logs, auth decision logs, immutable log sink | Todo | Platform Team |
| Breach detection | Prometheus alerts, Bandit, pip-audit, TruffleHog, git-secrets hook | In Progress | Security Team |

## F. Technical Solutions For Remaining Items

Consent portal:
- Add `/api/consents` endpoints for create, list, revoke, and audit.
- Store consent records in an append-only table with patient_id, allowed purpose, timestamp, and policy version.
- Update training-data export jobs to exclude patients with revoked or missing consent.

Audit logging:
- Add structured JSON logs for user, role, resource, action, decision, status code, request id, and timestamp.
- Forward logs to an immutable SIEM or object storage bucket with retention policy.
- Create weekly access-review reports for raw patient data access.

Breach detection:
- Add Prometheus alerts for unusual 401/403 rates, large exports, and repeated raw-data access.
- Run Bandit and pip-audit in CI before merge.
- Run TruffleHog or equivalent secret scanning on commits and pull requests.

DPO appointment:
- Assign a named DPO, publish contact details, and connect the DPO to breach and erasure workflows.

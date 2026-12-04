# Requirement Quality Lint Fixture

Original TraceWeaver test rows for `scripts/requirement-quality-lint.py`. Each
row is written to trigger, or to avoid, specific mechanical rules.

| Req ID | Requirement | Intent | Verification method | Validation question | Source | Status |
| --- | --- | --- | --- | --- | --- | --- |
| FX-001 | The search service shall return the first page of results within 2 seconds for 95% of searches under nominal load. | NEED-1 | Test with the reference query mix. | Do analysts accept the response time for triage? | DOC-1 | approved |
| FX-002 | The dashboard should load fast and stay robust where possible. | NEED-1 | Test. | Is it usable? | DOC-1 | draft |
| FX-003 | The exporter shall write CSV, JSON, etc. | NEED-2 | Inspection. | Can users open exports? | DOC-1 | draft |
| FX-004 | The client shall retry the upload and must alert the operator. | NEED-2 | Test. | Are failures noticed? | DOC-1 | draft |
| FX-005 | The service shall store records. It shall also log them. | NEED-2 | Test. | | DOC-1 | draft |
| FX-006 | The reporter shall sync the read/write cache periodically. | | | Is data current? | | |
| FX-007 | The system will be able to export reports. | NEED-3 | Demonstration. | Do users find exports? | DOC-2 | draft |
| FX-008 | The gateway shall not forward a request that fails `auth/check` in `src/gw/auth.py`. | NEED-3 | Test with rejected tokens. | Do operators see blocked requests? | DOC-2 | approved |
| FX-001 | The search service shall return the first page of results within 2 seconds for 95% of searches under nominal load. | NEED-1 | Test. | Is search usable? | DOC-1 | draft |
| FX-009 | The search service shall return the first page of results within 3 seconds for 95% of searches under nominal load. | NEED-1 | Test with the reference query mix. | Do analysts accept the response time for triage? | DOC-1 | draft |

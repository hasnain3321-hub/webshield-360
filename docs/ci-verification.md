# Jenkins CI Verification

Date: 17 December 2026

Job: webshield-security-ci

Build: 2

Verified commit:
443d7cab901632c971ed16290cbd692332504a22

## Pipeline Results

| Stage | Result |
|---|---|
| Checkout | PASS |
| Validate | PASS |
| Docker Build | PASS |
| DAST Security Gate | PASS |
| Release Eligibility | PASS |

## Security Results

- High alerts: 0
- Medium alerts: 0
- Low alerts: 0
- Informational alerts: 0
- ZAP rules passed: 62
- Discovered URLs: 5
- Scanner exit code: 0
- Pipeline duration: approximately 56 seconds
- Final status: SUCCESS

## Troubleshooting

Build 1 failed because the scanner could not write
its automation configuration to /home/zap/zap.yaml.

The scanner working directory and runtime home
environment were corrected without using root
or world-writable permissions.

Build 2 successfully validated the correction.

The failed first build also demonstrated that
scanner execution errors block release eligibility.

## Scope

These results apply to the verified source commit
and its isolated passive DAST assessment.

They do not constitute a production deployment
or a comprehensive security certification.

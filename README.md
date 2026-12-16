# WebShield 360

Automated Web Application Security Gate

## Overview

WebShield 360 demonstrates how dynamic application
security testing can be integrated into a CI/CD
workflow to detect web security weaknesses and
block unsafe release decisions.

## Business Problem

Manual security assessments can delay releases
and allow security misconfigurations to go unnoticed.

## Solution

An automated OWASP ZAP baseline scanner evaluates
a running Docker application inside an isolated
network. A fail-closed Bash security gate blocks
unresolved warnings, failures and execution errors.

## Architecture

GitHub -> Jenkins -> Docker Build -> Application
Health Check -> OWASP ZAP -> Release Eligibility

## Verified Results

| Metric | Before | After |
|---|---:|---:|
| High findings | 0 | 0 |
| Medium findings | 2 | 0 |
| Low findings | 3 | 0 |
| Total findings | 5 | 0 |
| ZAP exit code | 2 | 0 |

- 100% reduction in detected baseline findings.
- 62 scanner rules passed in hardened assessment.
- 3/3 automated local security gate tests passed.
- Jenkins Build #2: SUCCESS (5/5 stages passed).

## Security Controls

- Content Security Policy
- Anti-clickjacking protection
- MIME-type protection
- Referrer Policy
- Permissions Policy
- Server version disclosure reduction
- Custom error responses
- Isolated scanning networks
- Digest-pinned OWASP ZAP scanner

## Technology Stack

Linux, Bash, Git, GitHub, Docker, Nginx,
OWASP ZAP, Python, Jenkins, HTML and CSS.

## Run Locally

    docker build -t webshield-360:0.3 .
    bash scripts/dast-gate.sh webshield-360:0.3 local-dast
    docker run --rm -p 127.0.0.1:8099:80 webshield-360:0.3

The scanner creates temporary isolated Docker
resources and removes them after execution.

## Gate Exit Codes

- 0: Release eligible.
- 42: Security policy violation.
- Other non-zero: Execution failure; release blocked.

## AI-Assisted Security Engineering

AI-assisted recommendations were reviewed and
validated through actual security rescanning.

## Limitations

This is an educational passive DAST assessment
against an isolated local application.

The dashboard displays historical verified results.
It is not a live monitoring system.

HTTPS, active penetration testing, authenticated
scanning and production deployment are outside
the current project scope.

## Author

Syed Muhammad Hasnain Abbas Naqvi

DevOps and DevSecOps Trainee

Day 39/100 - DevOps Academy


## Jenkins CI Verification

- Job: webshield-security-ci
- Build: 2
- Status: SUCCESS
- Verified commit: `443d7ca`
- DAST alerts: 0
- Scanner rules passed: 62
- Execution time: approximately 56 seconds

See [CI verification evidence](docs/ci-verification.md).

The dashboard displays historical verified results,
not a live Jenkins status feed.

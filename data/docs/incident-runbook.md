# Incident Runbook (Example)

## Severity Levels
- Sev0: Customer-facing outage impacting a majority of users
- Sev1: Major degradation or partial outage
- Sev2: Limited impact; workaround available

## First 15 Minutes Checklist
1. Confirm impact scope and start time.
2. Create an incident bridge and assign an incident commander.
3. Check monitoring dashboards (latency, error rate) and recent deployments.
4. If authentication failures spike, validate Entra ID health and token issuance.

## Communication
Post status updates every 30 minutes for Sev0/Sev1 incidents. Capture a timeline for post-incident review.

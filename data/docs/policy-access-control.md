# Access Control Policy (Example)

## Principle of Least Privilege
Users and services must be granted the minimum permissions required to perform their tasks. Privileges should be reviewed quarterly.

## Identity
All employee access must be federated through Microsoft Entra ID (Azure AD). Service-to-service access should prefer Managed Identity over static secrets.

## Secrets
Secrets and certificates must be stored in a centralized secrets manager (for example, Azure Key Vault). Secrets must not be committed to source control.

## Network
Production data services should not expose public endpoints. Use private networking (for example, Private Link / private endpoints) where feasible.

## Audit
Administrative actions must be logged and retained for at least 180 days.

# API Design Standard (Example)

## Versioning
All public APIs must be versioned (for example, `/v1/...`). Breaking changes require a new major version.

## Authentication
APIs must use OAuth 2.0 / OIDC tokens issued by the enterprise identity provider. Services should validate tokens and apply authorization via RBAC scopes.

## Idempotency
Write operations should support idempotency for safe retries.

## Observability
Every request should emit structured logs with a correlation ID. Latency and error rates must be monitored.

# Architecture Standards (Example)

## API Gateway
All external APIs must be fronted by an API gateway for authentication, throttling, and versioning.

## Observability
All services must emit:
- Structured application logs
- Distributed traces
- Key business metrics

## Data Access
Sensitive data must be classified and access controlled. Data lineage should be captured in the data catalog.

## LLM Usage
LLM systems must be grounded with enterprise sources and must provide citations. If sources are insufficient, the system must respond with "I don't know".

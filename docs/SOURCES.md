# Foundational Research Sources

Research snapshot date: **2026-12-04**. Prefer official documentation and primary project repositories. URLs and service policies can change; verify them again when implementing each integration.

## Architecture and runtime

1. LangGraph persistence: https://docs.langchain.com/oss/python/langgraph/persistence
2. LangGraph interrupts / human-in-the-loop: https://docs.langchain.com/oss/python/langgraph/interrupts
3. LangGraph project and license: https://github.com/langchain-ai/langgraph
4. Temporal durable execution: https://docs.temporal.io/durable-execution
5. Temporal self-hosted service: https://docs.temporal.io/self-hosted-guide
6. FastAPI async/concurrency: https://fastapi.tiangolo.com/async/
7. FastAPI deployment concepts: https://fastapi.tiangolo.com/deployment/concepts/
8. Next.js App Router: https://nextjs.org/docs/app
9. uv projects: https://docs.astral.sh/uv/concepts/projects/
10. uv locking and syncing: https://docs.astral.sh/uv/concepts/projects/sync/
11. LiteLLM documentation: https://docs.litellm.ai/docs/
12. LiteLLM reliability and fallbacks: https://docs.litellm.ai/docs/router/learn/reliability

## Data and experiment infrastructure

13. PostgreSQL version support: https://www.postgresql.org/support/versioning/
14. PostgreSQL 18 documentation: https://www.postgresql.org/docs/18/
15. pgvector project: https://github.com/pgvector/pgvector
16. MLflow Tracking: https://mlflow.org/docs/latest/tracking/
17. OpenTelemetry Python: https://opentelemetry.io/docs/languages/python/

## Execution security and platform

18. Docker resource constraints: https://docs.docker.com/engine/containers/resource_constraints/
19. Docker rootless mode: https://docs.docker.com/engine/security/rootless/
20. Docker seccomp: https://docs.docker.com/engine/security/seccomp/
21. Docker Desktop WSL2 backend: https://docs.docker.com/desktop/features/wsl/
22. Docker Desktop Windows requirements: https://docs.docker.com/desktop/setup/install/windows-install/
23. gVisor compatibility: https://gvisor.dev/docs/user_guide/compatibility/

## Scholarly sources and API policies

24. OpenAlex API reference: https://help.openalex.org/api/
25. OpenAlex authentication and rate limits: https://help.openalex.org/api/authentication/
26. Crossref REST API: https://www.crossref.org/documentation/retrieve-metadata/rest-api/
27. arXiv API user manual: https://info.arxiv.org/help/api/user-manual.html
28. Semantic Scholar API: https://api.semanticscholar.org/api-docs/
29. NCBI E-utilities usage guidelines: https://eutilities.github.io/site/API_Key/usageandkey/
30. IEEE Developer Portal: https://developer.ieee.org/

## Open-source licensing

31. GitHub guidance on repository licensing: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository
32. Apache License 2.0: https://www.apache.org/licenses/LICENSE-2.0

## Research interpretation notes

- OpenAlex currently describes free basic API access and optional free API keys with quotas; quotas and pricing must be rechecked at implementation time.
- NCBI publishes request-rate guidance and API-key rules; the connector must implement those limits.
- Publisher APIs may require registration, institutional access, or separate entitlements.
- Public metadata access does not imply permission to download, store, or redistribute full text.
- Documentation URLs are references, not a promise that every integration is available in every country or account tier.

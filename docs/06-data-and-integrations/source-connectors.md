# Data Sources and Connector Strategy

## Connector architecture

Each connector implements a common interface:

- `search(query, filters, cursor) -> SearchPage`
- `get_record(provider_id) -> SourceRecord`
- `health() -> ConnectorHealth`
- `capabilities() -> ConnectorCapabilities`

Connector metadata includes:

- provider name and documentation URL;
- authentication requirements;
- rate limits and retry guidance;
- fields and identifiers supported;
- full-text access capability;
- attribution and licence restrictions;
- cache TTL;
- last successful sync time.

## Initial connector priorities

| Source              | Initial purpose                                | Access assumptions                                                                            |
| ------------------- | ---------------------------------------------- | --------------------------------------------------------------------------------------------- |
| OpenAlex            | Broad scholarly metadata, works/authors/venues | Free basic API; API key recommended for larger use; obey quotas                               |
| Crossref            | DOI metadata and bibliographic resolution      | Public REST API; identify ARL and respect service policies                                    |
| arXiv               | Preprints and metadata                         | Public API with request pacing; full-text access subject to arXiv terms                       |
| Semantic Scholar    | Paper graph, citations, recommendations        | API key/access may be required; rate limits apply                                             |
| PubMed / NCBI       | Biomedical literature when domain expands      | E-utilities; respect rate limits and identify the tool                                        |
| IEEE Xplore         | Engineering and computing papers               | API registration/entitlements may be required                                                 |
| ACM Digital Library | Computing research                             | Access and integration subject to ACM terms and available APIs                                |
| Google Scholar      | Discovery workflow                             | Do not assume an official unrestricted public search API; do not scrape in violation of terms |
| GitHub              | Code, repositories, issues, release metadata   | Public API and repository-specific access rules                                               |

## Free-budget policy

- Start with OpenAlex, Crossref, and arXiv as the first connector candidates.
- Do not promise unrestricted access to every source.
- A connector may provide metadata only even when full text is not available.
- User-provided files are supported as a separate ingestion path, with rights declaration.
- Cache results responsibly and honour source-specific terms.
- Use exponential backoff for transient errors and respect `Retry-After`.
- Do not attempt to bypass paywalls, authentication, CAPTCHAs, or rate limits.

## Normalisation and deduplication

1. Preserve the original provider record and provider ID.
2. Normalise DOI using a conservative canonicalisation rule.
3. Match exact DOI first.
4. If DOI is absent, compare normalised title, author set, and year.
5. Mark uncertain candidates for review instead of silently merging.
6. Retain all source-provider links on the canonical paper record.

## Full-text ingestion

- Store the source URL and access status.
- Store user-supplied files only with an explicit rights/permission declaration.
- Keep extracted text linked to file hash, page number, and extraction version.
- Do not redistribute copyrighted PDFs by default.
- Respect robots, terms, licenses, and publisher access controls.

## Connector rollout

- **MVP (`FR-011`):** OpenAlex, Crossref, arXiv.
- **Next (`FR-015`, `FR-017`):** Semantic Scholar, user-uploaded PDFs, PubMed.
- **Later:** IEEE, ACM, institutional repositories, domain-specific repositories, and user-configured connectors.

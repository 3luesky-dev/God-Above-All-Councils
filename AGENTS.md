# Contributor instructions

- Work within this repository only. No production projects, account secrets or real records in examples, tests or reports.
- Read README.md, docs/QUICKSTART.md and docs/QUALITY-GATES.md before changes. Reuse the existing modules; no provider calls, automatic agent dispatch, remote credentials, new infrastructure or unnecessary dependencies. The optional MCP server is a local decision interface and does not grant execution authority.
- Keep the onboarding protocol one unanswered question per turn. Use shared project/profile vocabulary; explicit unknown blocks material readiness but does not force repeated interviews. Routing proposes a plan only. Gate results describe supplied evidence, not proof of its authenticity. Owner approval and real identity remain separate.
- Preserve behavior and tests with the smallest complete change. Check relevant negative cases and integrated local tests; report exactly what ran, what failed or was skipped and the candidate version. Never claim provider, host or independent-agent support from a simulation.
- Verify license/attribution and neutral synthetic example data. No copying private Git history or changing publication visibility; independent review and owner approval required.
- Base tests: `python -B -m unittest discover -s tests -v` from this directory. If the optional reviewed MCP SDK is present, actual stdio round-trip tests run; otherwise clearly report skipped. No model API needed.

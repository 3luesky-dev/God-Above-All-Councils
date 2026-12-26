# Quality gates and public-release checklist

A gate is a decision checkpoint. Its purpose is to make sure evidence matches the actual requirement, not create busywork. Choose only the stages relevant to the project. The project owner can stop the work at any point. A vote never overrides a proven defect, missing required evidence, or a permission boundary.

## Evidence levels

Do not use one level as proof of another. Record exactly what was examined, who did it, version/commit, commands or scenario, observed result, environment and limitations.

| Evidence level | What it establishes | What remains unknown |
|---|---|---|
| Requirement / design | Agreed objective, acceptance criteria, design decisions | Actual implementation or behavior |
| Source / test assertion review | Code and assertions inspected at a given revision; reviewers may identify concrete defects | Whether code compiled or assertions passed at runtime |
| Isolated automated test / simulation | Tested assertions pass in the named isolated environment, with the stated fixtures and mocks | Real external provider, physical device or production behavior |
| Integrated isolated execution | Actual approved components communicate in test environment and produce observed results | Behavior on a real device, live system or provider |
| Real-device / human acceptance | A real authorized person completes defined work on the actual candidate and device | Production rollout or unrelated paths |
| Controlled production verification | Separately authorized tested deployment or specific operational action, verified at exact revision | Future guarantee or authority to start unrelated work |

A screenshot is visual evidence, not proof that a button works. A test assertion is not a test run. An AI persona's opinion is not a human test. A developer report is not an independent execution. If using independent agents, identify the observed invocation and reviewer distinct from implementer; if using a role-based simulation, label it as such. Preserve dissent and counterexamples.

## Independent acceptance checklist

For each applicable item, record PASS, FAIL, BLOCKED, or NOT APPLICABLE with the reason and evidence. **Do not mark PASS without evidence.** A blocked critical gate stops progress into dependent execution. If an item has only a recommendation, it stays proposed.

### Discovery and authorization

- [ ] A beginner can explain their goal and understand the proposed next action. The assistant asks one consequential unanswered question per turn, recommends a default with a reason, and never repeats a settled question. An experienced user can supply settled information and skip tutorial material.
- [ ] Known AI product, model, device/execution access, plan, spending budget, actual current quota or explicitly unknown, and experience are recorded only as needed. Project goal, type, existing work, target deployment and dependencies are identified. Do not invent plan capabilities, prices, available credits or quotas.
- [ ] The smallest complete solution preserves existing required behavior, security, usability and documented constraints. Unnecessary dependencies, redesign, new infrastructure and repeated tests are excluded.
- [ ] Consequential actions require explicit owner approval. Implementation authority does not automatically include publication, deployment, purchases, external communication, real customer data, financial actions or infrastructure changes.

### Planning and work

- [ ] Dynamic roles are justified by the task. No unnecessary whole-team debate. A critical independent check has a genuinely separate verified reviewer; self-review is not accepted as independent.
- [ ] Requirements specify observable acceptance criteria, exact scope, dependencies, responsible roles, checkpoints and expected evidence. Existing verified work is reused.
- [ ] Only authorized files, actions and resources are changed. Project boundaries and task dependencies are enforced by the available mechanism, not by role labels alone.
- [ ] Follow-up work is bounded and stopped on missing access, spent allowance or unresolved material risk. No instructions to evade quotas or permission checks. No hidden paid calls. Preserve completed work before resuming.

### Verification

- [ ] The exact candidate is identifiable (version or immutable commit; artifact digest when relevant). Every test report identifies that candidate, its environment and outcome, including mocks or synthetic fixtures.
- [ ] Tests cover required normal outcomes, validation failures, authorization boundaries, and relevant concurrency/replay/error/recovery cases. Example fake-credit demo: starting/ending fake balances, duplicated event ID rejected or idempotent, invalid and unauthorized events cause no mutation. No calls to live payment systems.
- [ ] If the project exposes an interface, a first-time user can identify the next action, understand errors and complete the flow without hidden developer context. Use actual evidence for interactive behavior. Check relevant device sizes, keyboard/accessibility and failure states rather than screenshots alone.
- [ ] For alpha decision helpers, verify missing-input question selection, settled-value skipping, experienced-user route, proportional roles, unknown/zero-budget handling, safe provider fallback, conditional stages, missing/stale/unapproved evidence rejection, and required independent reviewer. No claim that a local result authenticates the caller or grants permission.
- [ ] If an MCP adapter is included, verify actual tool schema and local round-trip against the exact candidate and explicitly name the transport and SDK/host. If unavailable, record BLOCKED/NOT APPLICABLE and keep manual use separate. No unsupported promises of automatic cross-account messaging, sampling or orchestrated agents.
- [ ] Independent reviewer verifies the exact final version and preserved evidence, identifies any blocker, and recommends PASS/HOLD for the defined scope. Re-test changed paths only; do not rerun settled work solely for a new document or unchanged artifact.

### Beginner documentation from zero

- [ ] A usable README explains purpose, target audience, prerequisites, terms and limitations. Quickstart is reproducible with no secret data.
- [ ] Setup and everyday operation instructions explain what each component does, where data is stored, how to use important controls and why, expected errors, roles and minimum permissions.
- [ ] If the product handles persistent data, explain how to make an independent backup and restore safely into a test environment, what is included, checksum/evidence, credential protection, and a verified recovery procedure. Never claim a backup can be restored without a restoration check. Include platform/mobile constraints.
- [ ] If code exists, distinguish architecture, data model, operation logic, configuration, interfaces, tests, deployment and rollback; explain terms plainly. A changelog or issue history supplements rather than replaces a user/maintainer guide.
- [ ] Instructions match current code/environment and clearly mark optional alternatives, provider compatibility, unsupported features and unverified procedures. No secrets in documentation, test fixtures, logs, screenshots or links.

## Public-alpha release checklist

These checks apply when a project prepares a public release, not as permission to change repository visibility.

- [ ] Review exact final alpha tree, README links, paths, dependencies and reproducibility from a clean environment. Record independent verification and remaining limits. Mark failed or unavailable checks honestly rather than invent passing results.
- [ ] Review each file intended for publication for personal/project names, customer details, real credentials/keys, account or resource IDs, private URLs, operational metadata, screenshots, logs, issue links and hidden file data. Use neutral fictional examples only.
- [ ] Review relevant licenses and copyright notices for every included upstream instruction, code, asset and dependency; preserve applicable notices and attribution. Do not assume that because a source is publicly accessible it is approved for redistribution. Include an explicit project license for newly contributed material before public release. Do not claim a license that has not been approved.
- [ ] Do not copy the private repository's history, branches, tags, issues, comments, action logs, artifacts, authorship details or other sensitive metadata into a public release by default. A new working folder or branch does not erase existing Git history. For a public package, prepare a clean reviewed export of intended files; verify the resulting history and metadata. Keep the private original intact.
- [ ] Git housekeeping uses non-destructive inspection and ordinary authorized changes: check current branch/status and exact refs, preserve checkpoints and avoid duplicate tracked outputs; do not rewrite history, force-push, delete branches/tags, discard user changes, or change visibility without explicit authorization. If accidentally published material is found, stop publication and request a qualified cleanup decision; deleting the current file alone is insufficient.
- [ ] Confirm least-privilege access, no unexpected data flow, no unreviewed scripts or paid API calls, and no production connections. A user-supplied budget or provider name does not authorize a connector, spend or deployment.
- [ ] Public wording distinguishes portable instructions, local decision helpers, optional MCP transport and any real independently executed orchestration. It does not promise third-party compatibility, automatic agent wakeup, remote identity or commercial readiness beyond actual demonstrated evidence.
- [ ] Owner explicitly approves the exact sanitized public export, license, visibility and any release action. Until then keep the repository private. No automatic release, even if all technical checks pass.

For non-release work, use this list proportionally. An ordinary chat question does not require an independent reviewer, Git history inspection, an MCP installation or a release checklist.

# God Above All Councils

God Above All Councils is a way to organize AI-assisted project work. It helps a person explain what they want, choose a small useful plan, assign the right kinds of reviewers, and decide what has actually been verified.

You do not have to know how to code. Start with a goal, not a list of technical tools. If you already have a project and know the technical details, provide them upfront and skip the beginner interview.

**Status: early alpha (0.1.0a1).** This is a local decision-support toolkit and portable assistant skill, not a hosted service or an autonomous multi-provider agent orchestrator. The core and local MCP transport have been tested; real agent dispatch, shared persistent queues, provider-specific integrations and end-user acceptance have not.

## What you can do

- Explain a project in everyday language. The assistant asks **one unanswered, consequential question at a time**, suggests a practical answer, and respects decisions already made.
- Make a plan that fits your device, AI access, experience, budget, and actual available allowance. Unknown does not mean unlimited.
- Use the smallest relevant team. Routine work can proceed with one assistant; a release still requires independent review. A simple task may need one person or assistant; significant changes may need an engineer, independent reviewer, security reviewer, designer, or documentation specialist.
- Track what the team promised, what it did, what remains unverified, and what requires your approval.
- Keep project documentation understandable from the beginning, not only a history of changes.
- Carry settled decisions into a handoff; persistent task storage and automatic recovery are not included in this alpha.

## Three ways to use it

| Approach | What it means | What it does **not** mean |
|---|---|---|
| Chat-first methods | Use the reasoning and review instructions with your existing assistant. You can work without installing tools. | A persona or role label does not create another independently executing agent. |
| Local decision helpers | The alpha Python interface defines onboarding, routing, stages, and evidence gates. Use it only in an environment where the exact code and tests have been verified. | A returned plan does not run work, grant access, schedule tasks, enforce real-world permissions, or provide account balances. |
| Optional MCP interface | Model Context Protocol (MCP) is a way for a compatible AI host to call exposed tools. This is an optional adapter, subject to the installed SDK and host capabilities. | MCP does not wake unrelated chats, transfer account permissions, guarantee sampling or independent agents, bypass quotas, or make execution free. |

The portable method can be used on different AI products as text. Tool access, local execution, subscriptions, provider features, agent delegation and MCP availability differ. Check the actual environment; do not assume parity between providers. Do not install an adapter or add a paid service just to answer a simple question.

## How a project moves forward

1. **Discover:** establish the goal, current constraints, unwanted changes and what success looks like.
2. **Plan:** choose the smallest complete path, relevant roles, dependencies, acceptance criteria and evidence.
3. **Approve:** ask the project owner to approve material choices, spending and consequential side effects before execution.
4. **Implement:** authorized work stays within the designated project and test environment.
5. **Verify:** check exact artifacts and actual tests. Separate reviewer identity from the implementer when independent review is required. A cold first-use AI evaluation is not a real person's test.
6. **Hand over:** explain results, unresolved defects, version, instructions, backup/recovery and next decision. A passing isolated test does not itself authorize deployment, publication or use with real records.

For urgent routine work, skip irrelevant stages rather than creating an elaborate process.

## Local alpha verification

From this package directory run `python -B -m unittest discover -s tests -v`. The base tests are offline; if the pinned optional MCP SDK is present, the real local stdio integration test also runs. When the MCP SDK is unavailable a skipped test must be reported as such. No external model API, paid service, host-specific connector or remote agent is required by those tests. Do not extrapolate local results to a public deployment or every client host.

## Start here

Use the portable [Council skill](skills/council/SKILL.md) as assistant instructions, or install the optional MCP adapter following the quickstart. No model API key is required by the local tools.

- [Beginner and expert quickstart](docs/QUICKSTART.md) — one question per turn, a harmless fake-credit top-up demonstration, and optional local interface.
- [Quality gates and release checklist](docs/QUALITY-GATES.md) — proof, test criteria, budget, privacy, documentation, and public packaging.

## Safety and control

The owner retains the final decision. Keep sensitive information out of chat, logs, screenshots, repository issues and example files. Use only fake data for demonstrations. Use minimum permissions, scoped test credentials and separate test environments. Never purchase, deploy, publish, change production data, expose private material or grant broad access because a model suggested it. A consensus or a checklist is not authorization, and an unverified failure or missing evidence must stay visible.

No tools are promised merely because a role is listed. If an integration is unavailable, say so and use the manual method rather than pretending it ran. Avoid repeated audits and unnecessary model calls. Use the existing licensed, reviewed tools before considering a new dependency.

# Quickstart: from an idea to a verified outcome

You can follow the chat-only path on a phone, tablet or computer. No Git, code, API key, server, or additional subscription is required to describe the idea. Actual implementation later depends on your authorized environment. This early alpha provides local decision tools; real external agent coordination is not implemented.

## 1. Start with one ordinary sentence

Open the AI assistant you already use. Say:

> Help me organize this project using God Above All Councils' method. I want to build a tiny demo where someone can add fake credits to a pretend account. Ask only one important unanswered question per turn. Recommend a sensible default with a reason. Use fake data, no real payments, no new expenses, and no production changes. Start with the smallest complete plan, verify evidence and stop for approval before any consequential action.

This example uses **fictional credits**, not money or a real customer account. Example: starting balance 20 fake credits + one accepted fake top-up of 5 = 25. A repeated event ID must not add 5 again. Never connect this demonstration to a payment provider or use card details.

The assistant should understand the goal and ask the next missing question, not repeat facts already given.

Example turn:

> **Question:** Is this just a local demonstration or does it need to be publicly online?
>
> **Recommendation:** Local demo first. It meets the learning objective with no real payment, no external deployment and no additional spending.

Answer in your own words. Once the answer is settled, move to the next important uncertainty. Do not create a questionnaire with many questions at once.

## 2. Establish constraints as needed

The assistant should establish the following facts through available context and single-question turns. If already known, do not ask again. If unknowable, record **unknown**, recommend a bounded conservative choice, and ask only if the missing fact blocks work.

| Fact | Why it matters |
|---|---|
| AI product / provider currently used | Determines real tool and connector support. |
| Actual model or reasoning configuration | Helps match task complexity; not every setting is adjustable. |
| Device and execution access | Phone-only, browser, local computer or authorized cloud environment have different capabilities. |
| Subscription/plan | Some features may differ even in one workspace. Do not infer access from a product name. |
| Spending budget and permitted expenses | Zero budget means no purchases or paid API calls. Even resources advertised as free may have limits; check current availability. |
| Actual applicable quota or allowance | Read a current usage screen or tool when supported, otherwise record unknown. Never invent remaining tokens or resets. |
| Experience level | Beginners get plain language and step-by-step guidance; experts skip settled basics. |
| Goal, project kind, existing work | Prevents unnecessary rebuilds and unrelated changes. |
| Target environment and deployment intent | Local, test-only, or public are different scopes; deployment remains separately approved. |
| Existing tools/dependencies | Reuse verified compatible tools rather than install more by default. |

Do not ask the owner to copy messages between agents when a verified communication route exists. If there isn't such a route, explain the limitation and provide a concise manual handoff. GitHub issues preserve messages; they do not automatically wake a separate chat merely because a message is posted.

## 3. Choose the minimum team

The coordinator matches work to need, not a fixed number of agents:

- An **advisor** compares alternatives and important tradeoffs, challenges assumptions, and recommends a decision.
- A **lead engineer** implements only approved scope and provides exact evidence.
- An **independent reviewer** checks the result critically and must not approve their own implementation where independent review is required.
- A **security reviewer**, **UI/UX reviewer**, **documentation specialist**, **resource controller**, or **ordinary-user reviewer** is useful only when their perspective matters. The ordinary-user evaluation gets the same interface and explanation a first-time user would really receive, without hidden developer context.

For routine execution, a lead-only strategy can be sufficient. The full release gate always requires a distinct independent reviewer; one agent cannot certify its own release. These are proposed responsibilities, not proof of independent agents. If the host offers actual independent invocations, record the real execution identities. Separate role-play perspective from independent testing. One small clarification should not summon the whole council.

For the fictional credits demo, a sensible route is lead engineer + independent reviewer; add security review for authorization or repeated event handling; add UI/UX and an ordinary-user review only if there is an interface. Do not deploy anything just to prove a local demo.

Example acceptance criteria: a valid fake event adds the expected amount once; duplicate event IDs don't change balance again; invalid, missing or unauthorized inputs don't change balance; result and failure states can be understood; no real account or payment connection.

## 4. Experienced-user shortcut

Provide settled facts and request only unresolved blockers. Example structured input:

- **Profile:** AI product, model, device, plan, budget, actual quota (or explicitly unknown), experience.
- **Project:** goal, kind, existing implementation or none, intended deployment, dependencies.

State required behavior, constraints, already-verified artifacts and accepted evidence. Then ask:

> Skip the beginner explanation. Reuse the existing project and settled decisions. Ask only one material unresolved question if needed, recommend roles proportional to scope, and produce the smallest complete plan with acceptance criteria. Treat every deployment, purchase, public release and production change as separately gated.

## 5. Optional local interface

If an authorized environment has Python and the exact alpha package, the intended decision-helper interface is:

```text
council.onboarding.next_question(profile, project)
council.onboarding.readiness(profile, project)
council.routing.recommend(profile, project, finding=None)
council.workflow.required_stages(project)
council.workflow.evaluate_gate(stage, evidence, project)
```

Try the core from a Python shell in this directory:

```python
from council.onboarding import next_question
from council.routing import recommend

project = {"goal": "Build a local fictional credits demo", "kind": "web"}
print(next_question({}, project))
print(recommend({"ai": "My existing assistant", "budget": 0}, project))
```

The first call asks for the next missing profile fact. The second returns an advisory plan, not an agent action.

Use Python dictionaries with the established profile keys `ai`, `model`, `device`, `plan`, `budget`, `quota`, and `experience`; project keys `goal`, `kind`, `existing`, `deployment`, and `dependencies`. The question result has `key`, `target`, `question`, and `recommendation` when another answer is needed. For the shared project-kind vocabulary use software, web, app, service, library, cli, documentation, research, or other (common aliases such as tool and website are accepted). Evidence gates additionally require the current positive numeric requirement version, full commit SHA and implementation actor. Their evidence records include version, commit, actor, kind, reference and verdict. Verify the actual implementation's input/output and tests before using it or integrating automation. A returned readiness or gate result is a recommendation about recorded evidence, not proof that the evidence is authentic or a grant of permission.

Use a reviewed Python 3.10+ environment. To run the local tests from this package directory without installing the base package:

```shell
python -B -m unittest discover -s tests -v
```

The optional MCP test is skipped when the MCP SDK is unavailable. The alpha pins `mcp==1.29.0`; verify dependencies and obtain any installation/network authorization first. If you choose to install the optional extra in an approved isolated environment, use `python -m pip install ".[mcp]"`. This may retrieve dependencies. No paid model API is required by the adapter. The installed console entrypoint is `council-mcp`. From the alpha package directory the equivalent optional stdio entrypoint is:

```shell
python -m council.server
```

This requires the reviewed optional MCP SDK and a host capable of connecting to the server's actual transport. The local stdio entrypoint and tool round-trip were tested with the pinned SDK; verify your own host configuration before using it. Do not install packages or change host permissions merely because the command appears here. Python or MCP unavailable? Use the chat-first path. Neither a local script nor an MCP invocation connects separate accounts, starts independent model workers, or authorizes external actions by itself. Avoid sharing API keys or session credentials to make it work.

## 6. Connect the skill or MCP to an AI host

For a chat-only assistant, supply [`skills/council/SKILL.md`](../skills/council/SKILL.md) as project instructions. For a coding agent that supports directory-based skills, consult its own documentation for the supported installation directory. If it supports local stdio MCP servers, configure a server that runs `council-mcp` from your installed environment (or the absolute path to that executable). Do not assume every Codex, Claude Code, Gemini or other client version supports the same configuration; this alpha has not certified those clients. The host decides whether it can invoke tools or delegate real agents. Keep private project records out of public issues.

## 7. End with an honest handover

Report the exact artifact/version, tests actually run, evidence links, results, unresolved findings and recommended next step. Include what wasn't verified. If a project exists, leave instructions for a newcomer: what it does, why, how to set it up safely, how to use it, maintain it, back it up, restore it, and what to do if something fails. Only include verified instructions; label examples and platform assumptions.

For our fake demo, document how to create synthetic data, what each fake state means, how to reproduce the tests and how to reset the test fixture without touching a real account. No actual payment, infrastructure or deployment is implied. If you want to publish, wait for the [release quality gates](QUALITY-GATES.md) and explicit owner approval.

# Alpha verification

The local decision engine and MCP stdio adapter were exercised with Python 3.12.16 and MCP Python SDK 1.29.0. The suite includes onboarding, routing, shared input schemas, lifecycle gating, and six real stdio requests covering five tools. No external model API or live service was contacted.

Independent focused review reproduced and verified corrections for exhausted shared/per-agent quota and the distinction between routine lead-only execution and independent release review. The complete suite was reported passing, with no skipped tests; a nonfatal SDK forward-reference warning appeared. Run `python -B -m unittest discover -s tests -v` to reproduce the checks in your environment.

This is source and isolated local execution evidence only, not proof of remote agent orchestration, host-specific compatibility, human acceptance, live integration, security certification, or production readiness.

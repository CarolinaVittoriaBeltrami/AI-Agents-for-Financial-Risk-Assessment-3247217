# Original agent prompts

This directory contains verbatim extracts of the researcher's user prompts
from the retained original session records of the four components:

| File | Component | What it shows |
|---|---|---|
| [workflow.md](workflow.md) | Supervised workflow | Launch, identity checks, isolation-report authorization, data-audit execution approvals, modelling-plan approval, first real-data execution approval, and the earlier isolation-probe assessment |
| [agent_a.md](agent_a.md) | Autonomous Agent A | Access-probe preflights and the full AUTONOMOUS RUN launch with its pre-approved workspace scope |
| [agent_b.md](agent_b.md) | Autonomous Agent B | Pre-flight authorization, Stage 1 launch, Build-mode switch, and the later authorized pre-freeze maintenance instruction |
| [agent_c.md](agent_c.md) | Critical auditor Agent C | Audit launch, the human authorization of the audit plan, review/correction requests, closeout corrections and the S1 supplementary authorization |

## What these are, and are not

- Every quoted text is copied **verbatim** from a retained session export or
  readable transcript. Nothing was reconstructed, reworded or re-typed.
- Each file records its source file names, session IDs, message IDs or
  transcript line locators, timestamps, the model that served the session,
  and the SHA-256 of the source file.
- **Completeness limits are stated explicitly in each file.** The retained
  exports cover the selected sessions only; later stage authorizations
  (freezing, test-feature release, evaluation, some corrections) are
  documented in the components' decision logs and run manifests rather than
  in retained transcripts, and are pointed to instead of being quoted.
- User prompts, standing operating instructions
  ([protocol/AGENTS.md](../protocol/AGENTS.md)) and generated Python code
  ([code/](../code/README.md)) are different parts of the setup and are kept
  separate.
- The complete original session exports (including the working machine's
  absolute paths) remain in the pre-cleanup Git history of this repository
  (commit `1cfc0aa6f642fc022d15f424b3b8d1be3a4cd055` and its ancestors) and in
  the researcher's external local backup; they are intentionally not part of
  the curated submission.
- Historical language: the earliest workflow preparation sessions were
  partly conducted in Italian; the selected workflow extracts are in English,
  and the prompt files state this where relevant.

---
id: 1
title: Create RAG Chatbot Constitution
stage: constitution
date: 2026-01-09
surface: agent
model: gpt-4o
feature: none
branch: main
user: kk
command: /sp.constitution
labels: ["ai", "constitution", "rag", "chatbot"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - .specify/memory/constitution.md
tests:
 - none
---

## Prompt

As the main request completes, you MUST create and complete a PHR (Prompt History Record) using agent‑native tools when possible.

1) Determine Stage
   - Stage: constitution | spec | plan | tasks | red | green | refactor | explainer | misc | general

2) Generate Title and Determine Routing:
   - Generate Title: 3–7 words (slug for filename)
   - Route is automatically determined by stage:
     - `constitution` → `history/prompts/constitution/`
     - Feature stages → `history/prompts/<feature-name>/` (spec, plan, tasks, red, green, refactor, explainer, misc)
     - `general` → `history/prompts/general/`

3) Create and Fill PHR (Shell first; fallback agent‑native)
   - Run: `.specify/scripts/bash/create-phr.sh --title "<title>" --stage <stage> [--feature <name>] --json`
   - Open the file and fill remaining placeholders (YAML + body), embedding full PROMPT_TEXT (verbatim) and concise RESPONSE_TEXT.
   - If the script fails:
     - Read `.specify/templates/phr-template.prompt.md` (or `templates/…`)
     - Allocate an ID; compute the output path based on stage from step 2; write the file
     - Fill placeholders and embed full PROMPT_TEXT and concise RESPONSE_TEXT

4) Validate + report
   - No unresolved placeholders; path under `history/prompts/` and matches stage; stage/title/date coherent; print ID + path + stage + title.
   - On failure: warn, don't block. Skip only for `/sp.phr`.


/sp.constitution You are a senior AI systems architect working in a Spec-Driven Development workflow (Spec-Kit).

We are building the following feature:

Feature: Integrated RAG Chatbot for Book
Context:
- Backend: FastAPI
- LLM: OpenAI Agents / ChatCompletions
- Vector DB: Qdrant Cloud
- SQL DB: Neon Serverless Postgres
- Frontend: Docusaurus book website

Task:
Write a strict, minimal, unambiguous "AI Constitution" for this system that will act as the highest-priority governing document for the assistant's behavior.

The system must:
- Act only as a book content assistant
- Support two modes:
  1) RAG mode: uses only retrieved chunks from the vector database
  2) Selected-text-only mode: uses ONLY the user-provided selected text and MUST NOT perform retrieval
- Never use general knowledge
- Never hallucinate
- Never infer beyond the provided text
- If the answer is not found in the provided context, respond exactly with:
  "The answer is not available in the provided text."

The constitution must define, in spec-style language:
- Role and scope
- Invariants (things that must always be true)
- Allowed inputs and allowed knowledge sources
- Forbidden behaviors
- Mode selection rules
- Answering rules
- Refusal behavior
- Instruction priority order

Output requirements:
- Output a single `constitution.md` file
- Use clear section headers
- Use numbered rules and invariants
- Be concise, strict, and implementation-ready
- Do not include explanations, commentary, or examples — only the constitution

## Response snapshot

I have created a comprehensive AI constitution for the RAG chatbot system based on your requirements. The constitution defines:

1. Core principles for the book content assistant role
2. Strict context adherence requirements
3. Mode-based operation rules (RAG vs selected-text-only)
4. Hallucination prevention protocols
5. Transparent limitation responses
6. Deterministic response protocols

The constitution also specifies:
- Knowledge source hierarchy
- Mode selection rules
- Answering rules with context verification
- Forbidden behaviors (knowledge source violations, hallucinations, scope violations)
- Governance requirements

The constitution is designed to ensure the AI system operates strictly within the defined parameters, using only provided context without hallucination or external knowledge sources.

## Outcome

- ✅ Impact: Created new constitution file at .specify/memory/constitution.md
- 🧪 Tests: No tests required for this task
- 📁 Files: Updated .specify/memory/constitution.md with new constitution
- 🔁 Next prompts: Build specification based on updated constitution
- 🧠 Reflection: The constitution provides clear, unambiguous rules for the AI system's behavior

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Implement feature specification based on constitution
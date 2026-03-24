---
name: project-scaffolder
description: >
  Guided project scaffolding that generates a PRD, CLAUDE.md, sprint specs, and hybrid task management
  (SQLite + markdown) for any new project. Use this skill whenever a user wants to start a new project,
  set up a repo, create a PRD, scaffold a codebase, plan sprints, or organize a new initiative. Also
  trigger when the user says things like "new project", "set up a project", "scaffold", "create a PRD",
  "plan this out", "organize this project", "break this into sprints", "I want to build X — help me
  plan it", "help me structure this", "create a kickoff brief", "set up a Claude Code project", or
  "break this into tasks." Even if the user just describes an idea and asks for help structuring it,
  this skill applies. If the user arrives with a partial spec, PRD, or brief and wants to finish
  scaffolding from it, this skill also applies. Do NOT use for modifying an existing PRD or updating
  task status in an already-scaffolded project.
compatibility:
  requires: [bash, sqlite3]
  optional: [mermaid]
---

# Project Scaffolder

A guided framework for turning a project idea into an agent-executable project structure with a PRD, lean CLAUDE.md, hybrid task management, sprint specs, and decision log.

## What This Skill Produces

| Output | Purpose |
|---|---|
| `project-prd.md` | Strategic doc: problem, goals, architecture, pipelines/features, data design, sprint plan, principles, decision log |
| `CLAUDE.md` | Lean agent entrypoint (~50 lines): identity, state location, key rules, "how to find your work" |
| `sprints/sprint-{n}.md` | Per-sprint execution spec with acceptance criteria per task |
| `state.db` | SQLite task management (sprints + tasks tables) — agent queries this to find current work |
| Folder structure | Full repo layout ready for development |

## Anti-Patterns to Avoid

Read these BEFORE starting discovery. Internalize the constraints first.

**During Discovery:**
- **Question dumps:** Never ask 3+ questions in one message. One at a time. If you're batching, you're rushing.
- **Binary questions on design decisions:** Never ask "should we use X?" Offer 2-3 options with tradeoffs and a recommendation.
- **Generating before approval:** The hard gate exists for a reason. No files, no scaffolding, no PRD until the user says "go."
- **Skipping playback:** Always summarize what you heard after each topic area. Assumptions compound.
- **Ignoring existing inputs:** If the user brings a partial spec, don't restart from zero. Inventory what they have, identify gaps, and pick up from there.

**During Generation:**
- **Bloated CLAUDE.md:** If it's over 60 lines, you're putting too much in it. Move details to the PRD or sprint specs.
- **Invented filenames:** Never assume names for existing code. Say "agent will inventory" instead.
- **Waterfall PRD:** Don't detail Sprint 4 at the same level as Sprint 1. Sprint 1-2 get full task tables. Sprint 3+ get goal + exit criteria only — tasks defined when sprint activates.
- **Missing decision log:** Every decision made during discovery must be captured with rationale.
- **Premature abstraction:** Don't design plugin systems, skill frameworks, or generalizable APIs in Sprint 1. Build for the specific use case first.

---

## Workflow: Two Phases

### Phase 1: Guided Discovery (gather requirements)

Before generating anything, walk the user through structured discovery. **HARD GATE: Do NOT generate the PRD, write any files, or scaffold anything until Phase 1 is complete and the user has approved the summary.**

#### Existing Inputs Fast-Path

Before starting discovery questions, check: did the user provide an existing PRD, brief, spec, or partial plan? If yes:

1. Read and inventory what they provided
2. Map their content to the discovery areas below
3. Summarize what's already answered and what's missing
4. Skip to the first unanswered area and pick up from there

This avoids re-asking questions the user already answered in their document.

#### Discovery Principles (borrowed from obra/superpowers)

- **One question at a time.** Do not batch multiple questions into a single message. Ask one, wait for the answer, then ask the next.
- **Multiple choice when possible.** Offer 2-4 concrete options the user can pick from. Open-ended questions are fine when the answer space is too broad to pre-define.
- **Propose 2-3 approaches with tradeoffs.** For any architectural or design decision, always present at least 2 options, name what each prioritizes and trades off, state your recommendation, and let the user choose.
- **Play back before proceeding.** After each topic area, summarize what you heard and confirm. Flag contradictions or gaps.
- **Log every decision.** Every choice the user makes (including picking between approaches) gets recorded with rationale for the Decision Log.

#### Discovery Flow

The discovery follows five topic areas in sequence. Within each area, ask questions one at a time. Move to the next area only after the user confirms the playback summary.

**Area 1 — Problem, Goals & Complexity**

Understand what, why, and how big before anything else. Questions to cover (one at a time):
- What does this project do? What problem does it solve?
- What does success look like? (push for measurable outcomes)
- Who is this built for? Just you? A team? External users?
- What's in scope for v1? What's explicitly out?

After scope is clear, classify the project complexity:

| Size | Signals | Output Scale |
|---|---|---|
| **Small** | Solo tool, single script/pipeline, 1-2 day build | Lighter PRD (skip mermaid diagram, skip data design section if N/A), 1-2 sprints, CLAUDE.md optional |
| **Medium** | Multiple components, some integration, ~1 week build | Full PRD, 2-4 sprints, CLAUDE.md required |
| **Large** | Multi-service, team usage, external APIs, >1 week | Full PRD with all sections, 4+ sprints, CLAUDE.md required |

Propose your classification with rationale. Let the user override. This determines how much scaffolding gets generated — don't over-engineer a weekend script, don't under-plan a platform.

*After these are answered:* Summarize the problem, goals, audience, scope, and complexity tier. Confirm with user.

**Area 2 — System Design**

Now that you know the what, explore the structure. Questions to cover (one at a time):
- What are the major pieces of the system? (pipelines, services, agents, APIs, etc.)
- What data does the system manage? Where does it live?
- What goes in, what comes out? Formats?
- Is there existing code to incorporate? (never assume filenames)
- External dependencies? (APIs, services, data sources)

*For any non-trivial design decision:* **Propose 2-3 approaches.** For each approach, name it clearly (e.g., "Option A: Monolith" vs "Option B: Pipeline per feature"), state what it prioritizes, what it trades off, and which you recommend. Let the user choose.

*After these are answered:* Summarize the architecture and key components. Confirm with user.

**Area 3 — Tech Stack**

Separate from system design — this is about tooling choices, not component relationships. Questions to cover (one at a time):
- What's the primary language and framework?
- Any hard constraints? (must run on X, can't use Y, team only knows Z)
- Infrastructure preferences? (local-first, cloud, containerized, serverless)

*After these are answered:* Summarize the tech stack. Confirm with user.

**Area 4 — Execution Strategy**

How the work gets broken up and verified. Questions to cover (one at a time):
- Given the components identified, what order would you build them? (propose a recommended order with rationale, let user re-rank)
- Testing preferences? (offer options: deterministic only, LLM-as-judge, integration tests, CI/CD)
- Does this project need agent continuity across sessions? (default: yes for medium/large, explain the hybrid model briefly)
- Any project-specific rules or principles to enforce?

*After these are answered:* Summarize sprint order, testing approach, and principles. Confirm with user.

**Area 5 — Final Summary & Approval Gate**

Present the complete discovery summary: problem, goals, complexity tier, architecture (with chosen approaches), tech stack, sprint order, testing strategy, principles, and all logged decisions.

**Ask explicitly:** *"Does this look right? Once you approve, I'll generate the PRD and project structure from this."*

**Do NOT proceed to Phase 2 until the user explicitly approves.**

---

### Phase 2: Generate Outputs

Generate the following files in order. Present each for user review before moving to the next.

#### Step 1: Project PRD (`project-prd.md`)

Read the PRD template: `references/prd-template.md`

Fill in every section using the Q&A answers. The template enforces structure while leaving domain content flexible. For **small** projects, skip sections marked optional in the template. Mandatory sections:

1. **Header** — one-liner, owner, tech stack, status, dates
2. **Problem Statement** — what and why
3. **Goals** — table with success metrics
4. **Architecture** — mermaid diagram + component table + runtime model (skip mermaid for small projects)
5. **Agent Continuity & Task Management** — hybrid model (SQLite state.db + markdown sprint specs). The `state.db` schema is defined once in the PRD template — reference it, don't duplicate it elsewhere. This section is ENFORCED for medium/large projects. Optional for small.
6. **Feature/Pipeline Definitions** — domain-specific, one subsection per major component
7. **Data Design** — schema, folder structure, templates (skip for small if N/A)
8. **Repo Structure** — full folder layout including `state.db`, `sprints/`, `prds/`, `tests/`
9. **Sprint Plan** — Sprint 1-2: full task tables with descriptions. Sprint 3+: goal + exit criteria only, tasks to be defined when sprint activates.
10. **Principles** — project-specific + universal defaults
11. **Existing Code Strategy** — if applicable (never assume filenames)
12. **Testing & Evaluation Strategy** — layered by sprint
13. **Decision Log** — every decision made during Q&A, with rationale and date

#### Step 2: CLAUDE.md

Read the CLAUDE.md template: `references/claude-md-template.md`

Generate a lean (~50 line) entrypoint. It must include:
- Project identity (1-2 sentences)
- "How to orient yourself" — read PRD, query state.db, read sprint spec, execute, update status
- Key rules (project-specific + universal)
- Tech stack summary
- State files table
- Error recovery (see template for guidance)

**CLAUDE.md must NEVER contain task details, sprint specs, or architecture docs.** It only points to where those live.

#### Step 3: Sprint 1 Spec (`sprints/sprint-1.md`)

Read the sprint template: `references/sprint-template.md`

Generate the execution spec for Sprint 1 only. Each task gets:
- **Description:** What to build
- **Acceptance Criteria:** Concrete, testable conditions for "done"
- **Implementation Hints:** Packages, patterns, gotchas (optional but helpful)
- **Test Command:** What to run to verify
- **Dependencies:** Which tasks must complete first

The agent will generate remaining sprint specs when it reaches them.

#### Step 4: Folder Structure

List the full directory tree the agent should create on Task 1.1. Include all folders and placeholder files.

---

## Universal Defaults (enforced on every project)

These structural patterns are always included regardless of domain (scaled by complexity tier):

### Hybrid Task Management
Every medium/large project gets `state.db`. The schema is defined in `references/prd-template.md` section 3.3. Do not duplicate it elsewhere — always reference the PRD as the single source of truth for the schema.

### Agent Session-Start Workflow
Every CLAUDE.md includes this pattern:
1. Read `CLAUDE.md` → understand project identity
2. Query `state.db` → find next ready task in active sprint
3. Read `sprints/sprint-{n}.md` → get acceptance criteria
4. Execute and test
5. Update `state.db` → mark task complete

### Decision Log
Every PRD ends with a decision log table: `| # | Decision | Rationale | Date |`

### Sprint-First Task 1.1
Every project's first task is always: "Initialize repo structure + CLAUDE.md + state.db with sprint/task schema populated."

### Testing Escalation Pattern
Default unless overridden:
- Early sprints: deterministic tests (schema checks, required fields, file existence)
- Later sprints: add qualitative evals as outputs become subjective

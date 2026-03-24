# {Project Name} — Project PRD

> **One-liner:** {one sentence describing what this project does}

**Owner:** {name and role}  
**Runtime:** {primary runtime — e.g., Claude Code + sub-agents, Python CLI, FastAPI, etc.}  
**Language:** {primary language}  
**Complexity:** {small | medium | large}  
**Created:** {date}  
**Last Updated:** {date}  
**Status:** Planning

---

## 1. Problem Statement

{2-3 paragraphs: what problem exists, who has it, why current state is insufficient}

---

## 2. Goals

| Goal | Success Metric |
|---|---|
| {goal 1} | {measurable outcome} |
| {goal 2} | {measurable outcome} |
| {goal 3} | {measurable outcome} |

---

## 3. Architecture

### 3.1 High-Level System

<!-- Skip mermaid diagram for small projects -->

```mermaid
{flowchart showing major components and data flow}
```

### 3.2 Runtime & Agent Model

| Layer | Technology | Role |
|---|---|---|
| {layer} | {tech} | {what it does} |

{If using sub-agents, include a table of agents with scope and which sprint they're introduced.}

> **Agent decomposition principle:** Start with one agent per major component. Only extract specialized roles (planner, tester, reviewer) when a specific quality dimension consistently fails.

### 3.3 Agent Continuity & Task Management (Hybrid Model)

<!-- ENFORCED for medium/large projects. Optional for small. -->
<!-- THIS IS THE SINGLE SOURCE OF TRUTH for the state.db schema. Reference this section from CLAUDE.md and sprint specs — never duplicate the schema. -->

Every agent session reads from and writes to a shared state layer so context is never lost:

```mermaid
flowchart LR
    S1[Session 1] -->|writes| STATE[(state.db + /sprints + /prds)]
    STATE -->|reads| S2[Session 2]
    STATE -->|reads| S3[Session 3]
```

**What gets persisted:**
- Task status in `state.db` (current sprint, current task, blockers)
- {project-specific state items}

#### Task Management: Hybrid (SQLite for state, Markdown for specs)

**Agent workflow on session start:**
1. Read `CLAUDE.md` → understand project identity and state location
2. Query `state.db` → `SELECT * FROM tasks WHERE status IN ('ready', 'in_progress') AND sprint = (SELECT sprint_number FROM sprints WHERE status = 'active') ORDER BY task_order LIMIT 1`
3. Read sprint spec → `sprints/sprint-{n}.md` for acceptance criteria
4. Execute the task
5. Update `state.db` → `UPDATE tasks SET status = 'complete' WHERE id = ?`

**SQLite Task Schema (in `state.db`):**

```sql
CREATE TABLE sprints (
    id INTEGER PRIMARY KEY,
    sprint_number INTEGER NOT NULL UNIQUE,
    title TEXT NOT NULL,
    goal TEXT,
    status TEXT DEFAULT 'planned',   -- 'planned', 'active', 'complete'
    started_at TEXT,
    completed_at TEXT
);

CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sprint INTEGER NOT NULL,
    task_id TEXT NOT NULL UNIQUE,     -- e.g., '1.1', '1.2'
    title TEXT NOT NULL,
    status TEXT DEFAULT 'planned',    -- 'planned', 'ready', 'in_progress', 'review', 'complete', 'blocked'
    dependencies TEXT,                -- JSON array of task_ids
    blockers TEXT,
    task_order INTEGER,
    notes TEXT,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (sprint) REFERENCES sprints(sprint_number)
);
```

---

## 4. {Feature/Pipeline/Component} Definitions

<!-- One subsection per major component. Name these sections based on the project domain. -->

### 4.1 {Component Name}

**Trigger:** {what kicks this off}  
**Input:** {what it receives}  
**Process:** {numbered steps}  
**Output:** {what it produces}

### 4.2 {Component Name}

{repeat pattern}

---

## 5. Data Design

<!-- Skip for small projects if not applicable -->

### 5.1 Folder Structure

```
{project-specific folder layout for data/content}
```

### 5.2 Database Schema

<!-- If the project has a domain-specific database (separate from state.db), define it here -->

```sql
{domain-specific tables}
```

### 5.3 Templates

<!-- If outputs follow a consistent format, define the template here -->

```markdown
{template}
```

---

## 6. Repo Structure

```
{project-name}/
  CLAUDE.md
  README.md
  state.db

  sprints/
    sprint-1.md
    sprint-2.md
    ...

  prds/
    project-prd.md
    {subdirectories as needed}

  {project-specific directories}

  tests/
    {test files}
```

---

## 7. Sprint Plan

<!-- SPRINT DETAIL SCALING RULE:
     Sprint 1-2: Full task tables with descriptions, testing approach, and exit criteria.
     Sprint 3+:  Goal + exit criteria only. Tasks defined when sprint activates.
     This prevents waterfall planning of work you haven't learned enough to plan yet. -->

### Sprint 1: {Title}
**Goal:** {one sentence}

| Task | Description |
|---|---|
| 1.1 | Initialize repo structure + CLAUDE.md + state.db with schema populated |
| 1.2 | {task} |
| ... | ... |

**Testing approach:** {deterministic / LLM-as-judge / both}  
**Exit criteria:** {concrete conditions for sprint completion}

---

### Sprint 2: {Title}
**Goal:** {one sentence}

| Task | Description |
|---|---|
| 2.1 | {task} |
| ... | ... |

**Testing approach:** {testing approach}  
**Exit criteria:** {exit criteria}

---

### Sprint 3: {Title}
**Goal:** {one sentence}  
**Exit criteria:** {exit criteria}

<!-- Tasks to be defined when this sprint activates. -->

---

<!-- Repeat for additional sprints. Sprint 3+ stays light. -->

## 8. Principles

<!-- Include project-specific principles + these universal defaults -->

1. {project-specific principle}
2. {project-specific principle}
3. **Test everything** — run what you build, don't wait for the user to find breakage
4. **Iterative** — get feedback at every sprint boundary, not at the end
5. **No premature abstraction** — build for the specific use case first, generalize later
6. **PRDs track state** — every workstream has documentation; any agent can read it and continue

---

## 9. Existing Code Strategy

<!-- Only include if user has existing code. NEVER invent filenames. -->

{User} has pre-existing scripts for {capabilities}. During Sprint {n}, the agent will browse `existing_code/` to inventory what's available and document each script's capability before wiring them into the project.

| Capability | Used in Sprint |
|---|---|
| {capability} | Sprint {n} |

> **Sprint {n} task:** {User} copies existing scripts into `existing_code/`. Agent inventories them, documents what each does, and clarifies filenames + entry points before integrating.

**Refactor to reusable modules:** Post-MVP, once we know which pieces are stable.

---

## 10. Testing & Evaluation Strategy

| Sprint | Testing Approach | Tracked In |
|---|---|---|
| Sprint 1 | Deterministic: {specifics} | pytest |
| Sprint 2 | {approach} | {tool} |

---

## 11. Decision Log

| # | Decision | Rationale | Date |
|---|---|---|---|
| D1 | {decision} | {why} | {date} |

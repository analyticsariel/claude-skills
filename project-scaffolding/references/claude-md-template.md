# {Project Name}

{1-2 sentence project identity: what this project does and who it's for.}

## How to orient yourself

1. **Read the PRD:** `project-prd.md` is the source of truth for what we're building and why.
2. **Check your current task:** Query `state.db` → `SELECT * FROM tasks WHERE status IN ('ready', 'in_progress') AND sprint = (SELECT sprint_number FROM sprints WHERE status = 'active') ORDER BY task_order LIMIT 1`. If `state.db` doesn't exist yet, your first job is to create it (see Sprint 1, Task 1.1 in the PRD).
3. **Read the sprint spec:** `sprints/sprint-{n}.md` has acceptance criteria and implementation details for each task.
4. **Execute, test, update status:** Do the work, run tests, then `UPDATE tasks SET status = 'complete'` when done.

## Key rules

- **Always test your work.** Run what you build. Don't wait for the user to find out something is broken.
- **If `state.db` exists, trust it.** It's the canonical record of where things stand.
- **If you're unsure, check the PRD.** Architecture decisions are documented there with rationale.
- **Schema lives in one place.** The `state.db` schema is defined in PRD section 3.3. Don't redefine it — reference it.
{project-specific rules — add 3-5 rules derived from Q&A answers}

## Error recovery

If something is wrong with project state, follow this order:

1. **`state.db` missing or corrupted:** Recreate it from the PRD schema (section 3.3) and sprint specs. Populate sprints and tasks from the sprint plan. Mark tasks as `complete` if their outputs verifiably exist.
2. **Sprint spec conflicts with PRD:** The PRD wins. Update the sprint spec to match, note the discrepancy in the decision log.
3. **Task marked complete but output is broken/missing:** Reset the task to `in_progress` in state.db, re-read acceptance criteria from the sprint spec, and re-execute.
4. **Stale state (e.g., resuming after long gap):** Run a quick inventory — check which outputs exist, which tests pass, and reconcile state.db to match reality before picking up new work.

## Tech stack

{bulleted list of languages, frameworks, key packages}

## State files

| File | Purpose |
|---|---|
| `state.db` | Task management — sprints, tasks, status. Schema defined in PRD section 3.3. |
| `sprints/sprint-{n}.md` | Acceptance criteria per task |
{project-specific state files}

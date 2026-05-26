---
name: issue-to-pr
description: >-
  End-to-end workflow that turns a GitHub issue into a reviewed pull request
  for the orange3-bioinformatics repository. Use when the user asks to "fix
  issue #N", "implement #N", "solve issue ...", "open a PR for ...", or
  otherwise wants the agent to plan, implement, test, branch, commit, and open
  a PR for a specific GitHub issue.
---

# Issue to PR

Orchestrate the full GitHub issue → pull request loop for `orange3-bioinformatics`.

## Inputs

- **Issue number** (required), e.g. `#42`.
- **Target remote** — default `origin` (the user's fork). Confirm if upstream `biolab` is intended.
- **Base branch** — default `master`.

## Workflow

Track progress with this checklist:

```
- [ ] 1. Read the issue
- [ ] 2. Plan (delegate to issue-planner)
- [ ] 3. Confirm plan with user
- [ ] 4. Create branch
- [ ] 5. Implement changes
- [ ] 6. Add or update tests (delegate to orange-test-writer)
- [ ] 7. Run tests locally
- [ ] 8. Commit with `Fixes #N`
- [ ] 9. Push and open PR (delegate to pr-author)
- [ ] 10. Report PR URL
```

### 1 — Read the issue

```bash
gh issue view <N> --json number,title,body,labels,url,author,comments
```

Note title, acceptance criteria from the body, linked PRs, and labels.

### 2 — Plan

Delegate to the **`issue-planner`** subagent. Pass the issue JSON or just the number. Expect a plan with scope, files to change, tests to add, risks, and a suggested branch name.

### 3 — Confirm

Post the plan to the user verbatim. **Wait for explicit approval** before any write actions. If the user changes scope, re-plan.

### 4 — Create branch

```bash
git fetch origin
git checkout master && git pull --ff-only origin master
git checkout -b fix/issue-<N>-<slug>
```

Slug: lowercase, hyphenated, ≤4 words derived from the issue title.

### 5 — Implement

- Match existing code style: black, line length 88, isort sections per `pyproject.toml` (`STDLIB`, `THIRDPARTY`, `ANYQT`, `ORANGEWIDGET`, `ORANGE`, `FIRSTPARTY`).
- Keep changes minimal and scoped.
- Use `AnyQt` for Qt imports, never `PyQt5` directly.
- Do **not** edit `.github/workflows/**`.

### 6 — Tests

Delegate to **`orange-test-writer`** with the list of changed files and acceptance criteria. Tests live under `orangecontrib/bioinformatics/tests/` mirroring the source tree.

### 7 — Run tests

Fast (preferred during the demo):

```bash
python -m unittest discover -v --start-directory orangecontrib/bioinformatics
```

Single test file (while iterating):

```bash
python -m unittest orangecontrib.bioinformatics.tests.widgets.test_<module> -v
```

Full CI parity (slow, optional):

```bash
tox -e orange-latest
```

If tests fail, fix and re-run. Do **not** proceed to commit with red tests.

### 8 — Commit

```bash
git add <explicit paths>
git commit -m "$(cat <<'EOF'
<concise title, imperative mood, ≤72 chars>

Fixes #<N>
EOF
)"
```

### 9 — Push and open PR

Delegate to **`pr-author`**. It pushes the branch and runs `gh pr create` filling in `.github/PULL_REQUEST_TEMPLATE.md`.

### 10 — Report

Return the PR URL. If CI fails, optionally invoke the **`babysit`** skill to drive the PR to green.

## Constraints

- Never push to `master`.
- Never force-push.
- Never modify CI workflows to make checks pass.
- Stop and ask the user if:
  - The issue is ambiguous after step 2.
  - The change requires new third-party dependencies.
  - `gh auth status` fails.
  - The working tree contains unrelated dirty changes.

## Failure modes

| Symptom | Action |
|---|---|
| `gh: command not found` | Stop. Ask the user to `brew install gh && gh auth login`. |
| Tests fail unrelated to scope | Stop and report. Do not "fix" by weakening assertions. |
| Issue requires network / dataset | Confirm with user before mocking or skipping. |
| Branch already exists | Append `-v2` or ask the user. |
| PR already exists for the branch | Report it; do not delete or recreate. |

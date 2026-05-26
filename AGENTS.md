# Agent instructions — orange3-bioinformatics

Guidance for AI agents working in this repository.

## Python environment

Always use the shared virtual environment in the parent directory:

```bash
source ../.venv/bin/activate
```

Do not rely on the system `python` or `python3` — they will not have Orange and the add-on installed. After activating, verify with:

```bash
python -c "import Orange; import orangecontrib.bioinformatics"
```

## Project overview

This is the **Orange3 bioinformatics add-on** (`orangecontrib.bioinformatics`). It provides widgets, utilities, and data integrations for bioinformatics workflows in [Orange](https://orangedatamining.com/).

| Area | Location |
|---|---|
| Widgets | `orangecontrib/bioinformatics/widgets/OW*.py` |
| Utilities | `orangecontrib/bioinformatics/utils/` |
| Tests | `orangecontrib/bioinformatics/tests/` (mirrors source layout) |
| Docs | `doc/` |
| Issue → PR workflow | `.cursor/skills/issue-to-pr/SKILL.md` |

## Code style

- **Formatter:** black, line length 88
- **Imports:** isort with sections defined in `pyproject.toml` — `STDLIB`, `THIRDPARTY`, `ANYQT`, `ORANGECANVAS`, `ORANGEWIDGET`, `ORANGE`, `FIRSTPARTY`
- **Qt imports:** use `AnyQt`, never import `PyQt5` directly
- **Scope:** keep changes minimal and focused on the task at hand

## Running tests

Activate the venv first, then run tests from the repo root:

```bash
source ../.venv/bin/activate

# Fast — all bioinformatics tests
python -m unittest discover -v --start-directory orangecontrib/bioinformatics

# Single module
python -m unittest orangecontrib.bioinformatics.tests.test_statistics -v

# Single widget test
python -m unittest orangecontrib.bioinformatics.tests.widgets.test_OWVolcanoPlot -v
```

Full CI parity (slow):

```bash
tox -e orange-latest
```

Do not commit with failing tests.

## Git and pull requests

- Base branch: `master`
- Remote: `origin` (user's fork)
- Branch naming: `fix/issue-<N>-<short-slug>`
- Commit messages: imperative mood, include `Fixes #N` when closing an issue
- Never push to `master`, never force-push
- Do not edit `.github/workflows/**` to make CI pass
- Only commit when explicitly asked
- Use `gh` for GitHub operations (issues, PRs, checks)
- PR body follows `.github/PULL_REQUEST_TEMPLATE.md`

For end-to-end issue resolution, follow `.cursor/skills/issue-to-pr/SKILL.md`.

## Subagents

Specialized agents live in `.cursor/agents/`:

| Agent | Role |
|---|---|
| `issue-planner` | Read-only planning from a GitHub issue |
| `orange-test-writer` | Add or update tests after implementation |
| `pr-author` | Commit, push, and open the pull request |

## Common constraints

- Avoid network calls in tests; mock external services
- Do not add new third-party dependencies without user approval
- Bioinformatics tables require gene annotations (`gene_as_attribute_name`, `gene_id_column` / `gene_id_attribute`, `taxonomy_id`) — see `widgets/utils/data.py`
- Stop and ask the user if the issue is ambiguous, requires new dependencies, or the working tree has unrelated changes

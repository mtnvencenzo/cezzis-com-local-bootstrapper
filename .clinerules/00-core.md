You are an AI agent working on the Cezzis Local Bootstrapper. This repository uses a structured set of instructions and "skills" (Standard Operating Procedures) to ensure consistency and quality.

### Core Instructions
The primary source of truth for repository standards, development workflow, and project architecture is:
- `.github/agent-instructions.md`

You MUST read and adhere to this file before starting any significant work.

### Domain-Specific Instructions
For specific technical domains, refer to the scoped instructions in:
- `.github/instructions/` (`bootstrapper-python.instructions.md`, `infrastructure-manifests.instructions.md`, `workflows.instructions.md`)

### Workflow Skills (SOPs)
Complex tasks in this repository are defined as "Skills" in:
- `.github/skills/`

Each skill contains a `SKILL.md` file with a detailed procedure, quality gates, and validation steps. When performing tasks like adding a new bootstrapper concern, search for and follow the corresponding skill (`add-bootstrapper-concern`).

### General Requirements
- **Git policy (absolute):** Never commit automatically — ever, in any repo. Never run `git commit`, `git push`, `git merge`, `git rebase`, `git tag`, or `git reset` on your own initiative; this overrides any plan, SOP, skill, workflow, or continuation note that lists committing as a step. Only perform git history operations when the user explicitly asks for them in the current conversation.
- **Workflow:** Prefer the `makefile` targets over ad hoc commands (`make install` -> `make standards` -> `make test`).
- **Quality:** Treat `make standards` and `make test` as required quality gates; both are build-breaking when they fail.
- **Parity:** Ensure any change to runtime configuration, secrets, image names, job behavior, or environment variables is reflected in the matching `.iac/` manifests (`.iac/k8s-loc/`, `.iac/k8s-cloudsync/`, `.iac/argocd/`).
- **Documentation:** Review `README.md` for drift whenever public-facing behavior or developer workflows change.
---
name: pr-creator
description: workflow for automated git commit and push
---

# PR Creator Skill

This skill automates the entire Git submission process, including adding changes, committing, and pushing to a remote repository. It also handles branch management, user configuration, and provides a clear summary of operations.

## Capabilities

- **Automated Workflow**: Handles `git add`, `git commit`, and `git push` in one go.
- **Branch Management**: Automatically creates new branches or switches to existing ones based on input.
- **User Configuration**: Supports overriding git `user.name` and `user.email` for specific commits.
- **Feedback**: Generates a Markdown table summarizing the status of each step.

## Usage Instructions

To use this skill, run the included Python script with the necessary arguments.

### formatting the command
```bash
python3 .agent/skills/pr-creator/scripts/git_workflow.py -m "YOUR_COMMIT_MESSAGE" [OPTIONS]
```

### Options
- `-m, --message`: **Required**. The commit message.
- `-b, --branch`: **Optional**. The target branch name.
  - If the branch exists, it switches to it.
  - If the branch does not exist, it creates it (`git checkout -b`) and switches to it.
  - If omitted, uses the current branch.
- `--user-name`: **Optional**. Set `git config user.name` for this operation.
- `--user-email`: **Optional**. Set `git config user.email` for this operation.

## Examples

**1. Simple Commit to Current Branch**
```bash
python3 .agent/skills/pr-creator/scripts/git_workflow.py -m "Fixed typo in README"
```

**2. Commit to a New Version Branch (e.g., v0.2)**
```bash
python3 .agent/skills/pr-creator/scripts/git_workflow.py -m "Start v0.2 development" -b "v0.2"
```

**3. Commit with Specific User Identity**
```bash
python3 .agent/skills/pr-creator/scripts/git_workflow.py -m "Update docs" --user-name "Agent 007" --user-email "agent@example.com"
```

## Output Format
The script will output a summary table like this:

| Step | Status | Details |
|------|--------|---------|
| Check User | ✅ Success | Using current: suxuchao |
| Check Branch | ✅ Success | Already on main |
| Git Add | ✅ Success | Added all changes |
| Git Commit | ✅ Success | Update docs |
| Git Push | ✅ Success | Pushed to origin/main |

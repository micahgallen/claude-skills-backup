# Claude Code Skills Backup

Backup of installed Claude Code skills for easy reinstallation on a new machine.

## Skills Included

| Skill | Description |
|-------|-------------|
| **google-docs-skill** | Google Docs/Drive management with Markdown support ([source](https://github.com/robtaylor/google-docs-skill)) |
| **interview** | Discovery conversations to understand intent before taking action |
| **nano-banana-pro** | Image generation/editing via Google Gemini 3 Pro Image API |
| **opendataloader-pdf** | PDF to Markdown/JSON/HTML conversion |
| **paper-banana** | Publication-quality scientific figures via multi-agent pipeline |
| **skill-creator** | Create, modify, and evaluate Claude Code skills |

## Installation

### Quick Install (all skills)

```bash
# Clone this repo
git clone https://github.com/micahgallen/claude-skills-backup.git

# Copy all skills to Claude Code skills directory
# macOS/Linux:
cp -r claude-skills-backup/*/ ~/.claude/skills/

# Windows (Git Bash):
cp -r claude-skills-backup/*/ ~/AppData/Local/.claude/skills/
# or if your .claude is in home:
cp -r claude-skills-backup/*/ ~/.claude/skills/
```

### Install a single skill

```bash
cp -r claude-skills-backup/<skill-name> ~/.claude/skills/
```

## Notes

- Skills are stored in `~/.claude/skills/` on your machine
- Each skill has a `SKILL.md` with its configuration and trigger description
- After copying, restart Claude Code to pick up new skills

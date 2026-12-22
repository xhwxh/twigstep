# Twigstep

[中文说明](README.md)

Tell your AI assistant what you want to learn. Twigstep helps you choose an outcome, try one task at a time, and build a connected set of notes you can take to your next session.

> I want to learn SQL. I have 20 minutes a day and want to spot errors in a sales report. Give me one small exercise, then wait for my answer.

The coach can prepare the material or work from your own files. It explains what it reads and cites what it used, including the relevant section, page or timestamp. Close reading is reserved for passages worth studying firsthand. A generated exercise is labeled separately from its supporting sources.

## Install for your account

Use a local assistant with Agent Skills support, file access and Python 3.9+ on your PATH. The dashboard generator uses the standard library. An internet connection is needed to look up online sources. The instructions and dashboard currently use Chinese. Ask for coaching in your preferred language.

1. Download the repository using **Code → Download ZIP** on GitHub and extract it.
2. Copy the **entire** `skills/twigstep` folder to the location below. Create its parent directories if necessary. If you already have a folder named `twigstep`, back it up before replacing it.
3. Restart the assistant. Open a separate, writable folder for your learning records and try the prompt below.

| Assistant | Final file to check | Start a session |
|---|---|---|
| [Codex](https://developers.openai.com/codex/skills/) | `~/.agents/skills/twigstep/SKILL.md` | `$twigstep Teach me SQL through practice.` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/twigstep/SKILL.md` | `/twigstep Teach me SQL through practice.` |
| [Gemini CLI](https://geminicli.com/docs/cli/using-agent-skills/) | `~/.agents/skills/twigstep/SKILL.md` | `Use Twigstep to teach me SQL through practice.` |

`~` means your home directory. Codex and Gemini CLI can share the same copy. Install once per computer. Open the same learning folder in any supported assistant to resume.

### Terminal alternative for macOS and Linux

From the extracted repository root, run the following in a terminal. For Claude Code, change the first line to `parent="$HOME/.claude/skills"`. Run once for each location you use.

```sh
parent="$HOME/.agents/skills"
mkdir -p "$parent" && mkdir "$parent/twigstep" && cp -R skills/twigstep/. "$parent/twigstep/"
```

The command stops if the destination exists. You can inspect the included demo by opening [the HTML template](skills/twigstep/assets/atlas.html) locally and selecting **查看示例**.

## What happens next

1. Agree on a practical outcome and review a short roadmap. Each goal follows eight steps from setting the target and checking your starting point through practice, correction, spaced review and independent assessment.
2. Make an attempt. The assistant checks your work and supplies targeted hints. Completing a demonstration alone does not earn mastery.
3. Ask to pause. The assistant saves the next task in Markdown and regenerates **学习图谱.html**. Open the file in a browser. **参考资料** lists references by topic. The dashboard works offline, but external links may require internet access.
4. Next time, open the same folder and ask Twigstep to resume. Due reviews are checked during sessions. There are no background reminders.

Try “Use only the attached manual, cite page numbers and tell me if it leaves something out.” When the assistant cannot read a source, it should say so. A reference helps you check a claim. The dashboard cannot verify the content of a source.

## Your notes and privacy

By default, a new workspace lives in `LearningStudio/` under your working folder. Open that directory as an Obsidian vault if desired. Markdown holds the records. The HTML is a generated snapshot. Keep notes in **我的补充** for additions that should stay outside the dashboard. Back up the entire workspace, including attachments.

Keep personal workspaces separate from public repositories. The HTML embeds learning history. Your assistant's own data settings still apply. Check permissions before using private course material.

If the skill is missing, check the path above and confirm that `scripts/` and `assets/` sit beside `SKILL.md`. If the dashboard is stale, ask Twigstep to refresh it from Markdown. Run `python3 -B -m unittest discover -s tests` from the repository to check the storage workflow without installing the skill.

## License

Twigstep is released under the [MIT License](LICENSE).

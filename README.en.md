# Twigstep

[中文说明](README.md)

Tell your AI assistant what you want to learn. Twigstep helps you choose an outcome, try one task at a time, and build a connected set of notes you can take to your next session.

> I want to learn SQL. I have 20 minutes a day and want to spot errors in a sales report. Give me one small exercise, then wait for my answer.

The coach can prepare the material or work from your own files. It explains what it reads and cites what it used, including the relevant section, page or timestamp. Close reading is reserved for passages worth studying firsthand. A generated exercise is labeled separately from its supporting sources.

## Quick start

Choose one method to install Twigstep for your account across projects on this computer. Use a local assistant that supports Agent Skills and can read and write files. Saving progress and building the dashboard require Python 3.9+ with its standard library.

### Option 1 · Ask your assistant to install Twigstep

Paste this into Codex, Claude Code or Gemini CLI.

```text
Install skills/twigstep from https://github.com/xhwxh/twigstep as a user-level skill for this assistant. Use your built-in installer if available, or copy the entire skill directory without upgrading Node.js. Ask before replacing an existing installation. Check SKILL.md, scripts, assets and the Python version, then tell me where you installed Twigstep and how to start my first lesson.
```

If your assistant cannot access GitHub or write to your home directory, use the terminal or manual steps below.

### Option 2 · Run one command

The [Skills CLI](https://github.com/vercel-labs/skills) requires Node.js 22.20.0 or newer. Check with `node -v`. This command installs from GitHub for your account across projects (`-g`). Confirm your preferred tools if prompted.

```sh
npx skills add xhwxh/twigstep -g
```

To target all three assistants at once, use this command instead.

```sh
npx skills add xhwxh/twigstep -g -a codex claude-code gemini-cli
```

<details>
<summary>Manual installation without Node.js</summary>

1. On GitHub, choose **Code → Download ZIP** and extract it, or use an existing copy of the repository.
2. Copy the entire `skills/twigstep` folder into `~/.agents/skills/` for Codex and Gemini CLI, or `~/.claude/skills/` for Claude Code. The tilde means your home directory. Create missing parent directories and back up any existing installation first.
3. Check the final path against the table below. The `scripts/` and `assets/` directories should sit beside `SKILL.md`.

On macOS and Linux, you can also run the following from the repository root. For Claude Code, change the first line to `parent="$HOME/.claude/skills"`. The command stops if the destination exists.

```sh
parent="$HOME/.agents/skills"
mkdir -p "$parent" && mkdir "$parent/twigstep" && cp -R skills/twigstep/. "$parent/twigstep/"
```

</details>

## Start your first lesson

Open a separate, writable learning folder. Start a new conversation with the prompt for your assistant. If it does not recognize Twigstep, restart it and check the installation path.

| Assistant | Default path | First prompt |
|---|---|---|
| [Codex](https://developers.openai.com/codex/skills/) | `~/.agents/skills/twigstep/SKILL.md` | `$twigstep Teach me SQL through practice.` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/twigstep/SKILL.md` | `/twigstep Teach me SQL through practice.` |
| [Gemini CLI](https://geminicli.com/docs/cli/using-agent-skills/) | `~/.agents/skills/twigstep/SKILL.md` | `Use Twigstep to teach me SQL through practice.` |

Expect a question about your goal or a small task, followed by a pause for your answer. Open the same learning folder to resume in another assistant. Online research requires internet access. The skill instructions and dashboard use Chinese, and you can ask for coaching in your preferred language.

To preview a sample workspace, open [the HTML template](skills/twigstep/assets/atlas.html) locally and select **查看示例**.

## Practice and review

1. Agree on a practical outcome and review a short roadmap. Each goal follows eight steps from setting the target and checking your starting point through practice, correction, spaced review and independent assessment.
2. Make an attempt. The assistant checks your work and supplies targeted hints. Completing a demonstration alone does not earn mastery.
3. Ask to pause. The assistant saves the next task in Markdown and regenerates **学习图谱.html**. Open the file in a browser. **参考资料** lists references by topic. The dashboard works offline, but external links may require internet access.
4. Next time, open the same folder and ask Twigstep to resume. Due reviews are checked during sessions. There are no background reminders.

Try “Use only the attached manual, cite page numbers and tell me if it leaves something out.” When the assistant cannot read a source, it should say so. A reference helps you check a claim. The dashboard cannot verify the content of a source.

## Your notes and privacy

By default, a new workspace lives in `LearningStudio/` under your working folder. Open that directory as an Obsidian vault if desired. Markdown holds the records. The HTML is a generated snapshot. Keep notes in **我的补充** for additions that should stay outside the dashboard. Back up the entire workspace, including attachments.

Keep personal workspaces separate from public repositories. The HTML embeds learning history. Your assistant's own data settings still apply. Check permissions before using private course material.

If the dashboard is stale, ask Twigstep to refresh it from Markdown. Run `python3 -B -m unittest discover -s tests` from the repository to check the storage workflow without installing the skill.

## License

Twigstep is released under the [MIT License](LICENSE).

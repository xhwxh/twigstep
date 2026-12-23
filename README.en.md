# Twigstep

[中文说明](README.md) · [Install](#quick-start) · [How levels work](#how-levels-work)

An AI coach that teaches you by having you practice. Tell it what you want to be able to do. It breaks the goal into small steps, gives you one exercise at a time, corrects your work, and tests you again days later. **You have learned something when you can still do it on your own another day.**

> I want to learn SQL so I can spot errors in a sales report. Give me one small exercise, then wait for my answer.

![Sample dashboard showing the learning path, current step and level](docs/atlas-demo.png)

*The dashboard with demo data. Its interface is in Chinese.*

## Is it for you?

| Good fit | Not a good fit |
|---|---|
| You want to be able to do something, like write SQL or present in English | You just want a quick answer |
| You are willing to try first, make mistakes and be corrected | You want AI to do the task for you |
| You can come back for reviews on other days | You only plan to study once |

## What happens the first time

Each turn is one question or one small action, and the coach waits for you. You decide how long to study and can stop at any time.

1. **Choose a folder.** The coach asks whether to create `MyLearning/` in the current directory to save your records. You can pick another directory and name. Nothing is created until you agree.
2. **Set a goal.** You say what you want to learn. You and the coach agree on what you will be able to do on your own, and it drafts a short roadmap.
3. **Find your starting point.** You do one small task. You can skip what you already know.
4. **Try first.** You make an attempt. Getting it wrong is normal.
5. **Correct it.** The coach starts with a small hint. It demonstrates only after you get stuck twice, then asks you to redo it with the material closed.
6. **Wrap up.** Say "let's stop here" at any time. The coach saves your progress, your mistakes and your next task.

## How one goal works

Every small goal follows eight steps. The coach guides you, so you don't need to memorize them.

| Step | What you do |
|---|---|
| 1 Set the goal | Agree on what you will produce and what counts as a pass |
| 2 Diagnose | Do one small task to find your starting point |
| 3 Break it down | See the goal split into 2–4 key parts and start with the weakest |
| 4 Try first | Make your own first version |
| 5 Fill the gap | Use hints to fix where you got stuck |
| 6 Correct | Revise your own work and understand what went wrong |
| 7 Review | Do it again later without notes |
| 8 Final check | Solve a problem you have not seen, on your own |

## How levels work

**With hints, the highest you can reach is level 3. You reach level 4 when you can still do it on your own another day.**

| Level | Meaning | What you need to show |
|---|---|---|
| Untested | No evidence yet | You have not tried a task |
| 0 | New to you | You have never come across it |
| 1 | Heard of it | You can say what it is for |
| 2 | Can follow | After a demonstration, you can repeat it and explain each step |
| 3 | Needs hints | You can solve a new problem with hints |
| **4** | **Mastered** | **You solve two different problems on your own, on two different dates** |
| 5 | Can teach it | After level 4, you solve an exception on your own and explain the topic clearly to the AI |

- **On your own** means no hints, no notes and no AI. If you use any of them, it counts as practice.
- **Starting level.** The first check places you by what you show, up to level 3.
- **Moving down.** If you fail a review, you drop to level 3 if you can do it with hints, or level 2 if you cannot.
- **Moving back up.** Earlier passes no longer count. You need two new passes on two different dates to return to level 4.

### How level 5 is judged

You explain the topic to the AI without notes. The AI plays a beginner who asks questions but gives no hints. It then checks four things, and you need all of them:

1. You say what it is and why it works that way
2. You give a suitable example of your own
3. You say when it does not apply or where it goes wrong
4. You answer two follow-up questions correctly

The AI must quote your own words as evidence for each one. If you miss one, you stay at level 4 and it tells you which.

### An example

Learning SQL JOIN, which combines two tables. This is one possible path. Your pace may differ.

| When | What happened | Level |
|---|---|---|
| Day 1, start | Knows JOIN combines tables but cannot write one | 1 |
| Day 1, middle | Sees a demonstration, then solves a new problem with hints | 3 |
| Day 1, end | Solves a new problem alone | 3, review due |
| Day 2 | Solves a different problem alone | **4** |
| Day 7 | Fails a review, then solves it with hints | 3 |
| Days 8 and 10 | Solves a problem alone both times | **4** |

## How much time it takes

- **You decide how long each session is.** If you are not sure, about 30 minutes is a reasonable start. It is only a suggestion.
- Tell the coach how much time you have and it will plan the amount of practice around it. If you don't, it gives you one small exercise at a time and asks whether to continue.
- The coach does not keep time and will not tell you when time is up.
- The **earliest** you can reach level 4 on a small goal is the next day. Most goals take longer.
- After the first practice, reviews are planned around days 1, 3, 7 and 14. A failed review brings the next one closer, and an easy one pushes it back.
- You can work on other goals while you wait for a review.

## What you get

- **A dashboard** you open in a browser, with your roadmap, levels, practice history and review dates. It works offline.
- **Markdown notes** you can open in Obsidian and add to.
- **Sources for the material used**, with links, sections, pages or timestamps. Exercises written by the AI are labeled.
- **Progress you can carry.** Open the same learning folder in another AI tool and continue.

## What it cannot do

- **It does not remind you to review.** You need to come back and ask to continue.
- **It cannot tell whether you looked at the answer.** Your levels are only as accurate as your honesty.
- **The AI can judge wrongly.** If you disagree, ask for its evidence or try another problem. For skills that matter, also check with tests, an answer key or a real person.
- **It cannot see how you move.** Sports and instruments need a teacher or video feedback.
- **It cannot guarantee that a source supports every claim.** Sources are there so you can check.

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

In your assistant, open the directory where you want to keep your learning records. Start a new conversation with the prompt below. If it does not recognize Twigstep, restart it and check the installation path.

| Assistant | Default path | First prompt |
|---|---|---|
| [Codex](https://developers.openai.com/codex/skills/) | `~/.agents/skills/twigstep/SKILL.md` | `$twigstep Teach me SQL through practice.` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/twigstep/SKILL.md` | `/twigstep Teach me SQL through practice.` |
| [Gemini CLI](https://geminicli.com/docs/cli/using-agent-skills/) | `~/.agents/skills/twigstep/SKILL.md` | `Use Twigstep to teach me SQL through practice.` |

The first time, the coach asks where to put your learning folder:

| Your answer | Result |
|---|---|
| Yes | Creates `MyLearning/` in the current directory |
| Put it in `~/Documents` | Creates `~/Documents/MyLearning/` |
| Put it in `~/Documents` and call it "My Studies" | Creates `~/Documents/My Studies/` |
| I already have one at `~/Notes/SQL` | Continues from your existing records |
| Don't create one | You can still practice, but progress is not saved |

The coach then tells you the full path. **Open that learning folder next time**, or the coach may not find your records. Avoid putting it inside a code project, where your records could be committed to Git. Online research requires internet access.

## Useful phrases

| You want to | Say |
|---|---|
| Continue | Use Twigstep to continue my last session |
| Stop | Let's stop here |
| Get a direct explanation | Just explain this one to me |
| Check your level | What level am I, and what do I need for the next one? |
| Try for level 5 | Let me explain it to you, and you judge |
| Limit the sources | Use only my manual, cite page numbers, and tell me what it leaves out |

## Your notes and privacy

You choose the location and name of your learning folder the first time. The default is `MyLearning/` in the current directory. You can open it as an Obsidian vault. Markdown holds the records. The HTML is a generated snapshot. Keep notes in **我的补充** for additions that should stay outside the dashboard. Back up the entire workspace, including attachments.

Keep personal workspaces separate from public repositories. The HTML embeds learning history. Your assistant's own data settings still apply. Check permissions before using private course material.

If the dashboard is stale, ask Twigstep to refresh it from Markdown. Run `python3 -B -m unittest discover -s tests` from the repository to check the storage workflow without installing the skill.

## License

Twigstep is released under the [MIT License](LICENSE).

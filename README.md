# Twigstep

[English](README.en.md)

告诉 AI 你想学什么，和它一起定目标。每次做一个小练习，练完得到反馈。下次换个 AI 工具，打开同一个学习目录就可以接着学。

> 我想学 SQL，每天有 20 分钟，目标是看出销售报表中的错误。先给我一个小练习，等我作答。

你可以只给主题，也可以指定书、讲义或网站。AI 先读资料，再用自己的话讲解。每次用到资料都给出对应的原文链接、章节、页码或时间点。特别值得精读时，才请你读指定片段。AI 自拟的题目与原理出处分开标明。

## 快速开始

选择下面一种方式安装一次，就能在这台电脑的不同项目里使用 Twigstep。请使用支持 Agent Skills、能读写本地文件的 AI 工具。保存学习记录和生成图谱需要 Python 3.9 或更新版本，无需额外的 Python 包。

### 方式一 · 让 AI 帮你安装

把下面这段话发给你想用的 Codex、Claude Code 或 Gemini CLI。只需让它安装到当前工具的用户目录。

```text
请从 https://github.com/xhwxh/twigstep 获取 skills/twigstep，安装为当前 AI 工具的用户级 Skill。优先用内置安装器，也可以直接复制整个技能目录，无需升级 Node.js。若已有同名安装，先问我再覆盖。完成后检查 SKILL.md、scripts 和 assets，确认 Python 版本，告诉我安装位置和如何开始第一课。
```

如果 AI 无法访问 GitHub 或写入用户目录，改用下面的终端命令或手动安装。

### 方式二 · 在终端运行一条命令

使用 [Skills CLI](https://github.com/vercel-labs/skills) 需要 Node.js 22.20.0 或更新版本。用 `node -v` 查看版本。以下命令从 GitHub 安装，`-g` 表示对当前用户的所有项目生效。按提示确认目标工具。

```sh
npx skills add xhwxh/twigstep -g
```

要同时安装到三个工具，直接改用这一条。

```sh
npx skills add xhwxh/twigstep -g -a codex claude-code gemini-cli
```

<details>
<summary>备用方式 · 手动安装，无需 Node.js</summary>

1. 在 GitHub 选择 **Code → Download ZIP** 后解压。已有仓库副本可直接使用。
2. 将整个 `skills/twigstep` 文件夹复制到对应的用户目录。Codex 和 Gemini CLI 共用 `~/.agents/skills/`，Claude Code 使用 `~/.claude/skills/`。`~` 表示用户主目录。缺少父目录时先创建，已有同名目录时先备份。
3. 确认最终路径与下表一致，且 `scripts/` 和 `assets/` 与 `SKILL.md` 在同一层。

macOS 和 Linux 用户也可以在仓库根目录执行以下复制命令。安装到 Claude Code 时把首行改为 `parent="$HOME/.claude/skills"`。目标目录已存在时命令会停止。

```sh
parent="$HOME/.agents/skills"
mkdir -p "$parent" && mkdir "$parent/twigstep" && cp -R skills/twigstep/. "$parent/twigstep/"
```

</details>

## 开始第一课

打开一个单独的、可写的学习文件夹，新建对话，输入下表中的第一句话。如果工具没有识别 Twigstep，先重启它，再检查安装路径。

| 工具 | 默认安装路径 | 第一次对话 |
|---|---|---|
| [Codex](https://developers.openai.com/codex/skills/) | `~/.agents/skills/twigstep/SKILL.md` | `$twigstep 带我从零开始练 SQL` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/twigstep/SKILL.md` | `/twigstep 带我从零开始练 SQL` |
| [Gemini CLI](https://geminicli.com/docs/cli/using-agent-skills/) | `~/.agents/skills/twigstep/SKILL.md` | `请用 Twigstep 带我从零开始练 SQL` |

教练会和你确认目标或给出一个小练习，等你回答后再继续。跨工具续学时打开同一个学习文件夹。查找在线资料需要联网能力。

想先看效果，可以在本地浏览器中打开 [HTML 模板](skills/twigstep/assets/atlas.html)，点击「查看示例」。

## 学习与复习

1. 和教练商量最终要独立完成的任务，确认学习路径。每个目标依次经过定目标、诊断、拆能力、先尝试、补缺口、纠错、间隔复测和独立验收。
2. 做一次尝试，交回结果。教练根据表现提示和纠错。跟着示范完成后还要经过独立练习和延迟验收。
3. 说「先学到这里」。教练把下一步写进 Markdown，刷新「学习图谱.html」。用浏览器打开，在「参考资料」查看本主题用过的资料及对应知识点。图谱可以离线查看，外部链接可能需要联网。
4. 下次打开同一目录，说「用 Twigstep 继续上次的学习」。教练在学习时检查到期复习项，不会在后台推送提醒。

可以指定「只用我上传的手册，给出页码，没写到的地方请告诉我」。AI 读不到资料时应明确说明。出处方便你回查，图谱本身无法判断原文是否支持某个结论。

## 记录和隐私

新空间默认建在当前工作目录的 `LearningStudio/` 下。用 Obsidian 打开这个目录即可。Markdown 保存原始记录，HTML 是自动生成的快照。「我的补充」区域只留在笔记中。备份时请复制整个学习目录，包括附件。

学习空间与公开仓库分开存放。HTML 内含学习记录，分享前请检查。AI 工具仍会按照各自的数据设置处理内容，使用私人资料前请确认权限。

图谱过期时请教练从 Markdown 刷新。开发者可在仓库中运行 `python3 -B -m unittest discover -s tests` 验证存储流程，无需安装技能。

## 开源许可

Twigstep 采用 [MIT 许可证](LICENSE)。

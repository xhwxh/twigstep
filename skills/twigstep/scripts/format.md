# 学习档案增量

在空间外的临时目录生成 UTF-8 JSON 增量。写入前 read 确认 base，apply 后 check。增量仅用于一次更新，不要保存为第二份数据源。

## Markdown 格式

- README.md 的 rev 和 focus 是工作区状态。topics/<topic>/roadmap.md 保存主题，progress.md 为自动摘要，goals/<id>.md 保存目标，logs/<日期>-<id>.md 保存日志。知识笔记使用 notes/<id>.md 或 shared/<id>.md。文件名使用稳定 ID，标题在 title 和别名中。已有同名文件时先处理冲突。
- 主题、目标、知识、日志正文分别对应 aim、next、note、result。标题下方正文可改，正文以第一个 atlas 标记为界。属性使用脚本生成的平面 YAML 格式（JSON 引号字符串、整数、数组或简单列表），保留 id、order、atlas_type。保留知识关系注释。自动索引区由程序生成，之后的「我的补充」供用户编辑。普通 Markdown 文件无 atlas_type，脚本不改动。手动更改后运行 render。
- goals、nodes、log 可选 files，例如 `["topics/speaking/exercises/pitch/README.md"]`。先在已建主题内创建实际文件，再引用。文件位于主题的 exercises、projects、attachments 或 notes，使用相对路径和正斜线。增量提供列表时保留之前的引用。
- 旧 HTML 通过 migrate 读取 atlas-data 并转换成一个空间。旧版本与当前数据应逐字段相同。迁移不含演示数据。备份及转移整个目录时包括隐藏的 .agents。仅 HTML 不能恢复外部作品和手写补充。
- 如果中断导致 .atlas-writing 残留，先确认没有其他写入者并比对原件和快照，处理完不一致后再移除空锁目录。

## 首次确定路径的最小示例

```json
{"base":0,"focus":"pitch","topics":[{"id":"speaking","title":"技术英语","aim":"让同事能准确复述风险和下一步","time":"每次 15 分钟"}],"goals":[{"id":"pitch","topic":"speaking","stage":"风险沟通","title":"说明当前阻塞","test":"用一句英文说清阻塞和影响","next":"模拟 PM 询问能否周五上线。支付测试未通过，请用一句英语回答。","level":-1,"step":2,"minutes":"10 分钟","needs":[]}],"nodes":[{"id":"risk","title":"风险陈述","goals":["pitch"],"level":-1,"note":"把具体阻塞与业务影响连在一起。"}]}
```

后续示例，按真实回答改写。

```json
{"base":1,"goals":[{"id":"pitch","level":3,"step":6,"due":"2027-02-02","next":"把笼统的描述换成具体的测试状态，再说一遍。"}],"nodes":[{"id":"risk","level":3},{"id":"impact","title":"影响范围","goals":["pitch"],"level":2,"note":"说明风险影响的用户或时间点。"}],"links":[{"id":"r-impact","src":"risk","kind":"需要说明","dst":"impact","why":"只有阻塞事实时，听者还不能判断是否需要改期。"}],"log":[{"id":"e1","goal":"pitch","date":"2027-02-01","kind":"纠错","result":"学员只能说有问题，未点明阻塞。","fix":"把 some problem 换成具体测试状态。"}]}
```

## 规则

- 基础状态固定为 schema 1。base 为 read 返回的 rev 整数，每次成功自动递增。focus 指向当前目标。各数组以稳定的小写字母开头的 ID 更新，允许小写、数字、短横线和下划线。同一 ID 只提供变化字段，嵌套列表整项替换，保留原引用。先检查旧 ID，避免同名覆盖。log 只追加，多次学习不能复用记录 ID。保留旧目标，调整路径可改 needs、stage 并追加调整事件。日期为当地 YYYY-MM-DD，due 设空串可撤销复测。
- 各对象字段如例，time、minutes、needs、due、fix 可省略。nodes 可加 example、source，log 可加 prompt（题目）、source，均纯文本。节点 goals 非空。跨主题概念可挂多个目标。links 是有向的，每条写具体关系与缘由；允许概念成环，目标先修 needs 不可成环。step 为八步序号，level 取 -1 到 5 的整数。目标 next 表示回到该目标后要做的一个具体动作，验收后可写复测动作。
- log.kind 取 规划、诊断、尝试、提示、纠错、独立通过、复测通过、复测未过、验收通过、暂停、调整、待核实。4–5 级目标需要 step 8、两个不同日期的独立成功且较晚一条为验收通过。4–5 级概念需至少一个已验收的关联目标及自身实证。记录失败同时更新等级、步骤、日期和 next。规划和教学示例不能写成学员表现。

## 参考资料

topics、goals、nodes、log 都可写 references。规划依据挂在主题，具体任务和原理挂在目标或知识点，当次解读与纠错依据随日志保存。相同引用跨条目复用原字符串，图谱按主题汇总并显示关联位置。原有 source 仍可读取。

每项为单行纯文本，记录作者或机构、资料标题、原文位置、支撑的判断和版本或查阅日期。网页最后附一个尖括号包围的 http(s) 链接。不要使用 Markdown 链接语法、私有签名网址或本机绝对路径。本地文档用文件名和可核查的位置，不强求网址。示例仅演示格式，请用本轮真正核对过的资料替换。

```json
{"references":["示例机构 · 示例指南 §2 · 练习的判断标准 · 第 3 版 <https://example.org/guide#section2>","用户讲义.pdf · 第 12 页图 3 · 用于比较两种结果 · 第 2 版"]}
```

references 是追加去重列表，增量只需传新增项。错误引用需修正时，更新相应 Markdown 属性并 render，保留纠错日志。没有可核查文献时不要填充占位来源，说明自拟、学员提交或运行证据，未核实的事实记为待核实。

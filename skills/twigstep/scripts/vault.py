"""Markdown source files and derived indexes for twigstep (Python 3.9+)."""
import json
import os
import re
import sys
import tempfile
import subprocess
from pathlib import Path

HEADER = "atlas_type"
START = "<!-- atlas:index -->"
END = "<!-- /atlas:index -->"
MAIN = {"topics":"aim", "goals":"next", "nodes":"note", "log":"result"}
ID = r"[a-z][a-z0-9_-]{0,79}"
EDGE = re.compile(r"^<!-- atlas:edge ("+ID+r") (\d+) ("+ID+r")\n(.+?)\n/atlas:edge -->$", re.M | re.S)
SUBDIRS = ("notes","goals","exercises","projects","logs","attachments")


def ensure(ok, message):
    if not ok:
        raise ValueError(message)


def front(meta):
    rows = ["---"]
    for key, value in meta.items():
        rows.append(f"{key}: {json.dumps(value, ensure_ascii=False)}")
    return "\n".join(rows + ["---", ""])


def parse_front(text):
    head, sep, body = text[4:].partition("\n---\n")
    ensure(text.startswith("---\n") and sep, "缺少 Markdown 属性")
    meta = {}
    key = None
    for line in head.splitlines():
        if line.startswith("  - ") or line.startswith("- "):
            ensure(isinstance(meta.get(key),list), "列表属性错误")
            value = line.lstrip()[2:]
            target = meta[key]
        else:
            key, sep, value = line.partition(":")
            ensure(sep and re.fullmatch(r"[\w-]+", key) and key not in meta,
                   "请使用简单的单行属性或列表，检查重复项 " + line)
            target = None
        raw = value.strip()
        try:
            val = json.loads(raw) if raw else []
        except ValueError:
            if raw.startswith("'") and raw.endswith("'"):
                val = raw[1:-1].replace("''","'")
            else:
                ensure(not raw.startswith(("[", "{", '"', ">", "|")), "不支持的属性格式 " + raw)
                val = raw
        if target is not None:
            target.append(val)
        else:
            meta[key] = val
    return meta, body


def slug(d):
    goals = {g["id"]:g["topic"] for g in d["goals"]}
    names = {}
    for k in MAIN:
        for x in d[k]:
            uid = x["id"]
            if k == "topics":
                rel = f"topics/{uid}/roadmap"
            elif k == "goals":
                rel = f"topics/{x['topic']}/goals/{uid}"
            elif k == "nodes":
                topics = {goals[g] for g in x["goals"]}
                folder = "shared" if len(topics)>1 else f"topics/{next(iter(topics))}/notes"
                rel = f"{folder}/{uid}"
            else:
                rel = f"topics/{goals[x['goal']]}/logs/{x['date']}-{uid}"
            names[k,uid] = rel
    return names


def label(value):
    return re.sub(r"[\[\]|\r\n]", " ", value)


def wiki(path, title):
    return f"[[{path}|{label(title)}]]"

def reference_line(ref):
    title, sep, link = ref.partition("<")
    # Escape Markdown in untrusted titles. Only validated web links use autolinks.
    plain = re.sub(r"([\\\[\]*_\x60~|])", r"\\\1", title)
    return "- " + plain + sep + link


def block(lines):
    return START + "\n" + "\n".join(lines) + "\n" + END


def replace_index(old, generated):
    before, sep, rest = old.partition(START)
    _, close, after = rest.partition(END)
    ensure(sep and close and old.count(START)==old.count(END)==1,
           "索引标记已更改，保留原文件")
    return before + generated + after


def read(root):
    index = root/"README.md"
    ensure(index.is_file() and not index.is_symlink(), "未初始化学习空间")
    meta, _ = parse_front(index.read_text(encoding="utf-8"))
    ensure(meta.get(HEADER)=="workspace", "README.md 不属于这个学习空间")
    d = dict(schema=1, rev=meta["rev"], focus=meta["focus"])
    rows = {k:[] for k in (*MAIN, "links")}
    files = {}
    paths = list((root/"topics").glob("*/roadmap.md")) + list((root/"shared").glob("*.md"))
    for sub in ("notes","goals","logs"):
        paths.extend((root/"topics").glob(f"*/{sub}/*.md"))
    for path in sorted(paths):
        ensure(path.resolve()==path and path.is_file(), f"路径不安全 {path}")
        text = path.read_text(encoding="utf-8")
        if not text.startswith("---\n") or not re.search(r"^atlas_type:",text.split("\n---\n",1)[0],re.M):
            continue
        try:
            m, rest = parse_front(text)
            k = m.get(HEADER)
            if k == "redirect":
                continue
            ensure(k in MAIN, "未知的笔记类型")
            before, sep, tail = rest.partition(START)
            ensure(sep and END in tail and before.startswith("# "), "缺少标题或索引")
            body = before.split("\n",1)[1]
            if k == "nodes":
                for match in EDGE.finditer(body):
                    eid, order, dst, data = match.groups()
                    edge = json.loads(data)
                    rows["links"].append((int(order),dict(id=eid,src=m["id"],dst=dst,**edge)))
                body = EDGE.sub("",body)
                ensure("<!-- atlas:edge" not in body, "知识关系标记不完整")
            row = {key:v for key,v in m.items() if key not in (HEADER,"order","aliases","tags","cssclasses")}
            row[MAIN[k]] = body.strip("\n")
            rows[k].append((m["order"],row))
            files[k,row["id"]] = path
        except (ValueError,KeyError,TypeError,IndexError) as exc:
            raise ValueError(f"{path} · {exc}") from exc
    for k, pairs in rows.items():
        d[k] = [row for _,row in sorted(pairs,key=lambda p:p[0])]
    return d,files


def plan(root, old, data, files):
    """Build all changes in memory. Freeform text outside managed regions survives updates."""
    names = slug(data)
    titles = {(k,x["id"]):x.get("title",x["id"]) for k in MAIN for x in data[k]}
    prev = {(k,x["id"]):x for k in MAIN for x in old.get(k,[])}
    changes = {}
    def link(k,i):
        return wiki(names[k,i],titles[k,i])
    def existing(path):
        ensure(path.resolve()==path, "不能写入符号链接 "+str(path))
        return path.read_text(encoding="utf-8") if path.exists() else None
    def put(path,value):
        before = existing(path)
        if before!=value:
            changes[path]=(before,value)
    def index(path, title, lines, extra="", meta=None):
        raw = existing(path)
        idx = block(lines)
        if raw is None:
            text = (front(meta) if meta else "")+f"# {title}\n\n"+idx+"\n"+extra
        else:
            ensure(old, f"已有文件 {path}")
            text = replace_index(raw,idx)
            if meta:
                prior,body=parse_front(text)
                text=front({**prior,**meta})+body
        put(path,text)
    lines = ["## 学习主题",""]
    for t in data["topics"]:
        i=t["id"]
        progress=f"topics/{i}/progress"
        lines.append(f"- {link('topics',i)} · {wiki(progress,'学习进度')}")
        current=["## 目标与下一步",""]
        for g in data["goals"]:
            if g["topic"]!=i:
                continue
            curr = "当前 · " if g["id"]==data["focus"] else ""
            due = " · 复测 "+g["due"] if g.get("due") else ""
            level = "待测" if g["level"]<0 else "L"+str(g["level"])
            current += [f"- {curr}{link('goals',g['id'])} · 第 {g['step']} 步 · {level}{due}",
                        "  - "+g["next"].replace("\n","\n    ")]
        index(root/(progress+".md"),t["title"]+" · 进度",current)
    if not data["topics"]:
        lines.append("还没有学习主题。在这个文件夹中告诉教练你想学什么，确认路线后会在这里生成入口。")
    if data["focus"]:
        lines += ["","## 继续练习","",link("goals",data["focus"])]
    lines += ["","## 复习安排",""]
    lines += [f"- {g['due']} · {link('goals',g['id'])}" for g in sorted(
        (g for g in data["goals"] if g.get("due")),key=lambda g:g["due"])]
    if lines[-1]=="":
        lines.append("暂无待复习目标。")
    index(root/"README.md","我的学习空间",lines,GUIDE,{HEADER:"workspace","rev":data["rev"],"focus":data["focus"]})
    for k, field in MAIN.items():
        for order,x in enumerate(data[k]):
            uid=x["id"]
            key=(k,uid)
            path=root/(names[key]+".md")
            src=files.get(key)
            raw=existing(src) if src else None
            if src!=path:
                dest=existing(path)
                ensure(dest is None or (dest.startswith('---\natlas_type: "redirect"\n') and
                    parse_front(dest)[0].get("id")==uid), "已有同名笔记 "+str(path))
            title=x.get("title") or (x["date"]+" · "+x["kind"])
            meta={HEADER:k,"order":order,**{a:b for a,b in x.items() if a!=field}}
            if raw:
                prior, body = parse_front(raw)
                for a in ("tags","cssclasses","aliases"):
                    if a in prior: meta[a]=prior[a]
                heading=body.partition("\n")[0]
                suffix=body.partition(END)[2]
                ensure(body.count(START)==body.count(END)==1, "索引标记错误 "+str(src))
                if prev[key].get("title")!=x.get("title"):
                    heading="# "+label(title)
            else:
                heading="# "+label(title)
                suffix="\n\n## 我的补充\n\n"
                meta["aliases"]=[label(title)]
            main=x[field]
            ensure(not any(tag in main for tag in (START,END,"<!-- atlas:edge")), "正文含保留标记")
            items=[]
            if k=="topics":
                items=[wiki(f"topics/{uid}/progress","学习进度"),"","## 路线",""]
                items.extend(f"- {g['stage']} · {link('goals',g['id'])} · {g['test']}" for g in data["goals"] if g["topic"]==uid)
            if k=="goals":
                items=[link("topics",x["topic"]),"","**验收标准**　"+x["test"]]
                items.extend("- 先修 · "+link("goals",p) for p in x.get("needs",[]))
                items.extend("- 概念 · "+link("nodes",n["id"]) for n in data["nodes"] if uid in n["goals"])
                items.extend("- "+wiki(names["log",r["id"]],r["date"]+" · "+r["kind"]) for r in data["log"] if r["goal"]==uid)
            if k=="nodes":
                items=["## 关联目标",""]+["- "+link("goals",g) for g in x["goals"]]
                if x.get("example"): items+=["","**例子**　"+x["example"]]
                for j,e in enumerate(data["links"]):
                    if e["src"]==uid:
                        val=json.dumps({a:e[a] for a in ("kind","why")},ensure_ascii=False).replace("<","\\u003c")
                        main+=f"\n\n<!-- atlas:edge {e['id']} {j} {e['dst']}\n{val}\n/atlas:edge -->"
                        items+=["",f"- {e['kind']} · {link('nodes',e['dst'])}  \n  {e['why']}"]
            if k=="log":
                items=[link("goals",x["goal"])]
                if x.get("prompt"): items+=["","**题目**　"+x["prompt"]]
                if x.get("fix"): items+=["","**纠正**　"+x["fix"]]
            if x.get("files"):
                items+=["","## 实操资料",""]+["- "+wiki(ref,Path(ref).name) for ref in x["files"]]
            if x.get("source"): items+=["","**依据**　"+x["source"]]
            if x.get("references"):
                items += ["", "## 参考资料", ""]
                items.extend(reference_line(ref) for ref in x["references"])
            text=front(meta)+heading+"\n\n"+main+"\n\n"+block(items)+suffix
            if src and src!=path:
                put(src,front({HEADER:"redirect","id":uid})+"已迁移到 "+link(k,uid)+"。\n")
            put(path,text)
    return changes


GUIDE = """
## 开始使用

在支持 Twigstep 的 AI 工具中打开这个学习空间，输入「用 Twigstep 带我学……」或「继续上次的学习」。在 Obsidian 中可把同一文件夹作为仓库打开。用浏览器打开 [学习图谱](学习图谱.html) 查看最近一次生成的进度和知识网络。

每个主题都有路线、进度、目标、知识笔记和日志。练习放在 exercises，项目放在 projects，附件放在 attachments。跨主题共用的知识点只保留一份正文，放在 shared。

## 编辑与备份

可以编辑知识点标题下方的正文，或在「我的补充」中自由添加文字、双链和作品。前者会进入 HTML，后者只在 Markdown 中保留。请保留文件路径、属性和自动索引标记。修改后告诉教练「刷新学习图谱」。在 Obsidian 中手动添加的普通双链由 Obsidian 展示，要让关系出现在 HTML 中，请告诉教练两个概念如何关联。

备份整个学习空间，包括附件和手写补充。单独的 HTML 只保存导出时的学习快照，不含外部作品。
"""


def write(path, text):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
        tmp = Path(out.name)
        out.write(text.encode("utf-8"))
    try:
        if path.exists():
            os.chmod(tmp, path.stat().st_mode & 0o777)
            if sys.platform=="darwin":
                cmd=["/usr/bin/xattr"]
                for key in subprocess.check_output(cmd+[str(path)],text=True).splitlines():
                    if key.startswith("user.library-file-"):
                        val=subprocess.check_output(cmd+["-px",key,str(path)],text=True)
                        subprocess.run(cmd+["-wx",key,val.strip(),str(tmp)],check=True)
            elif hasattr(os,"listxattr"):
                for key in os.listxattr(path):
                    if key.startswith("user.library-file-"):
                        os.setxattr(tmp,key,os.getxattr(path,key))
        os.replace(tmp,path)
    finally:
        tmp.unlink(missing_ok=True)


def commit(root, changes, data, verify):
    dirs=[root/"topics",root/"shared"]
    for t in data["topics"]:
        dirs.extend(root/"topics"/t["id"]/sub for sub in SUBDIRS)
    for folder in dirs:
        ensure(folder.resolve()==folder and (not folder.exists() or folder.is_dir()),"无效目录 "+str(folder))
    completed=[]
    try:
        for folder in dirs:
            folder.mkdir(parents=True,exist_ok=True)
        for path,(before,after) in changes.items():
            ensure(path.resolve()==path and (path.read_text(encoding="utf-8") if path.exists() else None)==before,
                   "文件已变更 "+str(path))
            write(path,after)
            completed.append(path)
        verify()
    except BaseException:
        for path in reversed(completed):
            before,after=changes[path]
            if path.exists() and path.read_text(encoding="utf-8")==after:
                if before is None:
                    path.unlink()
                else:
                    write(path,before)
        raise

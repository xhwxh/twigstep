"""Update an offline learning atlas. Uses only Python's standard library."""
import copy
import datetime as dt
import json
import contextlib
import re
import sys
sys.dont_write_bytecode = True
import vault
from pathlib import Path
from urllib.parse import urlsplit

TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "atlas.html"
START = '<script type="application/json" id="atlas-data">'
END = '</script>'
FIELDS = {
    "topics": "id title aim",
    "goals": "id topic stage title test next",
    "nodes": "id title note",
    "links": "id src dst kind why",
    "log": "id goal date kind result",
}

PASSES = ('独立通过', '复测通过', '验收通过')
ADVANCED = ('例外通过', '讲解通过')
KINDS = ('规划', '诊断', '尝试', '提示', '纠错', *PASSES, *ADVANCED, '复测未过', '暂停', '调整', '待核实')

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def dump(d):
    return json.dumps(d, sort_keys=True, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c').replace('>', r'\u003e').replace('&', r'\u0026')

def parse(s):
    require(s.count(START) == 1, '找不到唯一的学习图谱数据段')
    raw, end, _ = s.split(START, 1)[1].partition(END)
    require(end, '档案数据段不完整')
    d = json.loads(raw)
    validate(d)
    return d

def iso(day):
    require(isinstance(day, str) and dt.date.fromisoformat(day).isoformat() == day, '日期须为 YYYY-MM-DD')

def check_references(refs):
    require(isinstance(refs, list), 'references 应为数组')
    for ref in refs:
        require(isinstance(ref, str) and ref.strip() and not re.search(r'[\x00-\x1f]', ref),
                '每条参考资料应为单行文本')
        title, sep, tail = ref.partition('<')
        require(title.strip() and '>' not in title, '参考资料缺少说明或格式错误')
        if sep:
            require(re.fullmatch(r'https?://[^\s<>"\\]+>', tail), '参考链接须为末尾的 <https://…> 或 <http://…>')
            url = urlsplit(tail[:-1])
            require(url.hostname and url.username is None, '参考链接缺少主机或包含登录信息')
    require(len(set(refs)) == len(refs), '参考资料重复')

def validate(d):
    require(isinstance(d,dict) and d.get('schema') == 1 and type(d.get('rev')) is int and d['rev']>=0, '格式或版本不匹配')
    require(set(d)==set(FIELDS)|{'schema','rev','focus'}, '顶层字段不完整')
    index={}
    optional={'topics':{'time'},'goals':{'step','level','needs','due','minutes'},'nodes':{'goals','level','example','source'},'log':{'fix','prompt','source'},'links':set()}
    for key in ("goals","log","nodes"):
        optional[key].add("files")
    for key in vault.MAIN:
        optional[key].add("references")
    for k, names in FIELDS.items():
        require(isinstance(d[k],list),k+' 应为数组')
        index[k]={}
        for item in d[k]:
            require(isinstance(item,dict),k+' 对象无效')
            require(set(item)<=set(names.split())|optional[k],k+' 包含未知字段')
            for name in names.split():
                require(isinstance(item.get(name),str) and item[name].strip(),k+' 缺少 '+name)
            check_references(item.get("references", []))
            for name in optional[k]-{'needs','level','goals','step','files','references'}:
                if name in item:
                    require(isinstance(item[name],str),'应为文本 '+name)
            refs=item.get("files",[])
            require(isinstance(refs,list) and all(isinstance(v,str) and
                re.fullmatch(r"topics/[a-z][a-z0-9_-]{0,79}/(?:exercises|projects|attachments|notes)/[^\\\[\]#|:?*<>\x00-\x1f]+",v)
                and all(part not in ("",".","..") for part in v.split("/")) for v in refs),"无效的资料路径")
            uid=item['id']
            require(re.fullmatch('[a-z][a-z0-9_-]{0,79}',uid) and uid not in index[k],k+' ID 无效或重复 '+uid)
            index[k][uid]=item
            if k in ['nodes','goals']:
                require(type(item.get('level')) is int and -1<=item['level']<=5,'等级范围 -1 至 5')
    goals=index['goals']
    require(d['focus'] in goals if goals else d['focus']=='','当前目标不存在')
    for g in goals.values():
        require(g['topic'] in index['topics'] and type(g.get('step')) is int and 1<=g['step']<=8,'目标主题或步骤无效')
        if g.get('due'): iso(g['due'])
    for k,key in [('goals','needs'),('nodes','goals')]:
        for entry in d[k]:
            ids=entry.get(key,[])
            require(isinstance(ids,list) and len(set(ids))==len(ids) and set(ids)<=set(goals) and (k=='goals' or ids),'目标引用无效 '+entry['id'])
    seen=set()
    def visit(i,chain):
        if i in seen: return
        require(i not in chain,'目标先修关系循环')
        for o in goals[i].get('needs',[]): visit(o,chain|{i})
        seen.add(i)
    for i in goals: visit(i,set())
    rel=set()
    for link in d['links']:
        a,b=link['src'],link['dst']
        t=(a,b,link['kind'])
        require(a!=b and a in index['nodes'] and b in index['nodes'] and t not in rel,'概念连线重复或端点错误')
        rel.add(t)
    passes={gid:set() for gid in goals}
    for row in d['log']:
        iso(row['date'])
        require(row['goal'] in goals,'记录缺失目标')
        require(row['kind'] in KINDS,'记录类型无效')
        if row['kind'] in PASSES: passes[row['goal']].add(row['date'])
    for i,g in goals.items():
        if g['level']>=4:
            require(g['step']==8 and len(passes[i])>=2 and any(r['goal']==i and r['kind']=='验收通过' and r['date']>min(passes[i]) for r in d['log']),i+' 需要不同日期的独立证据及第八步验收')
    for n in d['nodes']:
        if n['level']>=4: require(any(goals[i]['level']>=4 for i in n['goals']),'概念缺少已验收目标')

def check_levels(old, new):
    """Gate level changes made by one update. Levels already saved are left alone."""
    before = {g['id']: g['level'] for g in old['goals']}
    today = dt.date.today().isoformat()
    added = {}
    for row in new['log'][len(old['log']):]:
        require(row['date'] <= today, '日志日期不能晚于今天 ' + row['id'])
        if row['kind'] in PASSES + ADVANCED:
            require(row.get('prompt', '').strip(), '通过记录须在 prompt 写明题目 ' + row['id'])
        added.setdefault(row['goal'], []).append(row['kind'])
    for g in new['goals']:
        uid, level, kinds = g['id'], g['level'], added.get(g['id'], [])
        require(sum(k in PASSES + ADVANCED for k in kinds) <= 1, uid + ' 一次更新最多一条通过记录')
        require('复测未过' not in kinds or level <= 3, uid + ' 复测未过须降到 3 级或以下')
        if level < 4 or level <= before.get(uid, -1):
            continue
        rows = [r for r in new['log'] if r['goal'] == uid]
        failed = max((i for i, r in enumerate(rows) if r['kind'] == '复测未过'), default=-1)
        since = rows[failed]['date'] if failed >= 0 else ''
        rows = [r for r in rows[failed + 1:] if r['date'] >= since]
        if level == 4:
            good = [r for r in rows if r['kind'] in PASSES and r.get('prompt', '').strip()]
            require(any(b['kind'] == '验收通过' and a['date'] < b['date'] and
                        ' '.join(a['prompt'].split()) != ' '.join(b['prompt'].split())
                        for a in good for b in good),
                    uid + ' 升到 4 级需要两个日期、两道不同题目的独立通过，较晚一条为验收通过')
        else:
            require(before.get(uid, -1) == 4, uid + ' 须先到 4 级才能升到 5 级')
            exam = next((i for i, r in enumerate(rows) if r['kind'] == '验收通过'), len(rows))
            kinds = {r['kind'] for r in rows[exam + 1:]}
            require(set(ADVANCED) <= kinds, uid + ' 升到 5 级需要验收之后的例外通过和讲解通过')

def merge(d, patch):
    require(isinstance(patch,dict) and set(patch)<=set(FIELDS)|{'base','focus'},'增量字段不匹配')
    require(patch.get('base')==d['rev'],'版本冲突，请重读后再合并')
    new=copy.deepcopy(d)
    for k in FIELDS:
        rows=patch.get(k,[])
        require(isinstance(rows,list),'增量应为数组')
        old={r['id']:r for r in new[k]}
        ids=set()
        for x in rows:
            uid=x['id']
            require(uid not in ids,'本轮有重复 ID')
            ids.add(uid)
            if uid in old:
                require(k!='log','日志只允许追加')
                if 'references' in x:
                    check_references(x['references'])
                    combined = old[uid].get('references', []) + x['references']
                    x = dict(x, references=list(dict.fromkeys(combined)))
                old[uid].update(x)
            else:
                new[k].append(x)
    new['focus']=patch.get('focus',d['focus'])
    require(new!=d,'无变化')
    new['rev']+=1
    validate(new)
    check_levels(d, new)
    return new


def dashboard(d):
    src=TEMPLATE.read_text(encoding='utf-8')
    prefix,tail=src.split(START)
    out=prefix+START+dump(d)+END+tail.split(END,1)[1]
    require(parse(out)==d,'图谱验证失败')
    return out


def load(root):
    data, paths=vault.read(root)
    validate(data)
    require(paths=={k:root/(v+".md") for k,v in vault.slug(data).items()},
            "文件路径和目标关联不一致。请恢复原路径，用增量调整归属。")
    return data,paths


@contextlib.contextmanager
def lock(root, writing):
    if not writing:
        yield
        return
    marker=root/'.atlas-writing'
    marker.mkdir()
    try:
        yield
    finally:
        marker.rmdir()


def main():
    require(len(sys.argv)>=3,"用法：atlas.py init|migrate|read|apply|render|check 学习空间 [增量.json]")
    op=sys.argv[1]
    path=Path(sys.argv[2]).expanduser().absolute()
    require(not path.is_symlink(),"不支持符号链接入口")
    html=path.suffix.lower()=='.html'
    root=(path.parent if html else path).resolve()
    name=path.name if html else "学习图谱.html"
    page=root/name
    require(page!=TEMPLATE and not page.is_symlink(),"不能更新模板或符号链接")
    require(op in ('init','read','apply','check','migrate','render'),'操作无效')
    if op=='init':
        root.mkdir(exist_ok=True,parents=True)
    with lock(root,op not in ('read','check')):
        raw=page.read_text(encoding='utf-8') if page.exists() else None
        old={}
        paths={}
        if op=='init':
            require(raw is None and not (root/"README.md").exists(),'已有学习空间或图谱，请先读取')
            d=parse(TEMPLATE.read_text(encoding='utf-8'))
            require(not d["topics"] and d["rev"]==0,'模板应为空')
        elif op=='migrate' or (op in ('read','check') and not (root/"README.md").exists()):
            require(raw is not None and not (root/"README.md").exists(),"缺少旧图谱或已有 Markdown 空间")
            d=parse(raw)
            if op in ('read','check'):
                print(json.dumps(d,ensure_ascii=False,indent=2) if op=='read' else 'OK · HTML 快照')
                return
        else:
            old,paths=load(root)
            d=old
            if op=='read':
                print(json.dumps(d,ensure_ascii=False,indent=2))
                return
            if raw is not None:
                snapshot=parse(raw)
                require(snapshot["rev"]==d["rev"],"HTML 与 Markdown 版本冲突，先检查来源")
                for key in FIELDS:
                    require({r['id'] for r in snapshot[key]}<={r['id'] for r in d[key]},
                            "Markdown 中缺少历史数据 "+key+"，请检查丢失的文件")
            if op=='apply':
                require(raw is not None and snapshot==old,"Markdown 已改动，先 render 再重读")
                patch=json.loads(Path(sys.argv[3]).read_text(encoding='utf-8'))
                d=merge(old,patch)
            if op=='render' and (raw is None or snapshot!=old):
                d=copy.deepcopy(old)
                d['rev']+=1
        for k in ("goals","log","nodes"):
            for row in d[k]:
                for name in row.get("files",[]):
                    ref=root/name
                    require(ref.resolve()==ref and ref.is_file(),"找不到资料或路径不安全 "+name)
        changes=vault.plan(root,old,d,paths)
        out=dashboard(d)
        if out!=raw:
            changes[page]=(raw,out)
        if op=='check':
            require(not changes,"图谱或索引待更新，请运行 render")
        else:
            def verify():
                require(load(root)[0]==d and parse(page.read_text(encoding="utf-8"))==d,
                        "Markdown 与 HTML 回读不一致，已取消写入")
            vault.commit(root,changes,d,verify)
    print('OK',op,root.name,'rev',d['rev'],'focus',d['focus'],'records',len(d['log']))

if __name__ == '__main__':
    try: main()
    except (OSError,KeyError,ValueError,TypeError,IndexError) as e:
        sys.exit('atlas: '+str(e))

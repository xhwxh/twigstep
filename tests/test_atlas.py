"""Round-trip the public CLI in a disposable learning space."""
import datetime as dt
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / 'skills' / 'twigstep' / 'scripts' / 'atlas.py'
WEB = 'Example · §2 · comparison · v1 <https://example.org/doc?x=1&y=2#section>'
LOCAL = '讲义.pdf · p. 4 · 图示 · v2'


class AtlasTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.space = Path(tmp.name).resolve() / 'My 学习空间'
        self.page = self.space / '学习图谱.html'
        self.run_cli('init')
        self.apply(base=0, focus='start',
                   topics=[dict(id='speak', title='演讲', aim='说明观点')],
                   goals=[dict(id='start', topic='speak', stage='开场', title='引入问题',
                               test='提出具体问题', next='准备一句话', step=1, level=-1)],
                   nodes=[dict(id='why', goals=['start'], title='理由', note='说明动机',
                               level=0, source='Original evidence')])

    def run_cli(self, cmd, *extra, ok=True):
        result = subprocess.run([sys.executable, str(CLI), cmd, str(self.space), *extra],
                                text=True, capture_output=True)
        self.assertEqual(result.returncode == 0, ok, result.stderr + result.stdout)
        return result.stdout

    def apply(self, ok=True, **patch):
        path = self.space.parent / 'delta.json'
        path.write_text(json.dumps(patch), encoding='utf-8')
        self.run_cli('apply', str(path), ok=ok)

    def read(self):
        return json.loads(self.run_cli('read'))

    def test_references_survive_updates_and_sharing(self):
        self.apply(base=1, topics=[dict(id='speak', references=[WEB])],
                   goals=[dict(id='start', references=[LOCAL])],
                   nodes=[dict(id='why', references=[WEB])],
                   log=[dict(id='e1', goal='start', kind='提示', date='2026-01-01',
                             result='练习示范', references=[WEB, LOCAL])])
        note = self.space / 'topics/speak/notes/why.md'
        with note.open('a', encoding='utf-8') as f:
            f.write('My own notes\n')
        self.apply(base=2, topics=[dict(id='write', title='写作', aim='表达观点')],
                   goals=[dict(id='intro', topic='write', stage='构思', title='开篇',
                               test='有引言', next='写一句话', level=0, step=1)],
                   nodes=[dict(id='why', goals=['start', 'intro'], references=[WEB, LOCAL])])
        saved = self.read()
        self.assertEqual(saved['nodes'][0]['references'], [WEB, LOCAL])
        self.assertEqual(saved['nodes'][0]['source'], 'Original evidence')
        self.assertEqual(saved['log'][0]['references'], [WEB, LOCAL])
        shared = (self.space / 'shared/why.md').read_text(encoding='utf-8')
        for s in ['My own notes', WEB, LOCAL, '## 参考资料']:
            self.assertIn(s, shared)
        self.page.unlink()
        self.run_cli('render')
        self.run_cli('check')
        html = self.page.read_text(encoding='utf-8')
        self.assertIn('bibliography(c)', html)
        self.assertNotIn('<https://example.org', html)
        self.space = self.space.parent / 'restored'
        self.space.mkdir()
        (self.space / self.page.name).write_text(html, encoding='utf-8')
        self.run_cli('migrate')
        self.run_cli('check')
        self.assertEqual(self.read()['nodes'], saved['nodes'])

    def test_bad_inputs_leave_original_intact(self):
        original = self.page.read_bytes()
        for bad in [['doc <javascript:alert(1)>'], ['x <https://secret@example.org>'],
                    ['<script>'], ['a\nb'], [''], 'url', [5]]:
            self.apply(ok=False, base=1, nodes=[dict(id='why', references=bad)])
        self.apply(ok=False, base=0, goals=[dict(id='start', level=1)])
        self.apply(ok=False, base=1, goals=[dict(id='start', level=4, step=8)])
        self.assertEqual(self.page.read_bytes(), original)
        self.run_cli('check')


    # Level rules. Each update carries at most one pass, as a real session would.
    def record(self, kind, day, prompt='', ok=True, **goal):
        rev = self.read()['rev']
        date = (dt.date.today() - dt.timedelta(days=100 - day)).isoformat()
        row = dict(id=f'r{rev}', goal='start', kind=kind, date=date, result='表现')
        if prompt:
            row['prompt'] = prompt
        patch = dict(base=rev, log=[row])
        if goal:
            patch['goals'] = [dict(id='start', **goal)]
        self.apply(ok=ok, **patch)

    def level(self):
        return self.read()['goals'][0]['level']

    def reach_four(self, day=1):
        self.record('独立通过', day, f'题 {day}', level=3, step=7)
        self.record('验收通过', day + 1, f'题 {day + 1}', level=4, step=8)

    def test_level_four_needs_two_dates_and_two_tasks(self):
        self.record('独立通过', 1, '题 A', ok=False, level=4, step=8)
        self.record('独立通过', 1, '题 A', level=3, step=7)
        self.record('验收通过', 1, '题 B', ok=False, level=4, step=8)
        self.record('验收通过', 2, '题 A', ok=False, level=4, step=8)
        self.record('验收通过', 2, ok=False, level=4, step=8)
        self.record('验收通过', 2, '题 B', level=4, step=8)
        self.assertEqual(self.level(), 4)
        self.run_cli('check')

    def test_future_dates_and_batched_passes_are_rejected(self):
        self.record('尝试', 101, ok=False)
        day = dt.date.today()
        rows = [dict(id='a', goal='start', kind='独立通过', prompt='A', result='x',
                     date=(day - dt.timedelta(days=1)).isoformat()),
                dict(id='b', goal='start', kind='验收通过', prompt='B', result='x', date=day.isoformat())]
        self.apply(ok=False, base=1, log=rows, goals=[dict(id='start', level=4, step=8)])
        self.assertEqual(self.level(), -1)

    def test_failed_retest_voids_earlier_passes(self):
        self.reach_four()
        self.record('复测未过', 7, ok=False)
        self.record('复测未过', 7, level=3, step=6)
        self.apply(ok=False, base=self.read()['rev'], goals=[dict(id='start', level=4, step=8)])
        self.record('验收通过', 8, '题 C', ok=False, level=4, step=8)
        self.reach_four(8)
        self.assertEqual(self.level(), 4)

    def test_level_five_needs_exception_and_explanation(self):
        self.reach_four()
        self.record('讲解通过', 3, '讲解与两个追问', ok=False, level=5)
        self.record('例外通过', 3, '例外题')
        self.record('讲解通过', 3, '讲解与两个追问', level=5)
        self.assertEqual(self.level(), 5)
        self.record('复测未过', 9, level=2, step=5)
        self.reach_four(10)
        self.apply(ok=False, base=self.read()['rev'], goals=[dict(id='start', level=5)])

    def test_saved_levels_from_older_versions_still_load(self):
        self.reach_four()
        for log in self.space.glob('topics/*/logs/*.md'):
            log.write_text(re.sub(r'^prompt:.*\n', '', log.read_text(encoding='utf-8'), flags=re.M), encoding='utf-8')
        self.run_cli('render')
        self.record('复测通过', 5, '题 D')
        self.assertEqual(self.level(), 4)

    def test_home_path_and_custom_name(self):
        home = self.space.parent / 'home'
        home.mkdir()
        env = dict(os.environ, HOME=str(home), USERPROFILE=str(home))
        subprocess.run([sys.executable, str(CLI), 'init', '~/Notes/我的 学习'], cwd=home, env=env, check=True)
        self.assertTrue((home / 'Notes/我的 学习/README.md').is_file())
        self.assertFalse((home / '~').exists())

    def test_documented_examples_apply(self):
        text = (CLI.parent / 'format.md').read_text(encoding='utf-8')
        self.space = self.space.parent / 'docs'
        self.run_cli('init')
        for raw in re.findall(r'```json\n(\{"base".+?)\n```', text, re.S):
            self.apply(**json.loads(raw))
        self.run_cli('check')


if __name__ == '__main__':
    unittest.main()

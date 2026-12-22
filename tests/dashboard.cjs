// Run with Node 18+ against the bundled offline template. No network access needed.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const html = fs.readFileSync(path.join(__dirname,'../skills/twigstep/assets/atlas.html'),'utf8');
const elements = new Map();
const document = {
  getElementById(id) {
    if (!elements.has(id)) elements.set(id, {addEventListener(){}});
    return elements.get(id);
  },
  addEventListener() {}
};
document.getElementById('atlas-data').textContent = html.split('id="atlas-data">')[1].split('</script>')[0];
const source = html.split('<script>')[1].split('</script>')[0];
const context = vm.createContext({document, URL});
const run = code => vm.runInContext(code, context);
const view = () => document.getElementById('content').innerHTML;
run(source);
run("act({dataset:{op:'tab',id:'4'}})");
assert.match(view(),/找到每条结论的出处/);
run('start(true);tab=4;render()');
assert.match(view(), /本主题参考资料 · 2/);
assert.match(view(), /href="https:\/\/developer.android.com\/kotlin\/flow\/test"/);
run("q='flatmaplatest';render()");
assert.match(view(), /本主题参考资料 · 1/);
assert.doesNotMatch(view(), /developer.android.com/);
run("q=''; topic='english';render()");
assert.doesNotMatch(view(), /kotlinlang.org/);
assert.doesNotMatch(run("referenceItem('Title <javascript:alert(1)>')"), /href=/);
assert.match(run("referenceItem('Local notes p. 4')"), /Local notes/);
console.log('Dashboard demo, topic filtering, reference links and search passed.');

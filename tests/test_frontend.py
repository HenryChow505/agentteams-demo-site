"""前端契约与隔离 DOM 行为测试；可选 Node 运行时，无第三方依赖。"""
import json
from pathlib import Path
import shutil
import subprocess
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
IDS = ['haihai-lead', 'haihai-product', 'haihai-frontend', 'haihai-backend', 'haihai-qa']
HARNESS = r'''
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
class Element {
 constructor(tag='div') { this.tagName=tag.toUpperCase(); this.children=[]; this.dataset={}; this.attrs={}; this.hidden=false; this.disabled=false; this.textContent=''; this.listeners={}; }
 append(...items) { this.children.push(...items); }
 replaceChildren(...items) { this.children=items; }
 setAttribute(name,value) { this.attrs[name]=String(value); }
 getAttribute(name) { return this.attrs[name]; }
 addEventListener(name,fn) { this.listeners[name]=fn; }
 focus() { document.activeElement=this; }
 click() { if (!this.disabled) return this.listeners.click?.(); }
}
const ids={};
const page=process.argv[2] || 'home';
const document={body:new Element('body'),activeElement:null,createElement:tag=>new Element(tag),getElementById:id=>ids[id]||null};
document.body.dataset.page=page;
document.activeElement=document.body;
for (const name of ['members','workflow','projects','detail']) {
 for (const suffix of ['state','status','retry','list','heading']) ids[`${name}-${suffix}`]=new Element(suffix==='retry'?'button':'div');
}
for (const id of ['state-box','status','retry','team-content','members','workflow','team-name','team-description','members-heading']) if (!ids[id]) ids[id]=new Element();
const timers=new Map(); let clock=0; const requests=[];
const context={document, URL, AbortController, console, location:{pathname:process.argv[3]||'/'},
 setTimeout:(fn,ms)=>{assert.equal(ms,8000);timers.set(++clock,fn);return clock;},clearTimeout:id=>timers.delete(id),
 fetch:(url,options)=>new Promise((resolve,reject)=>{const req={url,options,resolve,reject};requests.push(req);options.signal.addEventListener('abort',()=>reject(Object.assign(new Error('aborted'),{name:'AbortError'})));})};
vm.createContext(context);
vm.runInContext(fs.readFileSync(process.argv[1]+'/static/app.js','utf8'),context);
const flush=async()=>{for(let round=0;round<12;round++) await Promise.resolve();};
const member={id:'haihai-lead',name:'haihai-lead',role:'技术负责人',responsibility:'统筹分工',personality:'重证据复验',capabilities:['技术方案'],collaborations:[{memberId:'haihai-qa',description:'复核证据'}],avatar:'/static/avatars/haihai-lead.svg',avatarAlt:'原创头像',detailUrl:'/members/haihai-lead'};
const step={id:'define',title:'产品定义',description:'明确需求',order:1,participants:['haihai-product']};
const project={id:'agentteams-demo-site-v1',title:'首版',summary:'已核验首版',baselineCommit:'b501fc4',baselineArchiveSha256:'a'.repeat(64),features:['只读接口'],evidence:['八项测试'],limitations:['本机演示']};
const data={members:[member],workflow:[step],projects:[project]};
const respond=(req,payload,status=200)=>req.resolve({ok:status>=200&&status<300,status,json:async()=>payload});
const allText=el=>el.textContent+' '+el.children.map(allText).join(' ');
(async()=>{
__CASE__
})().catch(error=>{console.error(error);process.exitCode=1;});
'''


class FrontendTests(unittest.TestCase):
    def behavior(self, case, page='home', path='/'):
        if not shutil.which('node'):
            self.skipTest('未提供 Node；隔离 DOM 行为测试未运行，不能代替浏览器验收')
        result = subprocess.run(['node', '-e', HARNESS.replace('__CASE__', case), str(ROOT), page, path], text=True, capture_output=True, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_haihai_brand(self):
        for page in ['index.html', 'member.html']:
            html = (ROOT / 'static' / page).read_text(encoding='utf-8')
            self.assertIn('海海开发团队', html)
            self.assertIn('HAIHAI DEV TEAM', html)
            self.assertIn('>海</span>', html)
        avatars = ROOT / 'static' / 'avatars'
        self.assertEqual({p.stem for p in avatars.glob('*.svg')}, set(IDS))
        for member_id in IDS:
            svg = (avatars / f'{member_id}.svg').read_text(encoding='utf-8')
            self.assertIn(f'海海团队原创角色头像 {member_id}', svg)

    def test_semantic_shells(self):
        home = (ROOT / 'static/index.html').read_text(encoding='utf-8')
        detail = (ROOT / 'static/member.html').read_text(encoding='utf-8')
        for html in [home, detail]:
            for token in ['lang="zh-CN"', '<main', '<noscript>', '请启用 JavaScript', '/static/app.js', '跳到主要内容']:
                self.assertIn(token, html)
        for name in ['members', 'workflow', 'projects']:
            self.assertIn(f'id="{name}-retry"', home)
            self.assertIn(f'id="{name}-status"', home)
        self.assertIn('href="/#members"', detail)
        self.assertIn('<ol id="workflow-list"', home)
        self.assertIn('数字员工协作团队', home)
        self.assertIn('五名成员，各有专长', home)
        self.assertIn('从需求到验收的五步协作', home)
        self.assertIn('已具备的首版基础', home)

    def test_original_local_avatars(self):
        bodies=[]
        for member_id in IDS:
            body=(ROOT / f'static/avatars/{member_id}.svg').read_text(encoding='utf-8')
            self.assertTrue(ET.fromstring(body).tag.endswith('svg'))
            self.assertNotIn('<image', body)
            self.assertNotIn('<script', body)
            bodies.append(body)
        self.assertEqual(len(set(bodies)), 5)

    def test_independent_loading_and_success(self):
        self.behavior("""
assert.deepEqual(requests.map(r=>r.url),['/api/members','/api/workflow','/api/projects']);
assert.equal(document.activeElement,document.body);
for(const name of Object.keys(data)) {assert.equal(ids[name+'-state'].attrs['aria-busy'],'true'); assert.match(ids[name+'-status'].textContent,/正在加载/); respond(requests.find(r=>r.url.endsWith(name)),{[name]:data[name]});}
await flush();
for(const name of Object.keys(data)) {assert.equal(ids[name+'-list'].children.length,1); assert.equal(ids[name+'-state'].attrs['aria-busy'],'false');}
assert.match(allText(ids['members-list']),/重证据复验/);
assert.match(allText(ids['workflow-list']),/01/);
assert.match(allText(ids['projects-list']),/b501fc4/);
""")

    def test_valid_empty_states(self):
        self.behavior("""
for(const req of requests) respond(req,{[req.url.split('/').pop()]:[]}); await flush();
for(const name of Object.keys(data)) {assert.match(ids[name+'-status'].textContent,/暂无/); assert.equal(ids[name+'-retry'].hidden,false);}
""")

    def test_errors_isolated_and_retry_focus(self):
        self.behavior("""
requests[0].reject(new Error('private path'));respond(requests[1],{workflow:[step]});respond(requests[2],{projects:[project]});await flush();
assert.equal(ids['workflow-list'].children.length,1);assert.equal(ids['members-status'].textContent,'信息暂时无法加载，请重试。');
const retry=ids['members-retry'];retry.focus();retry.click();retry.click();assert.equal(requests.length,4);assert.equal(retry.disabled,true);assert.equal(retry.textContent,'正在重试…');
respond(requests[3],{members:[member]});await flush();assert.equal(ids['members-list'].children.length,1);assert.equal(retry.hidden,true);assert.equal(document.activeElement,ids['members-heading']);
""")

    def test_timeout_abort_and_late_response(self):
        self.behavior("""
const old=requests[0]; const expire=[...timers.values()][0];expire();await flush();assert.equal(old.options.signal.aborted,true);assert.equal(ids['members-status'].textContent,'请求超时，请重试。');
ids['members-retry'].click();respond(requests[3],{members:[member]});await flush();respond(old,{members:[]});await flush();assert.equal(ids['members-list'].children.length,1);
""")

    def test_bad_payloads(self):
        for response in ["{ok:false,status:500,json:async()=>({})}", "{ok:true,json:async()=>{throw new Error('bad json')}}", "{ok:true,json:async()=>({members:[{id:'haihai-lead'}]})}", "{ok:true,json:async()=>({members:null})}"]:
            self.behavior(f"requests[0].resolve({response});await flush();assert.equal(ids['members-status'].textContent,'信息暂时无法加载，请重试。');assert.equal(ids['members-retry'].hidden,false);")

    def test_text_and_local_url_boundary(self):
        self.behavior("""
member.responsibility='<img src=x onerror=alert(1)>';respond(requests[0],{members:[member]});await flush();assert.match(allText(ids['members-list']),/<img src=x/);
assert.equal(ids['members-list'].children[0].children.filter(el=>el.tagName==='IMG').length,1);
assert.equal(vm.runInContext('validMember',context)({...member,avatar:'https://example.org/x'}),false);
assert.equal(vm.runInContext('validMember',context)({...member,detailUrl:'javascript:alert(1)'}),false);
assert.equal(vm.runInContext('validMember',context)({...member,capabilities:[]}),false);
const badSteps=['define','develop','integrate','qa','accept',undefined].map((id,index)=>({...step,id,order:index+1}));
assert.equal(vm.runInContext('validList',context)('workflow',{workflow:badSteps}),false);
""")

    def test_workflow_preserves_original_numbers_when_a_step_is_absent(self):
        self.behavior("""
const remaining = ['define','develop','integrate','accept'].map((id,i) =>
  ({...step, id, order:[1,2,3,5][i]}));
respond(requests[1], {workflow:remaining}); await flush();
assert.equal(ids['workflow-list'].children.length, 4);
assert.match(allText(ids['workflow-list']), /05/);
const valid = vm.runInContext('validList', context);
assert.equal(valid('workflow', {workflow:[remaining[3],step]}), false);
assert.equal(valid('workflow', {workflow:[{...step,order:2}]}), false);
assert.equal(valid('workflow', {workflow:[{...step,order:'1'}]}), false);
""")

    def test_detail_and_relationship(self):
        self.behavior("""
assert.equal(requests.length,1);assert.equal(requests[0].url,'/api/members/haihai-lead');respond(requests[0],{member});await flush();
for(const text of ['技术负责人','统筹分工','重证据复验','专业能力','协作关系','haihai-qa'])assert.ok(allText(ids['detail-list']).includes(text));
""", 'member', '/members/haihai-lead')

    def test_all_five_details_and_wrong_identity(self):
        roles = ['技术负责人', '产品', '前端', '后端', '独立质量验证']
        for index, member_id in enumerate(IDS):
            other = IDS[(index + 1) % len(IDS)]
            case = f"""
Object.assign(member,{{id:{json.dumps(member_id)},name:{json.dumps(member_id)},role:{json.dumps(roles[index])},avatar:'/static/avatars/{member_id}.svg',detailUrl:'/members/{member_id}',collaborations:[{{memberId:'{other}',description:'协作说明'}}]}});
respond(requests[0],{{member}});await flush();assert.equal(ids['detail-retry'].hidden,true);assert.ok(allText(ids['detail-list']).includes('{member_id}'));
"""
            self.behavior(case, 'member', '/members/' + member_id)
        self.behavior("respond(requests[0],{member});await flush();assert.equal(ids['detail-status'].textContent,'信息暂时无法加载，请重试。');", 'member', '/members/haihai-qa')

    def test_unknown_and_invalid_detail(self):
        self.behavior("respond(requests[0],{},404);await flush();assert.equal(ids['detail-status'].textContent,'未找到这位成员。');assert.equal(ids['detail-retry'].hidden,true);", 'member', '/members/nobody')
        for path in ['/members/bad_id','/members/%2f','/members/%zz','/members/','/members/'+'a'*65]:
            self.behavior("assert.equal(requests.length,0);assert.equal(ids['detail-status'].textContent,'成员地址无效，请返回首页。');", 'member', path)

    def test_no_focus_theft_after_user_leaves(self):
        self.behavior("""
requests[0].reject(new Error('offline'));await flush();ids['members-retry'].focus();ids['members-retry'].click();const elsewhere=new Element('a');elsewhere.focus();respond(requests[3],{members:[member]});await flush();assert.equal(document.activeElement,elsewhere);
""")

    def test_css_and_no_remote_dependencies(self):
        css=(ROOT/'static/styles.css').read_text(encoding='utf-8')
        self.assertIn(':focus-visible',css)
        self.assertIn('prefers-reduced-motion',css)
        self.assertIn('@media',css)
        for path in (ROOT/'static').glob('*'):
            if path.is_file():
                text=path.read_text(encoding='utf-8')
                self.assertNotIn('https://',text)
                self.assertNotIn('innerHTML',text)


if __name__ == '__main__':
    unittest.main()

"""Functional browser release checks. Run tests only on bundled sample code."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
sample=root/'examples/studio'
sys.path.insert(0,str(root))
from openmaintainer.studio import inspect_local

with TemporaryDirectory() as tmp, sync_playwright() as pw:
    sandbox=Path(tmp)
    for filename in ['metrics.py','status.js']:
        shutil.copy(sample/filename,sandbox/filename)
    (sandbox/'package.json').write_text('{"type":"module"}')
    browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
    p=browser.new_page()
    p.set_default_timeout(4000)
    errors=[]
    network=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.on('request',lambda r:network.append(r.url) if r.url.startswith(('http','ws')) else None)
    p.goto((root/'OpenMaintainer.html').as_uri())

    def download(selector):
        with p.expect_download() as pending:
            p.click(selector)
        handle=pending.value
        out=sandbox/handle.suggested_filename
        handle.save_as(out)
        return out

    for width in (360,390,768,1024,1366):
        p.set_viewport_size(dict(width=width,height=950))
        for _ in range(2):
            p.click('#lang')
            for i in range(6):
                p.click('#studioTab'+str(i))
                assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"),(width,i)
    assert p.evaluate('caseCount()')==6
    assert p.evaluate('health(desk).score')==35
    p.click('#studioTab1')
    py=download('#exportpy')
    js=download('#exportjs')
    subprocess.run([sys.executable,'-m','unittest',py.name],cwd=sandbox,check=True)
    subprocess.run(['node','--test',js.name],cwd=sandbox,check=True)
    p.click('.studioRows button[data-index="0"]')
    p.fill('#testArgs','[8]')
    p.fill('#testWant','8')
    p.click('#addCase')
    assert p.evaluate('caseCount()')==7
    p.click('#studioTab2')
    assert 'clamp_score' in download('#saveDocs').read_text()
    p.fill('#oldGuide','Existing text')
    guide=download('#updateGuide').read_text()
    assert guide.startswith('Existing text')
    p.fill('#oldGuide',guide)
    assert download('#updateGuide').read_text()==guide
    p.click('#studioTab3')
    p.fill('#subjects','feat!: change format\ndocs: include help\nfix: empty page')
    p.click('#groupChanges')
    assert 'Breaking changes' in download('#releaseSave').read_text()
    p.click('#studioTab4')
    for q,key in [('project health status','health'),('what changed','release'),('which functions need docs','docs'),
                  ('What should I improve first?','review'),('how many tests','tests'),('zzxy','unknown')]:
        p.fill('#ask',q)
        p.click('#sendQuestion')
        assert p.evaluate('historyLog.at(-1)[1]')==key,q
    assert 'clamp_score' not in download('#deskExport').read_text()
    p.click('#openStudio')
    p.set_input_files('#srcInput',str(sample/'status.js'))
    p.locator('#studioLoad').wait_for(state='hidden')
    assert p.evaluate('desk.read')==0
    marker='ONLY_LOCAL_ID'
    code='export function '+marker+'(value){return value}; throw Error("should never run")'
    p.click('#openStudio')
    p.check('#allow0')
    p.set_input_files('#srcInput',dict(name='report.js',mimeType='text/javascript',buffer=code.encode()))
    p.locator('#studioLoad').wait_for(state='hidden')
    assert p.evaluate('desk.symbols.length')==1
    assert marker not in p.evaluate('JSON.stringify(desk)')
    p.click('#openStudio')
    for i in range(3):p.check('#allow'+str(i))
    p.set_input_files('#dirInput',str(sample))
    p.locator('#studioLoad').wait_for(state='hidden')
    assert p.evaluate('caseCount()')==2
    p.click('#openStudio')
    payload=inspect_local(sample,source=True,symbols=True,examples=True)
    p.set_input_files('#reportInput',dict(name='report.json',mimeType='application/json',buffer=json.dumps(payload).encode()))
    p.locator('#studioLoad').wait_for(state='hidden')
    assert p.evaluate('desk.symbols.length')==0
    p.click('#openStudio')
    for i in range(3):p.check('#allow'+str(i))
    p.set_input_files('#reportInput',dict(name='report.json',mimeType='application/json',buffer=json.dumps(payload).encode()))
    p.locator('#studioLoad').wait_for(state='hidden')
    assert p.evaluate('caseCount()')==4
    p.click('#studioTab5')
    p.click('#forgetProject')
    assert p.evaluate('desk.symbols.length+desk.changes.length+historyLog.length')==0
    p.click('#openStudio')
    p.set_input_files('#reportInput',dict(name='bad.json',mimeType='application/json',buffer=b'{"name":"ONLY_LOCAL_ID"}'))
    p.locator('#studioError').wait_for(state='visible')
    assert marker not in p.inner_text('#studioError')
    assert not errors and not network,(errors,network)
    browser.close()
    print('PASS: all project tabs, examples, two test runners, docs, releases, intent, access controls and no remote requests')

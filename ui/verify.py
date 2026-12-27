"""Optional integration checks. Run with Playwright and a local Chromium."""
import json
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from openmaintainer.batch import triage_batch

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    page = browser.new_page()
    page.set_default_timeout(3000)
    errors, traffic = [], []
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.on('request',lambda r: traffic.append(r.url) if r.url.startswith('http') else None)
    page.goto((root/'OpenMaintainer.html').as_uri())
    page.click("#reviewLink")
    from openmaintainer.review import compare,load_snapshot
    before,after=[load_snapshot((root/'examples'/f'{x}.json').read_bytes()) for x in ['before','after']]
    for width in [360,768,1360]:
        page.set_viewport_size(dict(width=width,height=1000))
        for _ in range(2):
            page.click('#lang')
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert page.evaluate('worklist().c')==compare(before,after)
    page.select_option('#days','30')
    assert page.evaluate('worklist().c')==compare(before,after,30)
    page.click('[data-group="3"]')
    assert page.locator('.record').count()==1
    page.click('[data-act="1"]')
    page.click('#nextOpen')
    with page.expect_download() as download:
        page.click('#exportPlan')
    plan=download.value.path().read_text()
    assert plan.count('- [ ]')==7 and 'PDF' not in plan
    page.on('dialog',lambda d:d.accept())
    page.click('#importPair')
    page.click('#prepare summary')
    page.fill('#alias','demo')
    page.fill('#captureTime','2026-03-01T12:00')
    page.set_input_files('#rawIssues',dict(name='issues.json',mimeType='application/json',buffer=json.dumps(before['issues']).encode()))
    with page.expect_download() as capture:
        page.click('#getSnapshot')
    assert json.loads(capture.value.path().read_text())==before
    page.set_input_files('#fileA',str(root/'examples/after.json'))
    page.set_input_files('#fileB',str(root/'examples/before.json'))
    page.click('#runCompare')
    page.locator('#compareError').wait_for(state='visible')
    page.set_input_files('#fileA',str(root/'examples/before.json'))
    after['issues'][0]['title']='<b>NONPUBLIC_MARKER</b>'
    page.set_input_files('#fileB',dict(name='later.json',mimeType='application/json',buffer=json.dumps(after).encode()))
    page.click('#runCompare')
    page.locator('#snapshotDialog').wait_for(state='hidden')
    assert 'NONPUBLIC_MARKER' not in page.inner_text('body')
    assert 'NONPUBLIC_MARKER' not in page.evaluate('planText()')
    page.click('#seeIssue')
    assert 'NONPUBLIC_MARKER' in page.inner_text('#excerpt')
    assert not page.locator('#excerpt b').count()
    page.click('#closeExcerpt')
    page.click('#example')
    print('PASS: review parity, filters, plan, capture, validation, privacy, responsive layout')
    page.click("#queueLink")
    expected = triage_batch((root/'examples/queue.json').read_bytes())
    actual = page.evaluate('report()')
    for k in ('categories','missing_counts','follow_up','unclassified_rows','total','incomplete_bugs'):
        assert actual[k]==expected[k], k
    for width in (360,390,768,1360):
        page.set_viewport_size(dict(width=width,height=900))
        for _ in range(2):
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
            page.click('#lang')
    page.click('#tour')
    page.click('#next')
    assert page.locator('.row').count()==1
    page.click('#next')
    assert page.evaluate('report().incomplete_bugs')==0
    page.click('#next')
    assert page.locator('.row').count()==1
    page.click('#next')
    def upload(content):
        page.set_input_files('#file',dict(name='sample.json',mimeType='application/json',buffer=content))
    marker='LOCAL_MARKER_421'
    from openmaintainer.local_ai import suggest
    titles = [s.split('|')[1] for s in (root/'ml/evaluation.txt').read_text(encoding='utf8').splitlines()]
    assert page.evaluate('xs=>xs.map(suggest)',titles)==[suggest(s) for s in titles]
    page.click('#aiDemo')
    assert page.locator('#acceptAI').count()==1
    page.click('#acceptAI')
    assert page.evaluate('report().incomplete_bugs')==2
    page.click('#aiToggle')
    assert page.evaluate('report().incomplete_bugs')==1
    page.click('#aiToggle')
    page.click('#undoAI')
    page.click('#dismissAI')
    assert page.evaluate('report().reviewed[0].decision')=='dismiss'
    page.click('#undoAI')
    page.click('[data-row="3"]')
    assert page.locator('#acceptAI').count()==0
    page.click('#reset')
    upload(json.dumps([dict(title='The application freezes '+marker)]).encode())
    page.locator('#acceptAI').wait_for()
    assert marker not in page.locator('body').inner_text()
    page.click('#acceptAI')
    assert marker not in json.dumps(page.evaluate('report()'))
    page.click('#edit')
    page.fill('#subject','More context')
    page.click('#apply')
    assert not page.evaluate('report().reviewed')
    page.click('#reset')
    upload(json.dumps([dict(title='Bug '+marker,body='<b>hidden</b>',user=marker)]).encode())
    page.locator('#rows .row').first.wait_for()
    page.locator('#rows .row').nth(1).wait_for(state='detached')
    assert marker not in page.locator('body').inner_text()
    page.click('#edit')
    page.fill('#subject','Feature '+marker)
    page.click('#apply')
    assert page.evaluate('report().categories.possible_feature')==1
    with page.expect_download() as result:
        page.click('#save')
    export=result.value.path().read_text()
    assert marker not in export and json.loads(export)['edited']
    upload(b'bad data')
    page.locator('#notice').wait_for(state='visible')
    assert page.evaluate('report().total')==1
    page.click('#reset')
    upload(json.dumps([dict(title='Bug')]*250).encode())
    page.locator('#rows .row').nth(249).wait_for(state='attached')
    page.click('#workflowDemo')
    assert page.evaluate("metrics().possible_pairs")==2
    assert page.locator('#rows .row').first.get_attribute('data-row')=='2'
    page.click('#order')
    assert page.locator('#rows .row').first.get_attribute('data-row')=='0'
    page.click('#order')
    page.click('[data-row="0"]')
    page.click('.links button')
    assert 'PDF' in page.inner_text('#titleB')
    page.click('#pairExclude')
    assert page.evaluate('metrics().possible_pairs')==1
    page.click('.links button')
    page.click('#pairExclude')
    assert page.evaluate('metrics().possible_pairs')==2
    page.click('.links button')
    page.click('#pairOpen')
    assert page.evaluate('selected')==4
    page.click('[data-row="0"]')
    page.click('#draft')
    for code,token in [('fr','étapes'),('en','steps')]:
        page.select_option('#replyLang',code)
        assert token in page.input_value('#response')
    assert 'environment' not in page.input_value('#response')
    page.fill('#response',marker)
    page.click('#closeReply')
    assert page.input_value('#response')==''
    page.click('#aiToggle')
    assert page.evaluate('metrics().possible_pairs') is None
    assert page.locator('#timing').is_disabled()
    page.click('#aiToggle')
    page.click('#timing')
    assert page.locator('#continueTrial').is_disabled()
    page.check('#consent')
    page.click('#continueTrial')
    for _ in range(2):
        page.click('#startRound')
        for i in range(4):
            page.click('#choice'+str(i))
    assert page.locator('#doneTrial').is_visible()
    page.click('#doneTrial')
    page.locator('#trialBody > *').first.wait_for(state='detached')
    assert 'trial' not in json.dumps(page.evaluate('report()'))
    for width in (360,768,1360):
        page.set_viewport_size(dict(width=width,height=950))
        for _ in range(2):
            page.click('#lang')
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    pairs=json.loads((root/'ml/pair-evaluation.json').read_text(encoding='utf8'))
    pred=page.evaluate('xs=>xs.map(([_,a,b])=>related(vector(a),vector(b)))',pairs)
    tp=sum(p and row[0] for p,row in zip(pred,pairs))
    print(f'Candidate pairs on 12 synthetic tests: TP={tp}, FP={sum(pred)-tp}, FN={6-tp}, TN={6-sum(pred)+tp}')
    assert pred[0] and pred[1] and not pred[9]
    upload(json.dumps([dict(title='Bug <b> '+marker+' </b>')]*2).encode())
    page.locator('#rows .row').nth(2).wait_for(state='detached')
    page.click('.links button')
    assert not page.locator('#titleA b').count()
    page.click('#pairClose')
    page.click('#draft')
    assert marker not in page.input_value('#response')
    page.click('#closeReply')
    assert marker not in json.dumps(page.evaluate('report()'))
    print('PASS: comparison, dismissal, priority, dashboard, reply languages, consent, trial, output privacy')
    assert not errors and not traffic, (errors,traffic)
    print('PASS: CLI sample parity, bilingual layout, tour, import, recheck, export, invalid data, reset, 250 rows, no HTTP requests.')
    browser.close()

const test = require('node:test');
const assert = require('node:assert/strict');
const {check, missing} = require('./extension');

test('aliases match regular files only', () => {
  assert.deepEqual(missing([['README.md',1], ['COPYING',1], ['Security',65],
    ['Contributing',2], ['HISTORY.rst',1], ['securitybackup',1]]), ['contributing','security']);
});

test('mixed folders omit paths and errors and skip remote roots', async () => {
  let calls = 0;
  const workspace = {
    workspaceFolders: ['file','remote','file'].map(scheme => ({uri:{scheme,path:'private'}})),
    fs: {async readDirectory() {
      if (++calls === 2) throw new Error('private');
      return [['private.txt',1],['README.md',1]];
    }},
    openTextDocument: spec => spec
  };
  const doc = await check({workspace,window:{showTextDocument: d => d}});
  assert.equal(calls,2);
  assert.doesNotMatch(doc.content,/private/);
  assert.match(doc.content,/Folder 2: Skipped/);
  assert.match(doc.content,/Folder 3: Unable/);
});

test('no folder prompts without scanning', async () => {
  assert.match(await check({workspace:{},window:{showInformationMessage: x=>x}}),/Open a local/);
});

test('regional locales translate results without revealing workspace names', async () => {
  for (const [language, pattern] of [['fr-CA',/Dossier 1/],['de',/Folder 1/]]) {
    const workspace = {workspaceFolders:[{uri:{scheme:'file'},name:'secret'}],
      fs:{readDirectory:async()=>[]}, openTextDocument:x=>x};
    const doc=await check({workspace,env:{language},window:{showTextDocument:x=>x}});
    assert.match(doc.content,pattern);
    assert.doesNotMatch(doc.content,/secret/);
  }
});

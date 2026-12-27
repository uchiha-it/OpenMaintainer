'use strict';
const docs = {
  readme: ['readme'], license: ['license', 'licence', 'copying'],
  contributing: ['contributing'], security: ['security'],
  changelog: ['changelog', 'history', 'changes']
};

function missing(entries) {
  // FileType.File is 1. Reject directories and the SymbolicLink bit.
  const names = entries.filter(([, type]) => type === 1).map(([name]) => name.toLowerCase());
  return Object.keys(docs).filter(key => !docs[key].some(marker =>
    names.some(name => name === marker || name.startsWith(marker + '.'))));
}

function messages(locale = 'en') {
  const lang = locale.toLowerCase().split('-')[0];
  const sets = {
    en: ['Open a local folder first.', 'Root filenames only. Folder numbers follow Explorer order.', 'Folder ', 'Skipped non-local workspace.', 'Not observed: ', 'All five documents observed.', 'Unable to read the root directory.'],
    fr: ['Ouvrez un dossier local.', 'Noms à la racine uniquement, dans l’ordre de l’explorateur.', 'Dossier ', 'Espace non local ignoré.', 'Documents absents — ', 'Les cinq documents sont présents.', 'Lecture du dossier impossible.']
  };
  return Object.prototype.hasOwnProperty.call(sets, lang) ? sets[lang] : sets.en;
}

async function check(api) {
  const [prompt, note, folderLabel, skipped, absentLabel, complete, failed] = messages(api.env?.language);
  const folders = api.workspace.workspaceFolders || [];
  if (!folders.length) return api.window.showInformationMessage(prompt);
  const lines = ['# OpenMaintainer', '', note, ''];
  for (const [index, folder] of folders.entries()) {
    const label = folderLabel + (index + 1) + ': ';
    if (folder.uri.scheme !== 'file') {
      lines.push(label + skipped, '');
      continue;
    }
    try {
      const absent = missing(await api.workspace.fs.readDirectory(folder.uri));
      lines.push(label + (absent.length ? absentLabel + absent.join(', ') : complete), '');
    } catch {
      lines.push(label + failed, '');
    }
  }
  const doc = await api.workspace.openTextDocument({language: 'markdown', content: lines.join('\n')});
  return api.window.showTextDocument(doc, {preview: true});
}

function activate(context) {
  const api = require('vscode');
  context.subscriptions.push(api.commands.registerCommand('openmaintainer.checkDocs', () => check(api)));
}
module.exports = {activate, check, missing};

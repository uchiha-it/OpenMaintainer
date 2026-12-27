// Count repeated non-overlapping runs once, even when a block spans many lines.
function inspectText(source, kind, parser) {
  if (!source.trim() || source.length > 120000 || source.split('\n').length > 5000)
    throw RangeError('input');
  const rows = source.split(/\r?\n/);
  const findings = [];
  const seen = new Map();
  const add = (line, code) => findings.push({line, code});
  let skip = 0;
  rows.forEach((row, i) => {
    if (row.length > 120) add(i + 1, 'wide');
    if (/^(<<<<<<< |>>>>>>> )/.test(row)) add(i + 1, 'merge');
    if (i < 3) return;
    const block = rows.slice(i - 3, i + 1).map(s => s.trim());
    if (block.some(s => !s) || block.join('').length < 40) return;
    const key = block.join('\n');
    if (!seen.has(key)) seen.set(key, i);
    else if (i >= skip && i - seen.get(key) >= 4) {
      add(i - 2, 'repeat');
      skip = i + 4;
    }
  });
  if (kind === 'js') {
    try {
      const stack = [parser.parse(source, {ecmaVersion:2024, sourceType:'module', locations:true})];
      while (stack.length) {
        const n = stack.pop();
        if (n.type === 'BinaryExpression' && ['==','!='].includes(n.operator)
            && ![n.left,n.right].some(v => v.type === 'Literal' && v.value === null))
          add(n.loc.start.line,'loose');
        if (n.test?.type === 'AssignmentExpression') add(n.test.loc.start.line,'assign');
        for (const v of Object.values(n)) if (v && typeof v === 'object') stack.push(v);
      }
    } catch (e) {
      if (!(e instanceof SyntaxError)) throw e;
      add(e.loc.line,'syntax');
    }
  }
  return {kind, lines:rows.filter(s=>s.trim()).length, findings:findings.sort((a,b)=>a.line-b.line)};
}

function changes(oldReport, report) {
  if (!oldReport || oldReport.kind !== report.kind) return [];
  const counts = new Map();
  for (const [r,sign] of [[oldReport,-1],[report,1]])
    for (const {code} of r.findings) counts.set(code,(counts.get(code)||0)+sign);
  return [...counts].filter(([,v])=>v);
}
if (typeof module !== 'undefined') module.exports = {inspectText,changes};

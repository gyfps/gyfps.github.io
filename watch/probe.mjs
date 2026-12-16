const H = { 'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/131 Safari/537.36', accept: 'text/html' };
for (const u of process.argv.slice(2)) {
  const t = await (await fetch(u, { headers: H })).text();
  let flat = t.replace(/\\\\/g, '\\').replace(/\\u003c/g, '<').replace(/\\u003e/g, '>').replace(/\\u0026/g, '&').replace(/\\"/g, '"').replace(/\\n/g, '\n');
  const frags = flat.match(/<(h1|h2|h3|h4|p|li)>[\s\S]{1,2000}?<\/\1>/g) || [];
  const seen = new Set(); const out = [];
  for (const f of frags) { const s = f.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim(); if (s.length > 1 && !seen.has(s) && !/":"|\{"/.test(s)) { seen.add(s); out.push((/^<h/.test(f) ? '## ' : '- ') + s); } }
  console.log('=====', u); console.log(out.join('\n').slice(0, 45000));
  for (const k of ['participants', 'projectCount', 'members', 'registeredCount']) { const m = flat.match(new RegExp('"' + k + '":\\s*([0-9]+)', 'g')); if (m) console.log('STAT', m.slice(0, 5).join(' ')); }
}

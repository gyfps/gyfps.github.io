const H = { 'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/131 Safari/537.36', accept: 'text/html' };
for (const u of process.argv.slice(2)) {
  const t = await (await fetch(u, { headers: H })).text();
  const chunks = [...t.matchAll(/self\.__next_f\.push\(\[1,"([\s\S]*?)"\]\)<\/script>/g)].map((m) => { try { return JSON.parse('"' + m[1] + '"'); } catch { return ''; } });
  const all = chunks.join('\n');
  // human-readable HTML fragments
  const frags = all.match(/<(h[1-4]|p|li|td)[^>]*>[\s\S]*?<\/\1>/g) || [];
  const seen = new Set(); const out = [];
  for (const f of frags) { const s = f.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim(); if (s.length > 2 && !seen.has(s)) { seen.add(s); out.push((f.startsWith('<h') ? '## ' : '- ') + s); } }
  console.log('=====', u); console.log(out.join('\n').slice(0, 60000));
  // numbers that look like stats
  for (const k of ['participants', 'projectCount', 'submissionCount', 'registered', 'totalPrize', 'rewards']) { const m = all.match(new RegExp('"' + k + '":\\s*([0-9.]+)')); if (m) console.log('STAT', k, m[1]); }
}

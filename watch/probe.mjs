const tries = [
  ['makefun', 'https://make.fun/api/competitions'],
  ['solhack', 'https://hackathons.solana.com/hackathons'],
  ['dora', 'https://dorahacks.io/api/hackathon/?page=1&page_size=20&status=ongoing'],
  ['dora2', 'https://dorahacks.io/hackathon'],
  ['gib', 'https://api.gib.work/explore'],
  ['gib2', 'https://app.gib.work/explore'],
  ['colosseum', 'https://www.colosseum.com/hackathon'],
  ['chainhack', 'https://www.chainhack.app/'],
];
for (const [k, u] of tries) {
  try {
    const r = await fetch(u, { headers: { 'user-agent': 'Mozilla/5.0', accept: 'application/json,text/html' }, redirect: 'follow' });
    const t = await r.text();
    console.log(`### ${k} ${r.status} ${r.headers.get('content-type')} len=${t.length}`);
    if (k === 'makefun') { const j = JSON.parse(t); const a = Array.isArray(j) ? j : (j.competitions ?? j.data ?? j.items ?? []); console.log('top keys', Object.keys(j).slice(0,10), 'n', a.length); console.log(JSON.stringify(a[0]).slice(0, 1500)); console.log('statuses', [...new Set(a.map(x => x.status))]); }
    else if (k === 'solhack') { console.log([...new Set(t.match(/\/hackathons\/[a-z0-9-]+/g) || [])].join(' ')); const i = t.indexOf('__NEXT_DATA__'); console.log('next', i, t.slice(i, i + 300)); console.log(t.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').slice(0, 1500)); }
    else console.log(t.replace(/\s+/g, ' ').slice(0, 600));
  } catch (e) { console.log(`### ${k} ERR ${e.message}`); }
}

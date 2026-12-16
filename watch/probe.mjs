const H = { 'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/131 Safari/537.36', accept: 'text/html,application/json' };
const urls = process.argv.slice(2);
for (const u of urls) {
  try {
    const r = await fetch(u, { headers: H });
    const t = await r.text();
    console.log(`### ${u} ${r.status} len=${t.length}`);
    const i = t.search(/privacy/i);
    const slugs = [...new Set(t.match(/\/hackathons\/[A-Za-z0-9-]+/g) || [])];
    console.log('slugs', slugs.filter(s => /privacy|bnb/i.test(s)).join(' ') || slugs.slice(0, 40).join(' '));
    if (i >= 0) console.log('ctx', t.slice(Math.max(0, i - 300), i + 600).replace(/\s+/g, ' '));
  } catch (e) { console.log(`### ${u} ERR ${e.message}`); }
}

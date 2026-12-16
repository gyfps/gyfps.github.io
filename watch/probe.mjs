const H = { 'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/131 Safari/537.36', accept: 'text/html,*/*' };
for (const u of process.argv.slice(2)) {
  let t; try { const r = await fetch(u, { headers: H }); t = await r.text(); console.log('=====', u, r.status, t.length); } catch (e) { console.log('=====', u, 'ERR', e.message); continue; }
  if (u.includes('hackquest')) {
    const flat = t.replace(/\\\\/g, '\\').replace(/\\u003c/g, '<').replace(/\\u003e/g, '>').replace(/\\u0026/g, '&').replace(/\\"/g, '"');
    const re = /<a [^>]*href="([^"]+)"[^>]*>([\s\S]{0,200}?)<\/a>/g; let m; const s = new Set();
    while ((m = re.exec(flat))) { const k = m[1] + ' | ' + m[2].replace(/<[^>]+>/g, '').trim(); if (!s.has(k)) { s.add(k); console.log('LINK', k); } }
  } else {
    console.log(t.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, ' ').replace(/[ \t]+/g, ' ').replace(/\n\s*\n+/g, '\n').slice(0, 12000));
  }
}

// Every few hours: checks the places that pay prizes on Solana and pushes what is new to a private ntfy channel.
// Sources: Superteam Earn, make.fun, the Solana Foundation's hackathons, Gibwork and DoraHacks (any chain).
import { readFile, writeFile } from 'node:fs/promises';

const TOPIC = process.env.NTFY_TOPIC;
const STOP = '2027-01-06T00:00:00+01:00'; // watch through 5 January
if (Date.now() >= Date.parse(STOP)) { console.log('past the end date'); process.exit(0); }

const H = { 'user-agent': 'Mozilla/5.0', accept: 'application/json,text/html' };
const get = async (url, as = 'json') => { const r = await fetch(url, { headers: H, signal: AbortSignal.timeout(30_000) }); if (!r.ok) throw new Error(`${url} ${r.status}`); return as === 'json' ? r.json() : r.text(); };
const money = (x, t = 'USDC') => (x ? `${Number(x).toLocaleString('en-US')} ${t}` : 'premio sin indicar');
const day = (d) => (d ? new Date(d).toLocaleDateString('es-ES', { day: 'numeric', month: 'short', timeZone: 'Europe/Madrid' }) : '—');

const sources = {
  // Superteam Earn: open bounties, projects and hackathon tracks.
  async superteam() {
    const j = await get('https://superteam.fun/api/listings?context=all&tab=all&status=open');
    const list = Array.isArray(j) ? j : (j.listings ?? j.data ?? []);
    return list.filter((l) => l.slug).map((l) => ({
      key: l.slug, title: `Superteam: ${l.title}`, url: `https://superteam.fun/earn/listing/${l.slug}`,
      body: `${money(l.rewardAmount, l.token ?? '')} · cierra el ${day(l.deadline)} · ${l._count?.Submission ?? 0} entregas`,
    }));
  },
  // make.fun: coding competitions paid in USDC on Solana, entered with a Solana keypair.
  async makefun() {
    const out = []; let cursor = '';
    for (let page = 0; page < 10; page++) {
      const j = await get(`https://make.fun/api/competitions?status=open${cursor ? `&cursor=${encodeURIComponent(cursor)}` : ''}`);
      for (const c of j.items ?? []) {
        if (c.status && !/open|active|live/i.test(c.status)) continue;
        if (c.deadline && Date.parse(c.deadline) < Date.now()) continue;
        // Only contests worth entering: free to enter and at least $200 for first place.
        if (Number(c.entryFeeUsd ?? 0) > 0) continue;
        if ((c.prizeBands?.[0]?.usd ?? c.rewardAmount ?? 0) < 200) continue;
        out.push({ key: c.slug ?? c.id, title: `make.fun: ${c.title}`, url: `https://make.fun${c.url ?? `/bounty/${c.slug}`}`,
          body: `${money(c.rewardAmount)} (1º: $${c.prizeBands?.[0]?.usd ?? '?'}) · cierra el ${day(c.deadline)} · ${c.submissionCount ?? 0} entradas` });
      }
      if (!j.next_cursor) break; cursor = j.next_cursor;
    }
    return out;
  },
  // Solana Foundation hackathons: a new hackathon, or one that changes status (scheduled, live) or prize.
  async solana() {
    const html = await get('https://hackathons.solana.com/hackathons', 'text');
    const text = html.replace(/<style[\s\S]*?<\/style>|<script[\s\S]*?<\/script>/g, ' ').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
    const out = [];
    const re = /\b(SEEKING SPONSORS|SCHEDULED|LIVE|ACTIVE|OPEN|REGISTRATION OPEN|JUDGING|COMPLETED)\s+#\s*\S+\s+(.+?)\s+(\$[\d,]+(?:\s*\/\s*\$[\d,]+ goal)?)/g;
    for (const m of text.matchAll(re)) {
      const [, status, rest, prize] = m;
      if (/COMPLETED|JUDGING/.test(status)) continue;
      const title = rest.split(/ [A-Z][a-z]+ [a-z]/)[0].slice(0, 60).trim();
      out.push({ key: `${title}|${status}|${prize}`, title: `Hackathon Solana: ${title}`, url: 'https://hackathons.solana.com/hackathons', body: `${status.toLowerCase()} · ${prize}` });
    }
    return out;
  },
  // Gibwork: Solana-native bounties paid in SPL tokens.
  async gibwork() {
    const j = await get('https://api.gib.work/explore');
    return (j.results ?? []).map((b) => ({
      key: b.id, title: `Gibwork: ${b.title}`.slice(0, 120), url: `https://app.gib.work/bounties/${b.id}`,
      body: `${money(((a) => (a >= 1e4 ? a / 10 ** (b.asset?.decimals ?? 6) : a))(Number(b.asset?.amount ?? b.amount ?? b.reward ?? 0)), b.asset?.symbol ?? b.token ?? '')} · ${b.type ?? 'bounty'}`,
    }));
  },
  // DoraHacks: online hackathons on any chain with a cash prize. KYC rules vary, so each one is checked by hand before entering.
  async dorahacks() {
    const j = await get('https://dorahacks.io/api/v1/hub/hackathons?page=1&page_size=60');
    const now = Date.now() / 1000;
    return (j.results ?? [])
      .filter((h) => h.timeline_end > now && h.venue_form !== 1 && Number(h.bonus_price ?? 0) >= 1000)
      .map((h) => ({
        key: h.uname ?? String(h.id), title: `DoraHacks: ${h.title}`.slice(0, 120), url: `https://dorahacks.io/hackathon/${h.uname}/detail`,
        body: `${money(h.bonus_price, h.bonus_token || 'USD')} · cierra el ${day(h.timeline_end * 1000)} · ${h.buidls_count ?? 0} proyectos · ${(h.ecosystem ?? '').slice(0, 40)} · revisar KYC`,
      }));
  },
};

const seenPath = 'watch/seen.json';
const seenAll = JSON.parse(await readFile(seenPath, 'utf8').catch(() => '{}'));
// The first version kept Superteam slugs at the top level.
if (!seenAll.superteam && Object.keys(seenAll).length) { const old = { ...seenAll }; for (const k of Object.keys(seenAll)) delete seenAll[k]; seenAll.superteam = old; }

for (const [name, fetchList] of Object.entries(sources)) {
  let list;
  try { list = await fetchList(); } catch (e) { console.log(`${name}: ${e.message}`); continue; }
  const seen = (seenAll[name] ??= {});
  const first = Object.keys(seen).length === 0;
  let sent = 0;
  for (const it of list) {
    if (seen[it.key]) continue;
    seen[it.key] = new Date().toISOString();
    if (first) continue; // a source's first run only records what is already there
    // JSON publishing keeps emoji and accents in titles (HTTP headers only take Latin-1)
    try {
      const r = await fetch('https://ntfy.sh/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ topic: TOPIC, title: it.title.slice(0, 200), message: it.body, click: it.url, tags: ['moneybag'] }),
      });
      console.log(name, r.status, it.title);
    } catch (e) {
      console.log(name, 'push failed', e.message, it.title);
    }
    sent++;
  }
  console.log(`${name}: ${list.length} open, ${sent} new pushed${first ? ' (first run: recorded only)' : ''}`);
  for (const it of list) console.log(`  · ${it.title} | ${it.body}`);
}
await writeFile(seenPath, JSON.stringify(seenAll, null, 1) + '\n');

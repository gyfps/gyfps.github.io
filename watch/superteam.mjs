// Every few hours: lists Superteam Earn's open listings and pushes the new ones to an ntfy topic.
import { readFile, writeFile } from 'node:fs/promises';

const TOPIC = process.env.NTFY_TOPIC;
const STOP = '2027-01-01T00:00:00+01:00'; // the submission credits expire on 1 January
if (Date.now() >= Date.parse(STOP)) { console.log('past the end date'); process.exit(0); }

const res = await fetch('https://superteam.fun/api/listings?context=all&tab=all&status=open', { headers: { accept: 'application/json', 'user-agent': 'Mozilla/5.0' } });
if (!res.ok) throw new Error(`Superteam ${res.status}`);
const j = await res.json();
const list = Array.isArray(j) ? j : (j.listings ?? j.data ?? []);
const seenPath = 'watch/seen.json';
const seen = JSON.parse(await readFile(seenPath, 'utf8').catch(() => '{}'));
const first = Object.keys(seen).length === 0;
let sent = 0;
for (const l of list) {
  if (!l.slug || seen[l.slug]) continue;
  seen[l.slug] = new Date().toISOString();
  if (first) continue; // the first run only records what is already open
  const prize = l.rewardAmount ? `${Number(l.rewardAmount).toLocaleString('en-US')} ${l.token ?? ''}`.trim() : 'premio variable';
  const deadline = l.deadline ? new Date(l.deadline).toLocaleDateString('es-ES', { day: 'numeric', month: 'short', timeZone: 'Europe/Madrid' }) : '—';
  const subs = l._count?.Submission ?? 0;
  const r = await fetch(`https://ntfy.sh/${TOPIC}`, {
    method: 'POST',
    headers: { Title: `Nuevo en Superteam: ${l.title}`.slice(0, 200), Click: `https://superteam.fun/earn/listing/${l.slug}`, Tags: 'moneybag' },
    body: `${prize} · cierra el ${deadline} · ${subs} entregas · ${l.type ?? ''}`,
  });
  console.log(r.status, l.title);
  sent++;
}
await writeFile(seenPath, JSON.stringify(seen, null, 1) + '\n');
console.log(`${list.length} open, ${sent} new pushed${first ? ' (first run: recorded only)' : ''}`);

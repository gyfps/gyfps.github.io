const H = { 'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/131 Safari/537.36', accept: 'text/html' };
for (const u of process.argv.slice(2)) {
  const t = await (await fetch(u, { headers: H })).text();
  // Next.js flight data holds the hackathon object as escaped JSON; pull readable strings.
  const flat = t.replace(/\\"/g, '"').replace(/\\n/g, '\n').replace(/\\u003c/g, '<').replace(/\\u003e/g, '>');
  const keys = ['"name"', 'participants', 'members', 'projectCount', 'registrationCount', 'submission', 'judg', 'criteria', 'reward', 'prize', 'KYC', 'eligib', 'team', 'deadline'];
  console.log('### len', t.length);
  const text = flat.replace(/<script[\s\S]*?<\/script>/g, ' ').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
  console.log('TEXT', text.slice(0, 6000));
  for (const k of keys) { let i = -1, n = 0; while ((i = flat.indexOf(k, i + 1)) >= 0 && n < 3) { console.log(`[${k}]`, flat.slice(Math.max(0, i - 120), i + 380).replace(/\s+/g, ' ')); n++; } }
}

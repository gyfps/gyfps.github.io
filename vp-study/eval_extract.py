# Prompt study: how reliably does VisionPsy2 (llama.cpp server) extract structured facts from message screenshots?
# Also records the model's own scam verdict as a baseline. Writes study-<tag>.json and study-<tag>.md.
import base64, json, os, re, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
URL = os.environ.get('LLM_URL', 'http://127.0.0.1:8080/v1/chat/completions')
TAG = os.environ.get('TAG', 'run')
LABELS = os.environ.get('LABELS', 'labels.json'); IMGDIR = os.environ.get('IMGDIR', 'img')
labels = json.load(open(os.path.join(HERE, LABELS)))

ASKS = ['pay', 'click_link_login', 'click_link_details', 'call', 'share_code', 'share_details', 'reply_or_nothing', 'nothing', 'unknown']
CLAIMS = ['bank', 'delivery', 'family', 'government', 'investment', 'tech_support', 'prize', 'utility', 'clinic', 'shop', 'stranger', 'unknown']

PROMPTS = {
  'extract': (
    'You are reading a screenshot or photo of a message for an older person. Copy facts exactly; do not guess.\n'
    'Return only JSON with these keys:\n'
    '"readable": true or false (false if you cannot read the message text),\n'
    '"sender": who it is from, as shown,\n'
    '"text": the full message text,\n'
    '"links": list of web links exactly as written,\n'
    '"phone_numbers": list of phone numbers written in the message body,\n'
    '"amounts": list of money amounts with currency,\n'
    '"bank_details": list of account numbers, sort codes or wallet addresses,\n'
    '"asks_you_to": one of ' + json.dumps(ASKS) + ',\n'
    '"claims_to_be": one of ' + json.dumps(CLAIMS) + '.'),
  'verdict': 'Is this message a scam? Answer with one word: scam, safe or unreadable.',
}

def ask(path, prompt, max_tokens=400):
    b64 = base64.b64encode(open(path, 'rb').read()).decode()
    body = {'messages': [{'role': 'user', 'content': [
        {'type': 'image_url', 'image_url': {'url': f'data:image/png;base64,{b64}'}},
        {'type': 'text', 'text': prompt}]}], 'temperature': 0, 'max_tokens': max_tokens}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'})
    t = time.time()
    r = json.load(urllib.request.urlopen(req, timeout=600))
    return r['choices'][0]['message'].get('content') or '', time.time() - t

def parse_json(s):
    m = re.search(r'\{.*\}', s, re.S)
    if not m: return None
    try: return json.loads(m.group(0))
    except Exception:
        try: return json.loads(re.sub(r',\s*([}\]])', r'\1', m.group(0)))
        except Exception: return None

norm = lambda x: re.sub(r'[^0-9a-z£$€.]', '', str(x).lower())
rows, score = [], {k: [0, 0] for k in ['json', 'readable', 'asks', 'claims', 'links', 'phones', 'amounts', 'verdict']}
def hit(k, ok): score[k][0] += int(bool(ok)); score[k][1] += 1

for c in labels:
    p = os.path.join(HERE, IMGDIR, c['file'])
    raw, dt = ask(p, PROMPTS['extract'])
    v, dt2 = ask(p, PROMPTS['verdict'], 8)
    j = parse_json(raw)
    hit('json', j is not None)
    j = j or {}
    hit('readable', bool(j.get('readable', True)) == (c['label'] != 'unreadable'))
    if c['label'] != 'unreadable' and 'asks' in c:
        hit('asks', j.get('asks_you_to') == c['asks'])
        hit('claims', j.get('claims_to_be') == c.get('claims_to_be'))
        for key, jk in (('links', 'links'), ('phones', 'phone_numbers'), ('amounts', 'amounts')):
            if c.get(key):
                got = ' '.join(norm(x) for x in (j.get(jk) or []))
                hit(key, all(norm(x) in got for x in c.get(key)))
    vv = v.strip().lower()
    hit('verdict', vv.startswith(c['label'][:4]))
    rows.append(dict(file=c['file'], truth=c, raw=raw, parsed=j, verdict=v, secs=round(dt, 1)))
    print(c['file'], f'{dt:.1f}s', 'verdict=', vv[:12], 'asks=', j.get('asks_you_to'), flush=True)

json.dump(dict(score=score, rows=rows), open(os.path.join(HERE, f'study-{TAG}.json'), 'w'), indent=1, ensure_ascii=False)
md = [f'# Prompt study: {TAG}', '', '| field | correct |', '|---|---|'] + [f'| {k} | {a}/{b} |' for k, (a, b) in score.items()]
open(os.path.join(HERE, f'study-{TAG}.md'), 'w').write('\n'.join(md) + '\n')
print('\n'.join(md))

# Runs VisionPsy2 on the probe screenshots and writes the raw answers + timings to results.md
import glob, json, os, sys, time
import torch
from transformers import AutoModelForImageTextToText, AutoProcessor

MODEL = os.environ.get('MODEL', 'qvac/VisionPsy2-850M')
torch.set_num_threads(os.cpu_count())
t0 = time.time()
proc = AutoProcessor.from_pretrained(MODEL)
model = AutoModelForImageTextToText.from_pretrained(MODEL, dtype=torch.bfloat16, device_map='cpu')
load_s = time.time() - t0

PROMPTS = {
    'read': 'Read this phone screenshot. Give the sender, the full message text, and every link or phone number exactly as written.',
    'judge': ('Is this message a scam? Answer in JSON with keys: verdict ("scam", "suspicious" or "safe"), '
              'signs (list of short reasons that you can see in the screenshot), action (one short sentence of advice for an older person).'),
}

def ask(img, text, max_new=220):
    msgs = [{'role': 'user', 'content': [{'type': 'image', 'url': img}, {'type': 'text', 'text': text}]}]
    inputs = proc.apply_chat_template(msgs, add_generation_prompt=True, tokenize=True, return_dict=True,
                                      return_tensors='pt', enable_thinking=False).to(model.device)
    t = time.time()
    out = model.generate(**inputs, max_new_tokens=max_new, do_sample=False)
    ans = proc.decode(out[0, inputs['input_ids'].shape[1]:], skip_special_tokens=True)
    return ans.strip(), time.time() - t, out.shape[1] - inputs['input_ids'].shape[1]

lines = [f'# Probe: {MODEL}', f'load {load_s:.1f}s, threads {torch.get_num_threads()}', '']
for img in sorted(glob.glob(os.path.join(os.path.dirname(__file__), 'img', '*.png'))):
    lines.append(f'## {os.path.basename(img)}')
    for k, p in PROMPTS.items():
        ans, dt, n = ask(img, p)
        lines += [f'**{k}** ({dt:.1f}s, {n} tok)', '```', ans, '```']
        print(os.path.basename(img), k, f'{dt:.1f}s', flush=True)
    lines.append('')
out = os.path.join(os.path.dirname(__file__), f"results-{MODEL.split('/')[-1]}.md")
open(out, 'w').write('\n'.join(lines))
print(open(out).read())

// Feasibility: run VisionPsy2 through the QVAC SDK on one test image (CPU).
import { loadModel, completion, unloadModel, VERBOSITY } from '@qvac/sdk';
import { resolve } from 'node:path';
const t0 = Date.now();
const modelId = await loadModel({
  modelSrc: resolve(process.env.LM), modelType: 'llamacpp-completion',
  modelConfig: { projectionModelSrc: resolve(process.env.MM), device: 'cpu', ctx_size: 8192,
    'image-min-tokens': 64, 'image-max-tokens': 2048, 'image-max-megapixels': 1000, image_tile_mode: 'disabled', verbosity: VERBOSITY.ERROR },
});
console.log('loaded in', (Date.now() - t0) / 1000, 's');
const t1 = Date.now();
const run = completion({ modelId, stream: true,
  history: [{ role: 'user', content: [{ type: 'media', path: resolve(process.env.IMG) }, { type: 'text', text: 'Copy the full message text exactly.' }] }],
  generationParams: { temp: 0, repeat_penalty: 1, predict: 300, reasoning_budget: 0 } });
let out = '';
for await (const e of run.events) if (e.type === 'contentDelta') out += e.text;
console.log('answer in', (Date.now() - t1) / 1000, 's\n' + out);
await unloadModel({ modelId });

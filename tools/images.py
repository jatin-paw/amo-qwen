#!/usr/bin/env python3
"""Draw the waiting pictures of a PAW job with ComfyUI (CPU), one at a time, and hand each one back to PAW as a small JPEG.
  python tools/images.py --job ID --token TOKEN --paw URL
PAW decides what to draw (the prompts the team and Claude settled on); nothing about the job is written in this repository. Needs ComfyUI running on 127.0.0.1:8188."""
import argparse, base64, io, json, sys, time, urllib.parse, urllib.request

sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from pawlib import post, progress

URL, CKPT, STEPS = 'http://127.0.0.1:8188', 'v1-5-pruned-emaonly-fp16.safetensors', 15
NEGATIVE = 'blurry, low quality, text, letters, watermark, logo, distorted, deformed, extra fingers'


def graph(text, seed, w, h, tag):
    return {
      '1': {'class_type': 'CheckpointLoaderSimple', 'inputs': {'ckpt_name': CKPT}},
      '2': {'class_type': 'CLIPTextEncode', 'inputs': {'text': text, 'clip': ['1', 1]}},
      '3': {'class_type': 'CLIPTextEncode', 'inputs': {'text': NEGATIVE, 'clip': ['1', 1]}},
      '4': {'class_type': 'EmptyLatentImage', 'inputs': {'width': w, 'height': h, 'batch_size': 1}},
      '5': {'class_type': 'KSampler', 'inputs': {'model': ['1', 0], 'positive': ['2', 0], 'negative': ['3', 0], 'latent_image': ['4', 0],
            'seed': seed, 'steps': STEPS, 'cfg': 7.0, 'sampler_name': 'euler', 'scheduler': 'normal', 'denoise': 1.0}},
      '6': {'class_type': 'VAEDecode', 'inputs': {'samples': ['5', 0], 'vae': ['1', 2]}},
      '7': {'class_type': 'SaveImage', 'inputs': {'images': ['6', 0], 'filename_prefix': tag}},
    }


def call(path, data=None):
    req = urllib.request.Request(URL + path, data=json.dumps(data).encode() if data else None, headers={'Content-Type': 'application/json'})
    return json.load(urllib.request.urlopen(req, timeout=60))


def draw(text, seed, w, h, tag):
    """One picture as JPEG bytes. Raises with a short reason when ComfyUI fails or takes longer than 40 minutes."""
    t0 = time.time()
    pid = call('/prompt', {'prompt': graph(text, seed, w, h, tag)})['prompt_id']
    while True:
        hist = call(f'/history/{pid}')
        if pid in hist:
            break
        if time.time() - t0 > 2400:
            raise RuntimeError('ComfyUI took longer than 40 minutes for one picture.')
        time.sleep(4)
    st = hist[pid].get('status', {})
    if st.get('status_str') != 'success':
        raise RuntimeError('ComfyUI reported a problem: ' + json.dumps(st.get('messages', st))[:300])
    out = next(iter(hist[pid]['outputs'].values()))['images'][0]
    q = urllib.parse.urlencode({'filename': out['filename'], 'subfolder': out.get('subfolder', ''), 'type': out.get('type', 'output')})
    png = urllib.request.urlopen(URL + '/view?' + q, timeout=60).read()
    from PIL import Image
    with Image.open(io.BytesIO(png)) as im:
        buf = io.BytesIO(); im.convert('RGB').save(buf, 'JPEG', quality=86)
    return buf.getvalue()


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--job', required=True); ap.add_argument('--token', required=True); ap.add_argument('--paw', required=True)
    a = ap.parse_args()
    c = post(a.paw, '/api/labs/runner/claim', {'job_id': a.job, 'token': a.token})
    if c.get('mode') != 'images':
        sys.exit('PAW did not give a picture job.')
    w, h, items = c['size']['w'], c['size']['h'], c['items']
    progress(a.paw, a.job, a.token, f'Drawing {len(items)} picture{"" if len(items) == 1 else "s"} with ComfyUI')
    failed = []
    for n, it in enumerate(items, 1):
        t0 = time.time()
        try:
            jpg = draw(it['prompt'], it['seed'], w, h, f"{it['id']}v{it['v']}")
            post(a.paw, '/api/labs/runner/image', {'job_id': a.job, 'token': a.token, 'id': it['id'], 'v': it['v'], 'mime': 'image/jpeg', 'data': base64.b64encode(jpg).decode()})
            progress(a.paw, a.job, a.token, f'Picture {n} of {len(items)} drawn in {time.time() - t0:.0f} s')
        except Exception as e:
            failed.append(it['id']); progress(a.paw, a.job, a.token, f"Picture {it['id']} failed: {str(e)[:160]}")
    post(a.paw, '/api/labs/runner/image', {'job_id': a.job, 'token': a.token, 'done': True, 'ok': not failed, **({'error': f"{len(failed)} picture{'' if len(failed) == 1 else 's'} could not be drawn."} if failed else {})})
    if failed:
        sys.exit(1)


if __name__ == '__main__':
    try:
        main()
    except SystemExit:
        raise
    except Exception as e:
        print(f'FAILED: {e}', file=sys.stderr)
        try:
            a = sys.argv; post(a[a.index('--paw') + 1], '/api/labs/runner/image', {'job_id': a[a.index('--job') + 1], 'token': a[a.index('--token') + 1], 'done': True, 'ok': False, 'error': str(e)[:250]})
        except Exception:
            pass
        sys.exit(1)

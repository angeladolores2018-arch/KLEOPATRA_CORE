#!/usr/bin/env python3
import os, sys
from pathlib import Path
MODEL = Path(os.environ.get('PTN_MODEL_PATH','')).expanduser()
if not MODEL.exists():
    print('ERROR: PTN_MODEL_PATH not set or file missing', flush=True)
    raise SystemExit(2)
try:
    from llama_cpp import Llama
except Exception as e:
    print('ERROR: llama_cpp not available: ' + str(e), flush=True)
    raise SystemExit(3)
llm = Llama(model_path=str(MODEL), n_ctx=2048, n_threads=4, verbose=False)
print('hey queen ✨', flush=True)
print('PTN AI CLI ready. Type and press Enter. Type /exit to quit.', flush=True)
while True:
    try:
        q = input('> ').strip()
    except EOFError:
        break
    if not q:
        continue
    if q.lower() in ('/exit','exit','quit'):
        break
    prompt = 'You are PTN AI. Reply in English.\nUser: ' + q + '\nAssistant:'
    out = llm(prompt, max_tokens=220, temperature=0.7, stop=['User:'])
    text = out.get('choices',[{}])[0].get('text','').strip()
    print(text, flush=True)

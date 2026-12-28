"""Merge the LoRA adapter into the base model at a chosen strength; writes <out>/base for solve.py.

python merge_adapter.py --model models/Qwen3-1.7B --adapter runs/sft/adapter --scale 0.8 --out weights
"""
import argparse
import hashlib
import os

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

ap = argparse.ArgumentParser()
ap.add_argument("--model", required=True)
ap.add_argument("--adapter", required=True)
ap.add_argument("--scale", type=float, default=1.0)
ap.add_argument("--out", required=True)
a = ap.parse_args()
model = AutoModelForCausalLM.from_pretrained(a.model, dtype=torch.float16)
model = PeftModel.from_pretrained(model, a.adapter)
for m in model.modules():
    if hasattr(m, "scaling") and isinstance(m.scaling, dict):
        for k in m.scaling:
            m.scaling[k] *= a.scale
model = model.merge_and_unload()
base = os.path.join(a.out, "base")
model.save_pretrained(base)
AutoTokenizer.from_pretrained(a.model).save_pretrained(base)
for f in sorted(os.listdir(base)):
    if f.endswith(".safetensors"):
        with open(os.path.join(base, f), "rb") as h:
            print(f, hashlib.file_digest(h, "sha256").hexdigest())
print(f"{sum(p.numel() for p in model.parameters()):,} parameters, scale {a.scale}")

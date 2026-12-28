"""Keep only the text part of Qwen3.5-2B (no vision encoder, no draft head), so the model is under 2.0B parameters.

python strip_vision.py models/Qwen3.5-2B models/Qwen3.5-2B-text
"""
import sys

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

src, dst = sys.argv[1:3]
model = AutoModelForCausalLM.from_pretrained(src, dtype=torch.bfloat16)
n = sum(p.numel() for p in model.parameters())
print(type(model).__name__, f"{n:,} parameters")
assert n <= 2_000_000_000
model.save_pretrained(dst)
AutoTokenizer.from_pretrained(src).save_pretrained(dst)

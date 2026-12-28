cd ~/sbbr/repo; python3 - <<X
import json,glob
f=max(glob.glob("runs/main/ckpt/checkpoint-*/trainer_state.json"),key=lambda p:int(p.split("-")[-1].split("/")[0]))
h=[x for x in json.load(open(f))["log_history"] if "loss" in x]
print("loss:", " ".join(f'{x["step"]}:{x["loss"]:.3f}' for x in h[-1::-8][::-1]))
X

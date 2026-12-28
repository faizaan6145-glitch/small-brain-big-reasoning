# speed.sh <model> <micro-bs> <accum> <steps>: short training speed and memory test
cd ~/sbbr/repo; . ~/sbbr/venv/bin/activate; export PYTORCH_ALLOC_CONF=expandable_segments:True
rm -rf runs/speed
python train_sft.py --model $1 --train data/train.jsonl --out runs/speed --n 4000 --micro-bs $2 --grad-accum $3 --max-steps $4 --save-steps 100000 > runs_speed.log 2>&1 &
P=$!; M=0
while kill -0 $P 2>/dev/null; do m=$(/usr/lib/wsl/lib/nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits); [ $m -gt $M ] && M=$m; sleep 1; done
python - <<X
import json
try:
    m=json.load(open('runs/speed/train_metrics.json')); n=$2*$3*$4
    s=m['seconds']; print(f"{n/s:.2f} puzzles/s, ~{n*m['seq_stats']['mean']/s:.0f} tokens/s, 64k puzzles in {64000/(n/s)/3600:.1f} h, loss {m['train_loss']:.3f}, mean len {m['seq_stats']['mean']:.0f}, max {m['seq_stats']['max']}")
except Exception as e: print('FAILED', e)
X
echo "peak GPU memory $M MiB"; grep -E "Error|error" runs_speed.log | tail -3 | cut -c1-300

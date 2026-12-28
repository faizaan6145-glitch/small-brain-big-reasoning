# one line every 30 min, plus restarts, errors and the end
cd ~/sbbr/repo; n=0; last=$(grep -c "=== " runs/train.log)
while true; do
  c=$(grep -c "=== " runs/train.log)
  if [ "$c" != "$last" ]; then grep "=== " runs/train.log | tail -n $((c-last)); last=$c; fi
  grep -qE "TRAINING FINISHED|GAVE UP" runs/train.log && exit 0
  if [ $((n % 30)) = 5 ]; then
    p=$(tail -c 2000 runs/train.log | tr '\r' '\n' | grep -oE "[0-9]+/4773 \[[^]]*\]" | tail -1)
    l=$(grep -oE "'loss': '?[0-9.]+" runs/train.log | tail -1)
    echo "$(TZ=Asia/Kolkata date +%H:%M) step $p | $l | GPU $(/usr/lib/wsl/lib/nvidia-smi --query-gpu=utilization.gpu,temperature.gpu --format=csv,noheader) | checkpoints: $(ls runs/main/ckpt 2>/dev/null | wc -l)"
  fi
  n=$((n+1)); sleep 60
done

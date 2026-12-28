# wait $1 minutes (or until training ends / restarts), then print one status report
cd ~/sbbr/repo; s=$(grep -c "=== " runs/train.log)
for i in $(seq 1 $1); do sleep 60; [ "$(grep -c "=== " runs/train.log)" != "$s" ] && break; done
grep "=== " runs/train.log | tail -3
tail -c 3000 runs/train.log | tr '\r' '\n' | grep -oE "[0-9]+/4773 \[[^]]*\]" | tail -1
grep -oE "loss.{2,4}[0-9.]+" runs/train.log | tail -3 | tr '\n' ' '; echo
echo "checkpoints: $(ls runs/main/ckpt 2>/dev/null | tr '\n' ' ')"
/usr/lib/wsl/lib/nvidia-smi --query-gpu=memory.used,utilization.gpu,temperature.gpu --format=csv,noheader
bash ~/sbbr/loss.sh

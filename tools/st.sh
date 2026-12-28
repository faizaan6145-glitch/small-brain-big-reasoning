cd ~/sbbr/repo
for f in out/base17.log out/base35.log; do [ -f $f ] && echo "== $f" && grep -E "vLLM failed|parameters:|Maximum conc|KV cache size|wrote|Error" $f | tail -5 | cut -c1-230; done
/usr/lib/wsl/lib/nvidia-smi --query-gpu=memory.used,utilization.gpu,power.draw,temperature.gpu --format=csv,noheader

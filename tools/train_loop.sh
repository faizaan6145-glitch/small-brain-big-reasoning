# train_loop.sh <args>: run training; after a crash continue from the last checkpoint (at most 6 tries)
cd ~/sbbr/repo; . ~/sbbr/venv/bin/activate; export PYTORCH_ALLOC_CONF=expandable_segments:True HF_HUB_OFFLINE=1
mkdir -p runs
for try in 1 2 3 4 5 6; do
  echo "=== start $try: $(date)" >> runs/train.log
  python train_sft.py "$@" >> runs/train.log 2>&1 && { echo "=== TRAINING FINISHED $(date)" >> runs/train.log; exit 0; }
  echo "=== stopped with an error, retrying in 20 s" >> runs/train.log; sleep 20
done
echo "=== GAVE UP" >> runs/train.log; exit 1

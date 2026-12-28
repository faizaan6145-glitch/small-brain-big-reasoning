# usage: ev.sh <weights-base-dir> <tag> <votes>   score a model on the local test
cd ~/sbbr/repo; . ~/sbbr/venv/bin/activate
rm -rf /tmp/w_$2; mkdir -p /tmp/w_$2 out; ln -s $(realpath $1) /tmp/w_$2/base
SOLVE_VOTES=$3 HF_HUB_OFFLINE=1 VLLM_NO_USAGE_STATS=1 python solve.py --input data/local_test_inputs.jsonl --output-dir out/$2 --weights-dir /tmp/w_$2 > out/$2.log 2>&1
grep -E "parameters:|wrote|vLLM failed|Error" out/$2.log | tail -8
python validate.py out/$2/predictions.csv data/local_test_inputs.jsonl out/$2/generations.jsonl | tail -4
python evaluate.py out/$2/predictions.csv data/local_test.jsonl --details

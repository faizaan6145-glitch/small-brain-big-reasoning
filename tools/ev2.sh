# ev2.sh <adapter-dir> <tag> <trained votes> <base votes> [input] [labels]: every puzzle gets all votes; rules are compared afterwards
cd ~/sbbr/repo; . ~/sbbr/venv/bin/activate; I=${5:-data/local_test_inputs.jsonl}; L=${6:-data/local_test.jsonl}
W=/tmp/w_$2; rm -rf $W; mkdir -p $W out; ln -s $(realpath models/Qwen3-1.7B) $W/base; cp -r $1 $W/adapter
SOLVE_AGREE=1.01 SOLVE_TRAINED_VOTES=$3 SOLVE_BASE_VOTES=$4 HF_HUB_OFFLINE=1 python solve.py --input $I --output-dir out/$2 --weights-dir $W > out/$2.log 2>&1
grep -E "parameters:|wrote|vLLM failed|falling|untrained mode" out/$2.log | tail -4
python validate.py out/$2/predictions.csv $I out/$2/generations.jsonl | tail -3
python evaluate.py out/$2/predictions.csv $L --details

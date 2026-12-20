#!/bin/sh
set -eu
python main.py -i data/input.json -o data/output1.json -m stats
python main.py -i data/input.txt -o data/output2.json -m process --min 0 --max 10 -v
python main.py -i data/input.json -o data/output3.json -m stats --max 10
python main.py -i data/input.txt -o data/output4.json -m analyze --max 10
python main.py -i data/input.txt -o data/output5.json -m process --max 10 --scale 10

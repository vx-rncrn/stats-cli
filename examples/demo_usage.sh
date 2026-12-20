#!/bin/sh
set -eu
python main.py -i data/values.txt --mode process --min-value 10 --max-value 20
python main.py -i data/values.txt --mode analyze --outlier-threshold 50
python main.py -i data/values.txt --mode stats
python main.py -i data/values.txt -o data/output.json -m process --outlier-threshold 50 --normalize minmax -v
python main.py -i data/input.json -m stats --max-value 10 --normalize zscore

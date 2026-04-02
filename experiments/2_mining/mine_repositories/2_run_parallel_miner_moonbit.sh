#!/bin/bash

mkdir -p logs
mkdir -p logs/moonbit

for ((i=1; i<=5; i++))
do
    nohup bash ./moonbit_miner.sh $i > ./logs/moonbit/moonbit_miner_$i.log 2>&1 &
done

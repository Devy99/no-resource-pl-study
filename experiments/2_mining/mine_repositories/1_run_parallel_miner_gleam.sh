#!/bin/bash

mkdir -p logs
mkdir -p logs/gleam

for ((i=1; i<=30; i++))
do
    nohup bash ./gleam_miner.sh $i > ./logs/gleam/gleam_miner_$i.log 2>&1 &
done

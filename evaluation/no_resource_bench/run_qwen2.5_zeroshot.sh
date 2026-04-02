#!/bin/bash

OUTPUT_DIR="results"
mkdir -p $OUTPUT_DIR

MODEL_NAME="hosted_vllm/Qwen/Qwen2.5-Coder-32B-Instruct"
ITERATIONS=10
TEMPERATURE=0.2
MAX_TOKENS=1024
API_BASE="http://localhost:8000/v1"

AVAILABLE_LANGUAGES=("Gleam" "MoonBit")
BENCHMARKS=("humaneval" "mbpp" "mceval_hard")

for LANGUAGE in "${AVAILABLE_LANGUAGES[@]}"; do
    echo "Running evaluation for language: $LANGUAGE"

    for BENCHMARK in "${BENCHMARKS[@]}"; do
        echo "Running benchmark: $BENCHMARK"

        if [ "$BENCHMARK" == "mceval_hard" ]; then
            MAX_TOKENS=4096
        else
            MAX_TOKENS=1024
        fi
    
        python3 -u pipeline.py \
            --model $MODEL_NAME \
            --language $LANGUAGE \
            --benchmark $BENCHMARK \
            --strategy_name "zeroshot" \
            --iterations $ITERATIONS \
            --output_dir $OUTPUT_DIR \
            --temperature $TEMPERATURE \
            --max_tokens $MAX_TOKENS \
            --api_base $API_BASE 
        done

done

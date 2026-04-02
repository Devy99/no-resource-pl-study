#!/bin/bash

OUTPUT_DIR="results"
mkdir -p $OUTPUT_DIR

MODEL_NAME="o3-mini-2025-01-31"
ITERATIONS=10
MAX_TOKENS=10000

AVAILABLE_LANGUAGES=("Gleam" "MoonBit")
BENCHMARKS=("humaneval" "mbpp" "mceval_hard")

for LANGUAGE in "${AVAILABLE_LANGUAGES[@]}"; do
    echo "Running evaluation for language: $LANGUAGE"

    for BENCHMARK in "${BENCHMARKS[@]}"; do
        echo "Running benchmark: $BENCHMARK"

        # If benchmark is mceval, max_tokens is set to 32768
        if [ "$BENCHMARK" == "mceval_hard" ]; then
            MAX_TOKENS=32768
        else
            MAX_TOKENS=10000
        fi
    
        python3 -u pipeline.py \
            --model $MODEL_NAME \
            --language $LANGUAGE \
            --benchmark $BENCHMARK \
            --strategy_name "zeroshot" \
            --iterations $ITERATIONS \
            --output_dir $OUTPUT_DIR \
            --max_completion_tokens $MAX_TOKENS 
        done

done

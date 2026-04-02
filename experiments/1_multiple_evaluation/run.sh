#!/bin/bash

# Init MultiPL-E environment
# 
if [ ! -d "MultiPL-E" ]; then
    echo "Cloning MultiPL-E repository..."
    git clone https://github.com/nuprl/MultiPL-E.git
    cd MultiPL-E
    git checkout ffbaf12a32dcfe12035b4fdd50fbf1a54f9726a7
    cd ..
    cp eval_litellm.py MultiPL-E/
fi

TAG="multipl-e-eval"
IMAGE="ghcr.io/nuprl/multipl-e-evaluation:latest"
if [ "$(docker images -q $IMAGE 2> /dev/null)" == "" ]; then
    echo "Pulling and tagging Multipl-E image..."
    docker pull $IMAGE
    docker tag $IMAGE $TAG
else
    echo "Multipl-E image already set up. Continuing..."
fi

# Benchmark parameters
EXPERIMENT="zeroshot"

MODEL=$1
MODEL_LABEL=$(echo $MODEL | cut -d'/' -f 2)
IS_REASONING_MODEL=$2

MAX_TOKENS=1024
TEMPERATURE=0.2
if [ "$IS_REASONING_MODEL" == "True" ]; then
    MAX_TOKENS=10000
fi

# Check if the model is hosted on vllm
if [[ $MODEL == *"vllm"* ]]; then
    MODEL_LABEL=$(echo $MODEL | cut -d'/' -f 3)
    echo "Model label: $MODEL_LABEL"
fi

BATCH_SIZE=1
COMPLETION_LIMIT=10
BENCHMARKS_DIR="./benchmarks"
BENCHMARKS=("humaneval" "mbpp")
LANGUAGES=("java" "py" "jl" "lua" "r" "rkt" "hs")
LANGUAGE_LABELS=("Java" "Python" "Julia" "Lua" "R" "Racket" "Haskell")

for i in "${!LANGUAGES[@]}"; do
    LANGUAGE="${LANGUAGES[$i]}"
    LANGUAGE_LABEL="${LANGUAGE_LABELS[$i]}"
    echo " ============= Running $LANGUAGE language ============="

    for BENCHMARK in "${BENCHMARKS[@]}"; do
        echo "Running $BENCHMARK-$LANGUAGE benchmark with model $MODEL..."
        echo "------------------------------------------------------------------------------"
        echo "Arguments: --model $MODEL --batch_size $BATCH_SIZE --max_tokens $MAX_TOKENS --temperature $TEMPERATURE --completion_limit $COMPLETION_LIMIT --benchmark $BENCHMARK --language $LANGUAGE"
        echo "------------------------------------------------------------------------------"

        OUTPUT_DIR="./results/$EXPERIMENT/$MODEL_LABEL/$LANGUAGE/$BENCHMARK"
        mkdir -p $OUTPUT_DIR

        BENCHMARK_DATASET="$BENCHMARKS_DIR/$BENCHMARK-$LANGUAGE.jsonl"
        python3 -Ou ./MultiPL-E/eval_litellm.py \
                --model $MODEL \
                --is-reasoning-model $IS_REASONING_MODEL \
                --language-label $LANGUAGE_LABEL \
                --use-local \
                --dataset $BENCHMARK_DATASET \
                --lang $LANGUAGE \
                --temperature $TEMPERATURE \
                --batch-size $BATCH_SIZE \
                --completion-limit $COMPLETION_LIMIT \
                --max-tokens $MAX_TOKENS \
                --output-dir-prefix $OUTPUT_DIR 
        
        # Backup the output directory 
        BACKUP_DIR="./results-bkp/$EXPERIMENT/$MODEL_LABEL/$LANGUAGE/$BENCHMARK"
        mkdir -p $BACKUP_DIR
        cp -r $OUTPUT_DIR/* $BACKUP_DIR

        # Normalize the output
        echo "Normalizing the output..."
        python3 -u ./normalize.py --input_dir $OUTPUT_DIR --language $LANGUAGE_LABEL 

        echo "Running evaluation script..."
        docker run --rm --network none -v ./$OUTPUT_DIR:/$OUTPUT_DIR:rw multipl-e-eval --dir /$OUTPUT_DIR --output-dir /$OUTPUT_DIR --recursive

        echo "Printing the results..."
        python3 -u ./MultiPL-E/pass_k.py ./$OUTPUT_DIR/* | tee $OUTPUT_DIR/pass_result_temp_${EXPERIMENT}.csv

        echo "======================================================================================================================="
    done
done


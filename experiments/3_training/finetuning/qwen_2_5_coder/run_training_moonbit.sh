MODEL_NAME="Qwen/Qwen2.5-Coder-32B-Instruct"
LANGUAGE="moonbit"

echo "Tokenizing data for fine-tuning in ${LANGUAGE} language using model ${MODEL_NAME} ..."
TOKENIZER_PATH=$MODEL_NAME
INPUT_PATH="./data/${LANGUAGE}_fine_tuning.jsonl"
OUTPUT_PATH="./data/${LANGUAGE}_fine_tuning_processed.jsonl"
python3 -u binarize_data.py \
        -input_path ${INPUT_PATH} \
        -output_path ${OUTPUT_PATH} \
        -workers 64 \
        -tokenizer_path ${TOKENIZER_PATH} \
        -save_format .jsonl


GRAD_ACCU=4
BATCH_SIZE=1
MICRO_BATCH_SIZE=1
DATA_PATH=$OUTPUT_PATH

LR=5e-5
NUM_EPOCHS=5
MAX_LENGTH=4096
PEFT_CONFIG_FOLDER="./configs/lora"
OUTPUT_DIR="checkpoints_finetuning_${LANGUAGE}"

echo "Starting fine-tuning for ${LANGUAGE} language using model ${MODEL_NAME} ..."
python3 -u train.py \
    --model_name_or_path ${MODEL_NAME} \
    --data_path $DATA_PATH \
    --model_max_length ${MAX_LENGTH} \
    --output_dir ${OUTPUT_DIR} \
    --num_train_epochs $NUM_EPOCHS \
    --per_device_train_batch_size ${MICRO_BATCH_SIZE} \
    --gradient_accumulation_steps ${GRAD_ACCU} \
    --per_device_eval_batch_size 4 \
    --evaluation_strategy "no" \
    --save_strategy "epoch" \
    --save_total_limit 100 \
    --learning_rate ${LR} \
    --warmup_ratio 0.1 \
    --lr_scheduler_type "cosine" \
    --logging_strategy "steps" \
    --logging_steps 1 \
    --bf16 True \
    --seed 42 \
    --use_peft True \
    --peft_config_path ${PEFT_CONFIG_FOLDER} 
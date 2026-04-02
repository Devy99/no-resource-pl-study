from transformers import AutoTokenizer, AutoModelForCausalLM, TrainingArguments, Trainer, DataCollatorForLanguageModeling
from peft import LoraConfig, get_peft_model
from datasets import Dataset

import os, torch, argparse, pandas as pd


def get_argparser() -> argparse.ArgumentParser:
    """
    Get the configured argument parser
    """

    parser = argparse.ArgumentParser(description='optional arguments')
    parser.add_argument('--max_model_length', '-l',
                        metavar='INT',
                        dest='max_length',
                        required=False,
                        type=int,
                        default=2048,
                        help='Maximum length of the model (default: 2048)')
    parser.add_argument('--output_dir', '-o',
                        metavar='PATH',
                        dest='out_dir',
                        required=False,
                        type=str,
                        default='output',
                        help='Name of the directory where to save the model')

    required = parser.add_argument_group('required arguments')
    required.add_argument('--model_name', '-m',
                        metavar='NAME',
                        dest='model_name',
                        required=True,
                        type=str,
                        help='Name of the model to use for training (e.g., Qwen/Qwen2.5-Coder-7B)')
    required.add_argument('--training_data', '-t',
                        metavar='PATH',
                        dest='training_data',
                        required=True,
                        type=str,
                        help='Path to the training data file')
    required.add_argument('--documentation_path', '-d',
                        metavar='PATH',
                        dest='doc_path',
                        required=True,
                        type=str,
                        help='Path to the documentation directory')
    
    return parser


def chunk_and_tokenize_batch(batch, tokenizer, max_length):
    bos = [tokenizer.bos_token_id] if tokenizer.bos_token_id is not None else []
    eos = [tokenizer.eos_token_id] if tokenizer.eos_token_id is not None else []
    chunk_size = max_length - len(bos) - len(eos)

    input_ids = list()
    for text in batch["content"]:
        tokens = tokenizer.encode(text, add_special_tokens=False)
        for i in range(0, len(tokens), chunk_size):
            chunk = tokens[i:i+chunk_size]
            chunk = bos + chunk + eos
            if len(chunk) < max_length:
                chunk += [tokenizer.pad_token_id] * (max_length - len(chunk))
            input_ids.append(chunk)

    return {"input_ids": input_ids, "labels": input_ids}

if __name__ == '__main__':  
    parser = get_argparser()
    args = parser.parse_args()

    # Print all the arguments
    print("=" * 40)
    print("Arguments:")
    for arg in vars(args):
        print(f"{arg}: {getattr(args, arg)}")
    print("=" * 40)

    model_name = args.model_name
    max_length = args.max_length

    model = AutoModelForCausalLM.from_pretrained(model_name, trust_remote_code=True, torch_dtype=torch.bfloat16)
    tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
    tokenizer.model_max_length = max_length

    if torch.distributed.is_initialized():
        torch.distributed._set_static_graph()
    
    training_instances = list()
    training_code_df = pd.read_json(args.training_data, lines=True, orient="records", encoding="utf-8")
    training_instances.extend(training_code_df["code"].tolist())

    for root, _, files in os.walk(args.doc_path):
        for file in files:
            if file.endswith(".md"):
                file_path = os.path.join(root, file)
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    training_instances.append(content)

    dataset = Dataset.from_list([{"content": x} for x in training_instances]) 

    print(f"Dataset size: {len(dataset)}")
    print("First entry:\n", dataset[0])
    print("Last entry:\n", dataset[-1])

    tokenized_dataset = dataset.map(
        lambda batch: chunk_and_tokenize_batch(batch, tokenizer, max_length),
        batched=True,
        remove_columns=dataset.column_names,
        num_proc=32
    )

    print(f"Tokenized dataset size: {len(tokenized_dataset)}")
    lora_config = LoraConfig(
        task_type="CAUSAL_LM",
        r=16,
        lora_alpha=32,
        lora_dropout=0.05,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]
    )

    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()

    training_args = TrainingArguments(
        output_dir=args.out_dir,
        per_device_train_batch_size=1,
        num_train_epochs=5,
        save_strategy="epoch",
        do_train=True,
        bf16=True,
        logging_steps=10,
        gradient_accumulation_steps=4,
        save_total_limit=100,
        ddp_find_unused_parameters=False,
        fp16=False,
        report_to="none"
    )

    data_collator = DataCollatorForLanguageModeling(
        tokenizer=tokenizer,
        mlm=False
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized_dataset,
        tokenizer=tokenizer,
        data_collator=data_collator
    )

    trainer.train()
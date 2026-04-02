#!/bin/bash

GLEAM_REPOSITORIES_PATH="./repos/gleam.txt"

gleam_repos=()
while IFS= read -r line || [[ -n "$line" ]]
do
    gleam_repos+=("$line")
done < "$GLEAM_REPOSITORIES_PATH"

mkdir ./repos_clone_dir
mkdir ./data_gleam

echo ========================= MINE GLEAM REPOSITORIES ==============================
START_IDX=$((($1 - 1)* 100))
END_IDX=$(($START_IDX + 99))

for ((i=START_IDX; i<=END_IDX; i++))
do
    python3 -u ./collect_data.py \
            --repository ${gleam_repos[$i]} \
            --language gleam \
            --output_dir data_gleam
done
echo =====================================================================
#!/bin/bash

MOONBIT_REPOSITORIES_PATH="./repos/moonbit.txt"

moonbit_repos=()
while IFS= read -r line || [[ -n "$line" ]]
do
    moonbit_repos+=("$line")
done < "$MOONBIT_REPOSITORIES_PATH"

mkdir ./repos_clone_dir
mkdir ./data_moonbit

echo ========================= MINE MOONBIT REPOSITORIES ==============================
START_IDX=$((($1 - 1)* 100))
END_IDX=$(($START_IDX + 99))

for ((i=START_IDX; i<=END_IDX; i++))
do
    python3 -u ./collect_data.py \
            --repository ${moonbit_repos[$i]} \
            --language moonbit \
            --output_dir data_moonbit
done
echo =====================================================================
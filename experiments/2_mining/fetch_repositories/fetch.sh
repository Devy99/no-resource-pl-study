#!/bin/bash

GITHUB_TOKEN="<TOKEN>"

echo "Fetching Gleam repositories from GitHub..."
python3 -u fetch_github.py \
    --token "$GITHUB_TOKEN" \
    --language "Gleam" \
    --fetch_last_years 5 

echo "Fetching MoonBit repositories from GitHub..."
python3 -u fetch_github.py \
    --token "$GITHUB_TOKEN" \
    --language "MoonBit" \
    --fetch_last_years 5 


echo "Cleaning up fetched repositories..."
python3 -u merge.py \
    --language "gleam" \
    --req_dir "out_requests" \
    --output_directory "repositories" \

python3 -u merge.py \
    --language "moonbit" \
    --req_dir "out_requests" \
    --output_directory "repositories" \

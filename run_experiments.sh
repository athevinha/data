#!/bin/bash

# Script to run closeness centrality experiments
# This script will help complete the lab requirements

echo "==================================="
echo "Lab 3: Closeness Centrality Analysis"
echo "==================================="
echo ""

# Get system information
echo "System Information:"
echo "-------------------"
sysctl -n machdep.cpu.brand_string
echo "CPU Cores: $(sysctl -n hw.ncpu)"
echo "Physical Cores: $(sysctl -n hw.physicalcpu)"
echo "RAM: $(sysctl -n hw.memsize | awk '{print $1/1024/1024/1024 " GB"}')"
echo ""

# Datasets
DATASETS=("facebook_combined.txt" "com-youtube.ungraph.txt")
RUNS=5

echo "==================================="
echo "Part 2: Serial Execution Evaluation"
echo "==================================="
echo ""

for dataset in "${DATASETS[@]}"; do
    if [ ! -f "$dataset" ]; then
        echo "Warning: $dataset not found, skipping..."
        continue
    fi
    
    echo "Dataset: $dataset"
    echo "-------------------"
    
    for i in $(seq 1 $RUNS); do
        echo "Run $i:"
        ./bigGraph "$dataset" 0 SCC 0
        echo ""
    done
    echo ""
done

echo "==================================="
echo "Part 3: Parallel Execution Evaluation"
echo "==================================="
echo ""

for dataset in "${DATASETS[@]}"; do
    if [ ! -f "$dataset" ]; then
        echo "Warning: $dataset not found, skipping..."
        continue
    fi
    
    echo "Dataset: $dataset"
    echo "-------------------"
    
    for i in $(seq 1 $RUNS); do
        echo "Run $i:"
        ./bigGraph "$dataset" 0 CC 0
        echo ""
    done
    echo ""
done

echo "==================================="
echo "Experiments completed!"
echo "==================================="

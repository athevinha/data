#!/bin/bash

# Script for Part 4: Testing with different thread counts
# This tests threadNum from 1 to 20

echo "==================================="
echo "Part 4: Thread Count Analysis"
echo "==================================="
echo ""

# Dataset to test (use the smaller one for faster testing)
DATASET="facebook_combined.txt"
RUNS=5

if [ ! -f "$DATASET" ]; then
    echo "Error: $DATASET not found!"
    exit 1
fi

echo "Dataset: $DATASET"
echo ""

# Create CSV file for results
OUTPUT_CSV="thread_analysis.csv"
echo "ThreadNum,ExecutionType,Run,Time" > "$OUTPUT_CSV"

# Test with different thread counts
for threads in 1 2 4 6 8 10 12 14 16 18 20; do
    echo "==================================="
    echo "Testing with $threads threads"
    echo "==================================="
    echo ""
    
    echo "Serial execution (baseline):"
    echo "----------------------------"
    for run in $(seq 1 $RUNS); do
        echo "Run $run:"
        output=$(./bigGraph "$DATASET" 0 SCC 0 $threads 2>&1)
        echo "$output"
        time=$(echo "$output" | grep "Serial Execution Time" | awk '{print $4}')
        if [ ! -z "$time" ]; then
            echo "$threads,Serial,$run,$time" >> "$OUTPUT_CSV"
        fi
        echo ""
    done
    
    echo "Parallel execution:"
    echo "-------------------"
    for run in $(seq 1 $RUNS); do
        echo "Run $run:"
        output=$(./bigGraph "$DATASET" 0 CC 0 $threads 2>&1)
        echo "$output"
        time=$(echo "$output" | grep "Parallel Execution Time" | awk '{print $4}')
        if [ ! -z "$time" ]; then
            echo "$threads,Parallel,$run,$time" >> "$OUTPUT_CSV"
        fi
        echo ""
    done
    echo ""
done

echo "==================================="
echo "Analysis completed!"
echo "Results saved to: $OUTPUT_CSV"
echo "==================================="

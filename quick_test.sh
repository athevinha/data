#!/bin/bash

# Quick test script to demonstrate the program
echo "==================================="
echo "Quick Test - Lab 3 Setup"
echo "==================================="
echo ""

# System info
echo "System Information:"
echo "-------------------"
echo "CPU: $(sysctl -n machdep.cpu.brand_string)"
echo "CPU Cores: $(sysctl -n hw.ncpu)"
echo "Physical Cores: $(sysctl -n hw.physicalcpu)"
echo ""

# Test compilation
echo "Checking compilation..."
if [ -f bigGraph ]; then
    echo "✓ bigGraph executable found"
else
    echo "✗ bigGraph not found!"
    exit 1
fi
echo ""

# Test with facebook dataset
if [ -f facebook_combined.txt ]; then
    echo "Testing with facebook_combined.txt..."
    echo ""
    
    echo "1. Serial execution:"
    ./bigGraph facebook_combined.txt 0 SCC 0
    echo ""
    
    echo "2. Parallel execution (1 thread):"
    ./bigGraph facebook_combined.txt 0 CC 0 1
    echo ""
    
    echo "3. Parallel execution (4 threads):"
    ./bigGraph facebook_combined.txt 0 CC 0 4
    echo ""
    
    echo "4. Parallel execution (8 threads):"
    ./bigGraph facebook_combined.txt 0 CC 0 8
    echo ""
else
    echo "✗ facebook_combined.txt not found!"
fi

echo "==================================="
echo "Quick test completed!"
echo "==================================="
echo ""
echo "Next steps:"
echo "1. Run ./run_experiments.sh for full experiments (Parts 2 & 3)"
echo "2. Run ./run_thread_analysis.sh for thread analysis (Part 4)"
echo "3. Run python3 analyze_results.py to analyze and visualize"
echo ""
echo "See LAB_INSTRUCTIONS.md for detailed guide"

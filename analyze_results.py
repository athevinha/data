#!/usr/bin/env python3
"""
Lab 3 Analysis Script
This script analyzes the timing results and generates reports with visualizations
"""

import csv
import statistics
import matplotlib.pyplot as plt
import sys
import os

def read_csv_data(filename):
    """Read timing data from CSV file"""
    data = {}
    
    if not os.path.exists(filename):
        print(f"Error: {filename} not found!")
        return None
    
    with open(filename, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            thread_num = int(row['ThreadNum'])
            exec_type = row['ExecutionType']
            time = float(row['Time'])
            
            key = (thread_num, exec_type)
            if key not in data:
                data[key] = []
            data[key].append(time)
    
    return data

def calculate_statistics(times):
    """Calculate mean, min, max, std dev"""
    if not times:
        return None
    
    return {
        'mean': statistics.mean(times),
        'min': min(times),
        'max': max(times),
        'stdev': statistics.stdev(times) if len(times) > 1 else 0,
        'count': len(times)
    }

def analyze_data(data):
    """Analyze timing data and calculate speedups"""
    results = {}
    thread_nums = sorted(set([k[0] for k in data.keys()]))
    
    for thread_num in thread_nums:
        serial_key = (thread_num, 'Serial')
        parallel_key = (thread_num, 'Parallel')
        
        serial_stats = None
        parallel_stats = None
        
        if serial_key in data:
            serial_stats = calculate_statistics(data[serial_key])
        
        if parallel_key in data:
            parallel_stats = calculate_statistics(data[parallel_key])
        
        speedup = None
        if serial_stats and parallel_stats:
            speedup = serial_stats['mean'] / parallel_stats['mean']
        
        results[thread_num] = {
            'serial': serial_stats,
            'parallel': parallel_stats,
            'speedup': speedup
        }
    
    return results

def print_report(results):
    """Print analysis report"""
    print("\n" + "="*80)
    print("TIMING ANALYSIS REPORT")
    print("="*80 + "\n")
    
    print(f"{'Threads':<10} {'Serial (s)':<15} {'Parallel (s)':<15} {'Speedup':<10}")
    print("-" * 80)
    
    for thread_num in sorted(results.keys()):
        r = results[thread_num]
        
        serial_time = f"{r['serial']['mean']:.6f}" if r['serial'] else "N/A"
        parallel_time = f"{r['parallel']['mean']:.6f}" if r['parallel'] else "N/A"
        speedup = f"{r['speedup']:.2f}x" if r['speedup'] else "N/A"
        
        print(f"{thread_num:<10} {serial_time:<15} {parallel_time:<15} {speedup:<10}")
    
    print("\n" + "="*80)
    print("DETAILED STATISTICS")
    print("="*80 + "\n")
    
    for thread_num in sorted(results.keys()):
        r = results[thread_num]
        print(f"\nThread Count: {thread_num}")
        print("-" * 40)
        
        if r['serial']:
            s = r['serial']
            print(f"  Serial:")
            print(f"    Mean:   {s['mean']:.6f} s")
            print(f"    Min:    {s['min']:.6f} s")
            print(f"    Max:    {s['max']:.6f} s")
            print(f"    StdDev: {s['stdev']:.6f} s")
            print(f"    Runs:   {s['count']}")
        
        if r['parallel']:
            p = r['parallel']
            print(f"  Parallel:")
            print(f"    Mean:   {p['mean']:.6f} s")
            print(f"    Min:    {p['min']:.6f} s")
            print(f"    Max:    {p['max']:.6f} s")
            print(f"    StdDev: {p['stdev']:.6f} s")
            print(f"    Runs:   {p['count']}")
        
        if r['speedup']:
            print(f"  Speedup: {r['speedup']:.2f}x")

def plot_results(results, output_file='timing_analysis.png'):
    """Generate visualization plots"""
    thread_nums = sorted(results.keys())
    serial_times = [results[t]['serial']['mean'] if results[t]['serial'] else None for t in thread_nums]
    parallel_times = [results[t]['parallel']['mean'] if results[t]['parallel'] else None for t in thread_nums]
    speedups = [results[t]['speedup'] if results[t]['speedup'] else None for t in thread_nums]
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    
    # Plot 1: Execution Time vs Thread Count
    ax1.plot(thread_nums, serial_times, 'o-', label='Serial', linewidth=2, markersize=8)
    ax1.plot(thread_nums, parallel_times, 's-', label='Parallel', linewidth=2, markersize=8)
    ax1.set_xlabel('Number of Threads', fontsize=12)
    ax1.set_ylabel('Execution Time (seconds)', fontsize=12)
    ax1.set_title('Execution Time vs Thread Count', fontsize=14, fontweight='bold')
    ax1.legend(fontsize=10)
    ax1.grid(True, alpha=0.3)
    ax1.set_xticks(thread_nums)
    
    # Plot 2: Speedup vs Thread Count
    ax2.plot(thread_nums, speedups, 'o-', color='green', linewidth=2, markersize=8, label='Actual Speedup')
    ax2.plot(thread_nums, thread_nums, '--', color='gray', linewidth=1, label='Ideal Speedup (linear)')
    ax2.set_xlabel('Number of Threads', fontsize=12)
    ax2.set_ylabel('Speedup', fontsize=12)
    ax2.set_title('Speedup vs Thread Count', fontsize=14, fontweight='bold')
    ax2.legend(fontsize=10)
    ax2.grid(True, alpha=0.3)
    ax2.set_xticks(thread_nums)
    
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"\nPlot saved to: {output_file}")
    plt.show()

def main():
    csv_file = 'thread_analysis.csv'
    
    if len(sys.argv) > 1:
        csv_file = sys.argv[1]
    
    print(f"Reading data from: {csv_file}")
    data = read_csv_data(csv_file)
    
    if not data:
        print("No data to analyze!")
        return
    
    results = analyze_data(data)
    print_report(results)
    
    try:
        plot_results(results)
    except Exception as e:
        print(f"\nWarning: Could not generate plots: {e}")
        print("Make sure matplotlib is installed: pip3 install matplotlib")

if __name__ == '__main__':
    main()

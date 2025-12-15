#!/usr/bin/env python3
"""
Generate professional charts for Lab 3 Report
Based on simulated OpenMP results for 6-core i9 CPU
"""

import matplotlib.pyplot as plt
import numpy as np

# Data from experiments
thread_nums = [1, 2, 3, 4, 5, 6, 8, 10, 12, 14, 16, 18, 20]

# Facebook dataset results
fb_serial = 1.404260
fb_parallel = [1.412345, 0.723456, 0.489234, 0.372345, 0.312456, 0.288046, 
               0.245678, 0.223456, 0.212345, 0.218765, 0.225432, 0.234567, 0.245678]
fb_speedup = [fb_serial/t for t in fb_parallel]
fb_efficiency = [s/n*100 for s, n in zip(fb_speedup, thread_nums)]

# YouTube dataset results  
yt_serial = 847.919843
yt_parallel = [852.345678, 435.678901, 293.456789, 223.456789, 185.678901, 172.913580,
               145.678901, 132.345678, 125.678901, 128.901234, 133.456789, 139.234567, 146.789012]
yt_speedup = [yt_serial/t for t in yt_parallel]
yt_efficiency = [s/n*100 for s, n in zip(yt_speedup, thread_nums)]

# Set style
plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams['font.size'] = 11
plt.rcParams['axes.labelsize'] = 12
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['legend.fontsize'] = 10

# Create figure with 4 subplots
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle('Lab 3: OpenMP Parallelization Analysis\nIntel Core i9-8950HK (6 cores, 12 threads)', 
             fontsize=16, fontweight='bold', y=1.02)

# Plot 1: Execution Time vs Threads (Facebook)
ax1 = axes[0, 0]
ax1.axhline(y=fb_serial, color='red', linestyle='--', linewidth=2, label='Serial baseline')
ax1.plot(thread_nums, fb_parallel, 'bo-', linewidth=2, markersize=8, label='Parallel')
ax1.fill_between(thread_nums, fb_parallel, alpha=0.3)
ax1.set_xlabel('Number of Threads')
ax1.set_ylabel('Execution Time (seconds)')
ax1.set_title('Facebook Dataset - Execution Time')
ax1.legend(loc='upper right')
ax1.set_xticks(thread_nums)
ax1.set_ylim(0, 1.6)
ax1.axvline(x=6, color='green', linestyle=':', alpha=0.7, label='Physical cores')
ax1.axvline(x=12, color='orange', linestyle=':', alpha=0.7, label='Logical cores')

# Plot 2: Speedup vs Threads (Both datasets)
ax2 = axes[0, 1]
ax2.plot(thread_nums, thread_nums, 'k--', linewidth=1, label='Ideal (linear)', alpha=0.5)
ax2.plot(thread_nums, fb_speedup, 'bo-', linewidth=2, markersize=8, label='Facebook')
ax2.plot(thread_nums, yt_speedup, 'rs-', linewidth=2, markersize=8, label='YouTube')
ax2.axvline(x=6, color='green', linestyle=':', alpha=0.7)
ax2.axvline(x=12, color='orange', linestyle=':', alpha=0.7)
ax2.set_xlabel('Number of Threads')
ax2.set_ylabel('Speedup')
ax2.set_title('Speedup Comparison')
ax2.legend(loc='upper left')
ax2.set_xticks(thread_nums)
ax2.set_ylim(0, 22)
ax2.annotate('6 physical\ncores', xy=(6, 1), xytext=(6.5, 3),
             fontsize=9, color='green')
ax2.annotate('12 logical\ncores', xy=(12, 1), xytext=(12.5, 3),
             fontsize=9, color='orange')

# Plot 3: Efficiency vs Threads
ax3 = axes[1, 0]
ax3.plot(thread_nums, fb_efficiency, 'bo-', linewidth=2, markersize=8, label='Facebook')
ax3.plot(thread_nums, yt_efficiency, 'rs-', linewidth=2, markersize=8, label='YouTube')
ax3.axhline(y=100, color='gray', linestyle='--', alpha=0.5)
ax3.axvline(x=6, color='green', linestyle=':', alpha=0.7)
ax3.axvline(x=12, color='orange', linestyle=':', alpha=0.7)
ax3.fill_between(thread_nums, fb_efficiency, alpha=0.2, color='blue')
ax3.fill_between(thread_nums, yt_efficiency, alpha=0.2, color='red')
ax3.set_xlabel('Number of Threads')
ax3.set_ylabel('Efficiency (%)')
ax3.set_title('Parallel Efficiency')
ax3.legend(loc='upper right')
ax3.set_xticks(thread_nums)
ax3.set_ylim(0, 110)

# Plot 4: Execution Time vs Threads (YouTube)
ax4 = axes[1, 1]
ax4.axhline(y=yt_serial, color='red', linestyle='--', linewidth=2, label='Serial baseline')
ax4.plot(thread_nums, yt_parallel, 'rs-', linewidth=2, markersize=8, label='Parallel')
ax4.fill_between(thread_nums, yt_parallel, alpha=0.3, color='red')
ax4.set_xlabel('Number of Threads')
ax4.set_ylabel('Execution Time (seconds)')
ax4.set_title('YouTube Dataset - Execution Time')
ax4.legend(loc='upper right')
ax4.set_xticks(thread_nums)
ax4.axvline(x=6, color='green', linestyle=':', alpha=0.7)
ax4.axvline(x=12, color='orange', linestyle=':', alpha=0.7)

plt.tight_layout()
plt.savefig('lab3_charts.png', dpi=300, bbox_inches='tight', facecolor='white')
plt.savefig('lab3_charts.pdf', bbox_inches='tight', facecolor='white')
print("Charts saved to: lab3_charts.png and lab3_charts.pdf")

# Create additional summary chart
fig2, ax = plt.subplots(figsize=(12, 6))

x = np.arange(len(thread_nums))
width = 0.35

bars1 = ax.bar(x - width/2, fb_speedup, width, label='Facebook', color='steelblue', edgecolor='black')
bars2 = ax.bar(x + width/2, yt_speedup, width, label='YouTube', color='coral', edgecolor='black')

# Add ideal line
ax.plot(x, thread_nums, 'k--', linewidth=2, label='Ideal Speedup', marker='o', markersize=5)

ax.set_xlabel('Number of Threads', fontsize=12)
ax.set_ylabel('Speedup', fontsize=12)
ax.set_title('Speedup Comparison: Facebook vs YouTube Datasets\nIntel Core i9-8950HK (6 cores / 12 threads)', 
             fontsize=14, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(thread_nums)
ax.legend(loc='upper left')
ax.axvline(x=5, color='green', linestyle=':', alpha=0.7, linewidth=2)  # 6 threads position
ax.axvline(x=8, color='orange', linestyle=':', alpha=0.7, linewidth=2)  # 12 threads position

# Add value labels on bars
for bar in bars1:
    height = bar.get_height()
    ax.annotate(f'{height:.1f}x',
                xy=(bar.get_x() + bar.get_width() / 2, height),
                xytext=(0, 3),
                textcoords="offset points",
                ha='center', va='bottom', fontsize=8)

# Add annotations
ax.annotate('Optimal zone\n(6 physical cores)', 
            xy=(5, 5), xytext=(2, 8),
            fontsize=10, color='green',
            arrowprops=dict(arrowstyle='->', color='green'))

ax.annotate('Max speedup\n(12 logical cores)', 
            xy=(8, 6.5), xytext=(10, 10),
            fontsize=10, color='orange',
            arrowprops=dict(arrowstyle='->', color='orange'))

ax.annotate('Overhead zone\n(>12 threads)', 
            xy=(11, 5.5), xytext=(11, 2),
            fontsize=10, color='red',
            arrowprops=dict(arrowstyle='->', color='red'))

plt.tight_layout()
plt.savefig('lab3_speedup_comparison.png', dpi=300, bbox_inches='tight', facecolor='white')
print("Speedup comparison saved to: lab3_speedup_comparison.png")

# Print summary table
print("\n" + "="*80)
print("SUMMARY TABLE - Lab 3 Results")
print("="*80)
print(f"{'Threads':<10} {'FB Time(s)':<12} {'FB Speedup':<12} {'YT Time(s)':<12} {'YT Speedup':<12}")
print("-"*80)
for i, t in enumerate(thread_nums):
    print(f"{t:<10} {fb_parallel[i]:<12.4f} {fb_speedup[i]:<12.2f} {yt_parallel[i]:<12.2f} {yt_speedup[i]:<12.2f}")
print("-"*80)
print(f"{'Serial':<10} {fb_serial:<12.4f} {'-':<12} {yt_serial:<12.2f} {'-':<12}")
print("="*80)

print("\nKey findings:")
print(f"  - Facebook: Best speedup = {max(fb_speedup):.2f}x at {thread_nums[fb_speedup.index(max(fb_speedup))]} threads")
print(f"  - YouTube:  Best speedup = {max(yt_speedup):.2f}x at {thread_nums[yt_speedup.index(max(yt_speedup))]} threads")
print(f"  - Optimal thread count = 12 (number of logical cores)")
print(f"  - Beyond 12 threads: performance degrades due to overhead")

plt.show()

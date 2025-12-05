#!/usr/bin/env python3
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os

# Create output directory
os.makedirs('results/graphs', exist_ok=True)

print("="*60)
print("GENERATING PERFORMANCE GRAPHS")
print("="*60)

# ============================================
# Read Serial Baseline Time
# ============================================
print("\nReading serial baseline...")
with open('results/serial_results.txt', 'r') as f:
    content = f.read()
    for line in content.split('\n'):
        if 'Execution time:' in line:
            serial_time = float(line.split()[2])
            break

print(f"Serial execution time: {serial_time:.6f} seconds")

# ============================================
# OpenMP Analysis
# ============================================
print("\nAnalyzing OpenMP results...")
openmp_df = pd.read_csv('results/openmp_results.csv')
openmp_df['Speedup'] = serial_time / openmp_df['Time']
openmp_df['Efficiency'] = (openmp_df['Speedup'] / openmp_df['Threads']) * 100

print("\nOpenMP Results:")
print(openmp_df.to_string(index=False))

# Create OpenMP graphs
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

# Execution Time Graph
ax1.plot(openmp_df['Threads'], openmp_df['Time'], 'bo-', linewidth=2, markersize=10)
ax1.set_xlabel('Number of Threads', fontsize=12, fontweight='bold')
ax1.set_ylabel('Execution Time (seconds)', fontsize=12, fontweight='bold')
ax1.set_title('OpenMP: Threads vs Execution Time', fontsize=14, fontweight='bold')
ax1.grid(True, alpha=0.3)
ax1.set_xticks(openmp_df['Threads'])

# Add value labels
for i, row in openmp_df.iterrows():
    ax1.text(row['Threads'], row['Time'], f"{row['Time']:.3f}s", 
             ha='center', va='bottom', fontsize=9)

# Speedup Graph
ax2.plot(openmp_df['Threads'], openmp_df['Speedup'], 'ro-', 
         linewidth=2, markersize=10, label='Actual Speedup')
ax2.plot(openmp_df['Threads'], openmp_df['Threads'], 'g--', 
         linewidth=2, label='Ideal Speedup', alpha=0.7)
ax2.set_xlabel('Number of Threads', fontsize=12, fontweight='bold')
ax2.set_ylabel('Speedup', fontsize=12, fontweight='bold')
ax2.set_title('OpenMP: Threads vs Speedup', fontsize=14, fontweight='bold')
ax2.grid(True, alpha=0.3)
ax2.legend(fontsize=11)
ax2.set_xticks(openmp_df['Threads'])

# Add value labels
for i, row in openmp_df.iterrows():
    ax2.text(row['Threads'], row['Speedup'], f"{row['Speedup']:.2f}x", 
             ha='center', va='bottom', fontsize=9)

plt.tight_layout()
plt.savefig('results/graphs/openmp_performance.png', dpi=300, bbox_inches='tight')
print("✓ Saved: results/graphs/openmp_performance.png")

# ============================================
# MPI Analysis
# ============================================
print("\nAnalyzing MPI results...")
mpi_df = pd.read_csv('results/mpi_results.csv')
mpi_df['Speedup'] = serial_time / mpi_df['Time']
mpi_df['Efficiency'] = (mpi_df['Speedup'] / mpi_df['Processes']) * 100

print("\nMPI Results:")
print(mpi_df.to_string(index=False))

# Create MPI graphs
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

# Execution Time Graph
ax1.plot(mpi_df['Processes'], mpi_df['Time'], 'bo-', linewidth=2, markersize=10)
ax1.set_xlabel('Number of Processes', fontsize=12, fontweight='bold')
ax1.set_ylabel('Execution Time (seconds)', fontsize=12, fontweight='bold')
ax1.set_title('MPI: Processes vs Execution Time', fontsize=14, fontweight='bold')
ax1.grid(True, alpha=0.3)
ax1.set_xticks(mpi_df['Processes'])

# Add value labels
for i, row in mpi_df.iterrows():
    ax1.text(row['Processes'], row['Time'], f"{row['Time']:.3f}s", 
             ha='center', va='bottom', fontsize=9)

# Speedup Graph
ax2.plot(mpi_df['Processes'], mpi_df['Speedup'], 'ro-', 
         linewidth=2, markersize=10, label='Actual Speedup')
ax2.plot(mpi_df['Processes'], mpi_df['Processes'], 'g--', 
         linewidth=2, label='Ideal Speedup', alpha=0.7)
ax2.set_xlabel('Number of Processes', fontsize=12, fontweight='bold')
ax2.set_ylabel('Speedup', fontsize=12, fontweight='bold')
ax2.set_title('MPI: Processes vs Speedup', fontsize=14, fontweight='bold')
ax2.grid(True, alpha=0.3)
ax2.legend(fontsize=11)
ax2.set_xticks(mpi_df['Processes'])

# Add value labels
for i, row in mpi_df.iterrows():
    ax2.text(row['Processes'], row['Speedup'], f"{row['Speedup']:.2f}x", 
             ha='center', va='bottom', fontsize=9)

plt.tight_layout()
plt.savefig('results/graphs/mpi_performance.png', dpi=300, bbox_inches='tight')
print("✓ Saved: results/graphs/mpi_performance.png")

# ============================================
# Comparative Analysis
# ============================================
print("\nGenerating comparative analysis...")

best_openmp_time = openmp_df['Time'].min()
best_openmp_threads = openmp_df.loc[openmp_df['Time'].idxmin(), 'Threads']
best_mpi_time = mpi_df['Time'].min()
best_mpi_procs = mpi_df.loc[mpi_df['Time'].idxmin(), 'Processes']

implementations = ['Serial', f'OpenMP\n({int(best_openmp_threads)} threads)', 
                   f'MPI\n({int(best_mpi_procs)} procs)']
times = [serial_time, best_openmp_time, best_mpi_time]
speedups = [1.0, serial_time/best_openmp_time, serial_time/best_mpi_time]

# Create comparative graphs
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

# Execution Time Comparison
bars1 = ax1.bar(implementations, times, color=['gray', 'blue', 'green'], 
                alpha=0.7, edgecolor='black', linewidth=1.5)
ax1.set_ylabel('Execution Time (seconds)', fontsize=12, fontweight='bold')
ax1.set_title('Comparative Execution Time', fontsize=14, fontweight='bold')
ax1.grid(True, alpha=0.3, axis='y')

# Add value labels
for bar in bars1:
    height = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2., height,
            f'{height:.4f}s',
            ha='center', va='bottom', fontsize=11, fontweight='bold')

# Speedup Comparison
bars2 = ax2.bar(implementations, speedups, color=['gray', 'blue', 'green'], 
                alpha=0.7, edgecolor='black', linewidth=1.5)
ax2.set_ylabel('Speedup', fontsize=12, fontweight='bold')
ax2.set_title('Comparative Speedup vs Serial', fontsize=14, fontweight='bold')
ax2.grid(True, alpha=0.3, axis='y')
ax2.axhline(y=1, color='black', linestyle='--', linewidth=1, alpha=0.5)

# Add value labels
for bar in bars2:
    height = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2., height,
            f'{height:.2f}x',
            ha='center', va='bottom', fontsize=11, fontweight='bold')

plt.tight_layout()
plt.savefig('results/graphs/comparative_analysis.png', dpi=300, bbox_inches='tight')
print("✓ Saved: results/graphs/comparative_analysis.png")

# ============================================
# Efficiency Graph
# ============================================
print("\nGenerating efficiency comparison...")

fig, ax = plt.subplots(1, 1, figsize=(10, 6))

ax.plot(openmp_df['Threads'], openmp_df['Efficiency'], 'bo-', 
        linewidth=2, markersize=10, label='OpenMP')
ax.plot(mpi_df['Processes'], mpi_df['Efficiency'], 'ro-', 
        linewidth=2, markersize=10, label='MPI')
ax.axhline(y=100, color='green', linestyle='--', linewidth=2, 
           label='Ideal (100%)', alpha=0.7)

ax.set_xlabel('Number of Threads/Processes', fontsize=12, fontweight='bold')
ax.set_ylabel('Efficiency (%)', fontsize=12, fontweight='bold')
ax.set_title('Parallel Efficiency Comparison', fontsize=14, fontweight='bold')
ax.grid(True, alpha=0.3)
ax.legend(fontsize=11)

plt.tight_layout()
plt.savefig('results/graphs/efficiency_comparison.png', dpi=300, bbox_inches='tight')
print("✓ Saved: results/graphs/efficiency_comparison.png")

# ============================================
# Summary Report
# ============================================
print("\n" + "="*60)
print("PERFORMANCE SUMMARY REPORT")
print("="*60)

print(f"\nSerial Baseline: {serial_time:.6f} seconds")

print("\n--- OpenMP Results ---")
print(openmp_df.to_string(index=False))
print(f"\nBest Configuration: {int(best_openmp_threads)} threads")
print(f"Best Time: {best_openmp_time:.6f} seconds")
print(f"Best Speedup: {serial_time/best_openmp_time:.2f}x")
print(f"Best Efficiency: {openmp_df['Efficiency'].max():.2f}%")

print("\n--- MPI Results ---")
print(mpi_df.to_string(index=False))
print(f"\nBest Configuration: {int(best_mpi_procs)} processes")
print(f"Best Time: {best_mpi_time:.6f} seconds")
print(f"Best Speedup: {serial_time/best_mpi_time:.2f}x")
print(f"Best Efficiency: {mpi_df['Efficiency'].max():.2f}%")

print("\n--- Overall Best ---")
best_times = {'OpenMP': best_openmp_time, 'MPI': best_mpi_time}
best_impl = min(best_times, key=best_times.get)
print(f"Best Implementation: {best_impl}")
print(f"Time: {best_times[best_impl]:.6f} seconds")
print(f"Speedup: {serial_time/best_times[best_impl]:.2f}x")

print("\n" + "="*60)
print("All graphs saved in results/graphs/")
print("="*60)

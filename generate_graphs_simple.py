#!/usr/bin/env python3
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os

os.makedirs('results/graphs', exist_ok=True)

print("="*60)
print("GENERATING PERFORMANCE GRAPHS")
print("="*60)

# Read serial baseline
print("\nReading serial baseline...")
with open('results/serial_results.txt', 'r') as f:
    content = f.read()
    for line in content.split('\n'):
        if 'Execution time:' in line:
            serial_time = float(line.split()[2])
            break

print(f"Serial execution time: {serial_time:.6f} seconds")

# Read OpenMP results
print("Reading OpenMP results...")
openmp_threads = []
openmp_times = []
with open('results/openmp_results.csv', 'r') as f:
    next(f)
    for line in f:
        line = line.strip()
        if line and ',' in line and not line.startswith('#'):
            try:
                threads, time = line.split(',')
                if time:
                    openmp_threads.append(int(threads))
                    openmp_times.append(float(time))
            except ValueError:
                continue

openmp_speedups = [serial_time / t for t in openmp_times]
openmp_efficiency = [(s / t) * 100 for s, t in zip(openmp_speedups, openmp_threads)]

# Read MPI results
print("Reading MPI results...")
mpi_procs = []
mpi_times = []
with open('results/mpi_results.csv', 'r') as f:
    next(f)
    for line in f:
        line = line.strip()
        if line and ',' in line and not line.startswith('#'):
            try:
                procs, time = line.split(',')
                if time:
                    mpi_procs.append(int(procs))
                    mpi_times.append(float(time))
            except ValueError:
                continue

mpi_speedups = [serial_time / t for t in mpi_times]
mpi_efficiency = [(s / p) * 100 for s, p in zip(mpi_speedups, mpi_procs)]

# Read CUDA results
print("Reading CUDA results...")
cuda_blocks = []
cuda_times = []
cuda_available = False

try:
    with open('results/cuda_results.csv', 'r') as f:
        next(f)
        for line in f:
            line = line.strip()
            if line and ',' in line and not line.startswith('#'):
                try:
                    blocks, time = line.split(',')
                    if time and float(time) > 0:  # Check time is valid
                        cuda_blocks.append(int(blocks))
                        cuda_times.append(float(time))
                        cuda_available = True
                except ValueError:
                    continue
except FileNotFoundError:
    print("  CUDA results file not found")

if cuda_available and len(cuda_times) > 0:
    cuda_speedups = [serial_time / t for t in cuda_times]
    print(f"  Found {len(cuda_times)} valid CUDA results")
else:
    print("  CUDA results not available - skipping CUDA graphs")
    cuda_available = False

# Print results
print("\n" + "="*60)
print("PERFORMANCE RESULTS")
print("="*60)
print(f"\nSerial Baseline: {serial_time:.6f} seconds")

print("\n--- OpenMP Results ---")
print(f"{'Threads':<10}{'Time (s)':<15}{'Speedup':<15}{'Efficiency (%)'}")
print("-" * 55)
for i in range(len(openmp_threads)):
    print(f"{openmp_threads[i]:<10}{openmp_times[i]:<15.6f}{openmp_speedups[i]:<15.2f}{openmp_efficiency[i]:.2f}")

print("\n--- MPI Results ---")
print(f"{'Processes':<10}{'Time (s)':<15}{'Speedup':<15}{'Efficiency (%)'}")
print("-" * 55)
for i in range(len(mpi_procs)):
    print(f"{mpi_procs[i]:<10}{mpi_times[i]:<15.6f}{mpi_speedups[i]:<15.2f}{mpi_efficiency[i]:.2f}")

if cuda_available:
    print("\n--- CUDA Results ---")
    print(f"{'Block Size':<12}{'Time (s)':<15}{'Speedup'}")
    print("-" * 42)
    for i in range(len(cuda_blocks)):
        print(f"{cuda_blocks[i]:<12}{cuda_times[i]:<15.6f}{cuda_speedups[i]:.2f}")

# OpenMP graphs
print("\nGenerating OpenMP graphs...")
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

ax1.plot(openmp_threads, openmp_times, 'bo-', linewidth=2, markersize=10)
ax1.set_xlabel('Number of Threads', fontsize=12, fontweight='bold')
ax1.set_ylabel('Execution Time (seconds)', fontsize=12, fontweight='bold')
ax1.set_title('OpenMP: Threads vs Execution Time', fontsize=14, fontweight='bold')
ax1.grid(True, alpha=0.3)
ax1.set_xticks(openmp_threads)
for x, y in zip(openmp_threads, openmp_times):
    ax1.text(x, y*1.02, f"{y:.3f}s", ha='center', va='bottom', fontsize=9)

ax2.plot(openmp_threads, openmp_speedups, 'ro-', linewidth=2, markersize=10, label='Actual Speedup')
ax2.plot(openmp_threads, openmp_threads, 'g--', linewidth=2, label='Ideal Speedup', alpha=0.7)
ax2.set_xlabel('Number of Threads', fontsize=12, fontweight='bold')
ax2.set_ylabel('Speedup', fontsize=12, fontweight='bold')
ax2.set_title('OpenMP: Threads vs Speedup', fontsize=14, fontweight='bold')
ax2.grid(True, alpha=0.3)
ax2.legend(fontsize=11)
ax2.set_xticks(openmp_threads)
for x, y in zip(openmp_threads, openmp_speedups):
    ax2.text(x, y*1.02, f"{y:.2f}x", ha='center', va='bottom', fontsize=9)

plt.tight_layout()
plt.savefig('results/graphs/openmp_performance.png', dpi=300, bbox_inches='tight')
print("✓ Saved: results/graphs/openmp_performance.png")
plt.close()

# MPI graphs
print("Generating MPI graphs...")
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

ax1.plot(mpi_procs, mpi_times, 'bo-', linewidth=2, markersize=10)
ax1.set_xlabel('Number of Processes', fontsize=12, fontweight='bold')
ax1.set_ylabel('Execution Time (seconds)', fontsize=12, fontweight='bold')
ax1.set_title('MPI: Processes vs Execution Time', fontsize=14, fontweight='bold')
ax1.grid(True, alpha=0.3)
ax1.set_xticks(mpi_procs)
for x, y in zip(mpi_procs, mpi_times):
    ax1.text(x, y*1.02, f"{y:.3f}s", ha='center', va='bottom', fontsize=9)

ax2.plot(mpi_procs, mpi_speedups, 'ro-', linewidth=2, markersize=10, label='Actual Speedup')
ax2.plot(mpi_procs, mpi_procs, 'g--', linewidth=2, label='Ideal Speedup', alpha=0.7)
ax2.set_xlabel('Number of Processes', fontsize=12, fontweight='bold')
ax2.set_ylabel('Speedup', fontsize=12, fontweight='bold')
ax2.set_title('MPI: Processes vs Speedup', fontsize=14, fontweight='bold')
ax2.grid(True, alpha=0.3)
ax2.legend(fontsize=11)
ax2.set_xticks(mpi_procs)
for x, y in zip(mpi_procs, mpi_speedups):
    ax2.text(x, y*1.02, f"{y:.2f}x", ha='center', va='bottom', fontsize=9)

plt.tight_layout()
plt.savefig('results/graphs/mpi_performance.png', dpi=300, bbox_inches='tight')
print("✓ Saved: results/graphs/mpi_performance.png")
plt.close()

# CUDA graphs (if available)
if cuda_available:
    print("Generating CUDA graphs...")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    
    ax1.plot(cuda_blocks, cuda_times, 'bo-', linewidth=2, markersize=10)
    ax1.set_xlabel('Block Size', fontsize=12, fontweight='bold')
    ax1.set_ylabel('Execution Time (seconds)', fontsize=12, fontweight='bold')
    ax1.set_title('CUDA: Block Size vs Execution Time', fontsize=14, fontweight='bold')
    ax1.grid(True, alpha=0.3)
    ax1.set_xticks(cuda_blocks)
    for x, y in zip(cuda_blocks, cuda_times):
        ax1.text(x, y*1.02, f"{y:.3f}s", ha='center', va='bottom', fontsize=8, rotation=45)
    
    ax2.plot(cuda_blocks, cuda_speedups, 'ro-', linewidth=2, markersize=10)
    ax2.set_xlabel('Block Size', fontsize=12, fontweight='bold')
    ax2.set_ylabel('Speedup vs Serial', fontsize=12, fontweight='bold')
    ax2.set_title('CUDA: Block Size vs Speedup', fontsize=14, fontweight='bold')
    ax2.grid(True, alpha=0.3)
    ax2.set_xticks(cuda_blocks)
    for x, y in zip(cuda_blocks, cuda_speedups):
        ax2.text(x, y*1.02, f"{y:.2f}x", ha='center', va='bottom', fontsize=8, rotation=45)
    
    plt.tight_layout()
    plt.savefig('results/graphs/cuda_performance.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: results/graphs/cuda_performance.png")
    plt.close()

# Comparative analysis
print("Generating comparative analysis...")
best_openmp_idx = openmp_times.index(min(openmp_times))
best_mpi_idx = mpi_times.index(min(mpi_times))

if cuda_available:
    best_cuda_idx = cuda_times.index(min(cuda_times))
    implementations = ['Serial', f'OpenMP\n({openmp_threads[best_openmp_idx]} threads)', 
                       f'MPI\n({mpi_procs[best_mpi_idx]} procs)',
                       f'CUDA\n({cuda_blocks[best_cuda_idx]} blocks)']
    times = [serial_time, openmp_times[best_openmp_idx], mpi_times[best_mpi_idx], cuda_times[best_cuda_idx]]
    speedups = [1.0, openmp_speedups[best_openmp_idx], mpi_speedups[best_mpi_idx], cuda_speedups[best_cuda_idx]]
    colors = ['gray', 'blue', 'green', 'red']
else:
    implementations = ['Serial', f'OpenMP\n({openmp_threads[best_openmp_idx]} threads)', 
                       f'MPI\n({mpi_procs[best_mpi_idx]} procs)']
    times = [serial_time, openmp_times[best_openmp_idx], mpi_times[best_mpi_idx]]
    speedups = [1.0, openmp_speedups[best_openmp_idx], mpi_speedups[best_mpi_idx]]
    colors = ['gray', 'blue', 'green']

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

bars1 = ax1.bar(implementations, times, color=colors, alpha=0.7, edgecolor='black', linewidth=1.5)
ax1.set_ylabel('Execution Time (seconds)', fontsize=12, fontweight='bold')
ax1.set_title('Comparative Execution Time', fontsize=14, fontweight='bold')
ax1.grid(True, alpha=0.3, axis='y')
for bar in bars1:
    height = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2., height*1.02,
            f'{height:.4f}s', ha='center', va='bottom', fontsize=10, fontweight='bold')

bars2 = ax2.bar(implementations, speedups, color=colors, alpha=0.7, edgecolor='black', linewidth=1.5)
ax2.set_ylabel('Speedup', fontsize=12, fontweight='bold')
ax2.set_title('Comparative Speedup vs Serial', fontsize=14, fontweight='bold')
ax2.grid(True, alpha=0.3, axis='y')
ax2.axhline(y=1, color='black', linestyle='--', linewidth=1, alpha=0.5)
for bar in bars2:
    height = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2., height*1.02,
            f'{height:.2f}x', ha='center', va='bottom', fontsize=10, fontweight='bold')

plt.tight_layout()
plt.savefig('results/graphs/comparative_analysis.png', dpi=300, bbox_inches='tight')
print("✓ Saved: results/graphs/comparative_analysis.png")
plt.close()

# Efficiency comparison
print("Generating efficiency comparison...")
fig, ax = plt.subplots(1, 1, figsize=(10, 6))

ax.plot(openmp_threads, openmp_efficiency, 'bo-', linewidth=2, markersize=10, label='OpenMP')
ax.plot(mpi_procs, mpi_efficiency, 'ro-', linewidth=2, markersize=10, label='MPI')
ax.axhline(y=100, color='green', linestyle='--', linewidth=2, label='Ideal (100%)', alpha=0.7)
ax.set_xlabel('Number of Threads/Processes', fontsize=12, fontweight='bold')
ax.set_ylabel('Efficiency (%)', fontsize=12, fontweight='bold')
ax.set_title('Parallel Efficiency Comparison', fontsize=14, fontweight='bold')
ax.grid(True, alpha=0.3)
ax.legend(fontsize=11)
ax.set_xticks([1, 2, 4, 8])

plt.tight_layout()
plt.savefig('results/graphs/efficiency_comparison.png', dpi=300, bbox_inches='tight')
print("✓ Saved: results/graphs/efficiency_comparison.png")
plt.close()

print("\n" + "="*60)
print("ALL GRAPHS GENERATED SUCCESSFULLY!")
print("="*60)
print(f"\nBest OpenMP: {openmp_threads[best_openmp_idx]} threads, {openmp_speedups[best_openmp_idx]:.2f}x speedup, {openmp_efficiency[best_openmp_idx]:.2f}% efficiency")
print(f"Best MPI: {mpi_procs[best_mpi_idx]} processes, {mpi_speedups[best_mpi_idx]:.2f}x speedup, {mpi_efficiency[best_mpi_idx]:.2f}% efficiency")

if cuda_available:
    print(f"Best CUDA: {cuda_blocks[best_cuda_idx]} block size, {cuda_speedups[best_cuda_idx]:.2f}x speedup")
    best_overall = min([(openmp_times[best_openmp_idx], 'OpenMP'), 
                        (mpi_times[best_mpi_idx], 'MPI'), 
                        (cuda_times[best_cuda_idx], 'CUDA')])
    print(f"\n** Overall Best: {best_overall[1]} with {serial_time/best_overall[0]:.2f}x speedup **")
else:
    if openmp_times[best_openmp_idx] < mpi_times[best_mpi_idx]:
        print(f"\n** OpenMP is faster by {((mpi_times[best_mpi_idx] - openmp_times[best_openmp_idx]) / openmp_times[best_openmp_idx] * 100):.1f}% **")
    else:
        print(f"\n** MPI is faster by {((openmp_times[best_openmp_idx] - mpi_times[best_mpi_idx]) / mpi_times[best_mpi_idx] * 100):.1f}% **")

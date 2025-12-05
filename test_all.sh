#!/bin/bash

mkdir -p results

N=10000000

echo "========================================"
echo "Starting Performance Tests"
echo "Array Size: $N (CPU), $N_CUDA (GPU)"
echo "========================================"

# Test Serial
echo ""
echo "Testing Serial Implementation..."
./src/serial/merge_sort_serial $N > results/serial_results.txt
cat results/serial_results.txt

# Test OpenMP (1, 2, 4, 8 threads)
echo ""
echo "========================================"
echo "Testing OpenMP Implementation"
echo "========================================"
echo "Threads,Time" > results/openmp_results.csv

for threads in 1 2 4 8; do
    echo ""
    echo "  Running with $threads threads..."
    output=$(./src/openmp/merge_sort_openmp $N $threads)
    echo "$output"
    
    time=$(echo "$output" | grep "Execution time:" | awk '{print $3}')
    echo "$threads,$time" >> results/openmp_results.csv
    echo "$output" > results/openmp_${threads}threads.txt
done

# Test MPI (1, 2, 4, 8 processes)
echo ""
echo "========================================"
echo "Testing MPI Implementation"
echo "========================================"
echo "Processes,Time" > results/mpi_results.csv

for procs in 1 2 4 8; do
    echo ""
    echo "  Running with $procs processes..."
    output=$(mpirun --oversubscribe -np $procs ./src/mpi/merge_sort_mpi $N 2>&1)
    echo "$output"
    
    time=$(echo "$output" | grep "Execution time:" | awk '{print $3}')
    echo "$procs,$time" >> results/mpi_results.csv
    echo "$output" > results/mpi_${procs}procs.txt
done

# Test CUDA (only working block sizes: 64, 128, 256)
echo ""
echo "========================================"
echo "Testing CUDA Implementation"
echo "========================================"

if [ -f "./src/cuda/merge_sort_cuda" ]; then
    echo "BlockSize,Time" > results/cuda_results.csv
    
    # Only use block sizes that work on your GPU
    for blocksize in 64 128 256; do
        echo ""
        echo "  Running with block size $blocksize..."
        output=$(./src/cuda/merge_sort_cuda $N $blocksize 2>&1)
        echo "$output"
        
        # Check if sorting was successful
        if echo "$output" | grep -q "successfully sorted"; then
            time=$(echo "$output" | grep "Execution time:" | awk '{print $3}')
            echo "$blocksize,$time" >> results/cuda_results.csv
            echo "$output" > results/cuda_${blocksize}blocksize.txt
        else
            echo "  Warning: Block size $blocksize failed, skipping..."
        fi
    done
else
    echo "CUDA executable not found. Skipping CUDA tests."
    echo "BlockSize,Time" > results/cuda_results.csv
    echo "# CUDA not available" >> results/cuda_results.csv
fi

echo ""
echo "========================================"
echo "All tests completed!"
echo "========================================"
echo ""
echo "OpenMP Results:"
cat results/openmp_results.csv
echo ""
echo "MPI Results:"
cat results/mpi_results.csv
echo ""
echo "CUDA Results:"
cat results/cuda_results.csv

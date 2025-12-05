#!/bin/bash

mkdir -p screenshots

echo "=== Taking Screenshots ===" | tee screenshots/test_log.txt

# OpenMP
echo ""
echo "Testing OpenMP..." | tee -a screenshots/test_log.txt
./src/openmp/merge_sort_openmp 5000000 1 | tee screenshots/openmp_1thread.txt
./src/openmp/merge_sort_openmp 5000000 2 | tee screenshots/openmp_2threads.txt
./src/openmp/merge_sort_openmp 5000000 4 | tee screenshots/openmp_4threads.txt
./src/openmp/merge_sort_openmp 5000000 8 | tee screenshots/openmp_8threads.txt

# MPI
echo ""
echo "Testing MPI..." | tee -a screenshots/test_log.txt
mpirun --oversubscribe -np 1 ./src/mpi/merge_sort_mpi 5000000 | tee screenshots/mpi_1proc.txt
mpirun --oversubscribe -np 2 ./src/mpi/merge_sort_mpi 5000000 | tee screenshots/mpi_2procs.txt
mpirun --oversubscribe -np 4 ./src/mpi/merge_sort_mpi 5000000 | tee screenshots/mpi_4procs.txt
mpirun --oversubscribe -np 8 ./src/mpi/merge_sort_mpi 5000000 | tee screenshots/mpi_8procs.txt

# CUDA (only working block sizes)
if [ -f "./src/cuda/merge_sort_cuda" ]; then
    echo ""
    echo "Testing CUDA..." | tee -a screenshots/test_log.txt
    ./src/cuda/merge_sort_cuda 4194304 64 | tee screenshots/cuda_64blocks.txt
    ./src/cuda/merge_sort_cuda 4194304 128 | tee screenshots/cuda_128blocks.txt
    ./src/cuda/merge_sort_cuda 4194304 256 | tee screenshots/cuda_256blocks.txt
else
    echo "CUDA executable not found - skipping CUDA screenshots" | tee -a screenshots/test_log.txt
fi

echo ""
echo "Screenshots captured!"

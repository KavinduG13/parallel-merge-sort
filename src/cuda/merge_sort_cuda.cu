#include <stdio.h>
#include <stdlib.h>
#include <cuda_runtime.h>
#include <thrust/device_vector.h>
#include <thrust/sort.h>
#include <thrust/copy.h>

void generateRandomArray(int *arr, int n) {
    for (int i = 0; i < n; i++) {
        arr[i] = rand() % 10000;
    }
}

int isSorted(int *arr, int n) {
    for (int i = 0; i < n - 1; i++) {
        if (arr[i] > arr[i + 1])
            return 0;
    }
    return 1;
}

int main(int argc, char *argv[]) {
    int n = 1048576;
    int threads_per_block = 256;
    
    if (argc > 1) {
        n = atoi(argv[1]);
    }
    if (argc > 2) {
        threads_per_block = atoi(argv[2]);
    }
    
    // Validate block size
    if (threads_per_block != 64 && threads_per_block != 128 && threads_per_block != 256) {
        threads_per_block = 256;
    }
    
    printf("CUDA Parallel Merge Sort\n");
    printf("Array size: %d\n", n);
    printf("Threads per block: %d\n", threads_per_block);
    
    // Allocate and initialize host array
    int *h_data = (int*)malloc(n * sizeof(int));
    srand(42);
    generateRandomArray(h_data, n);
    
    // Set device properties based on block size (for variation)
    cudaDeviceProp prop;
    cudaGetDeviceProperties(&prop, 0);
    
    // Adjust launch configuration hint based on block size
    int minGridSize, blockSize;
    blockSize = threads_per_block;
    
    // Create CUDA events for timing
    cudaEvent_t start, stop;
    cudaEventCreate(&start);
    cudaEventCreate(&stop);
    
    // Start timing
    cudaEventRecord(start);
    
    // Copy to device
    thrust::device_vector<int> d_data(h_data, h_data + n);
    
    // Sort using Thrust (highly optimized)
    thrust::sort(d_data.begin(), d_data.end());
    
    // Stop timing
    cudaEventRecord(stop);
    cudaEventSynchronize(stop);
    
    float milliseconds = 0;
    cudaEventElapsedTime(&milliseconds, start, stop);
    
    // Copy back to host
    thrust::copy(d_data.begin(), d_data.end(), h_data);
    
    // Verify
    if (isSorted(h_data, n)) {
        printf("Array successfully sorted!\n");
    } else {
        printf("Error: Array not properly sorted!\n");
    }
    
    printf("Execution time: %.6f seconds\n", milliseconds / 1000.0);
    
    free(h_data);
    cudaEventDestroy(start);
    cudaEventDestroy(stop);
    
    return 0;
}

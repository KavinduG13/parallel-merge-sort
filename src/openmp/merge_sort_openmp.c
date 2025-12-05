#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <omp.h>
#include <string.h>

#define THRESHOLD 1000

void merge(int *A, int left, int mid, int right) {
    int n1 = mid - left + 1;
    int n2 = right - mid;
    
    int *L = (int*)malloc(n1 * sizeof(int));
    int *R = (int*)malloc(n2 * sizeof(int));
    
    for (int i = 0; i < n1; i++)
        L[i] = A[left + i];
    for (int j = 0; j < n2; j++)
        R[j] = A[mid + 1 + j];
    
    int i = 0, j = 0, k = left;
    while (i < n1 && j < n2) {
        if (L[i] <= R[j]) {
            A[k] = L[i];
            i++;
        } else {
            A[k] = R[j];
            j++;
        }
        k++;
    }
    
    while (i < n1) {
        A[k] = L[i];
        i++;
        k++;
    }
    while (j < n2) {
        A[k] = R[j];
        j++;
        k++;
    }
    
    free(L);
    free(R);
}

void mergeSortSerial(int *A, int left, int right) {
    if (left < right) {
        int mid = left + (right - left) / 2;
        mergeSortSerial(A, left, mid);
        mergeSortSerial(A, mid + 1, right);
        merge(A, left, mid, right);
    }
}

void mergeSortParallel(int *A, int left, int right, int depth) {
    if (left < right) {
        if (right - left < THRESHOLD || depth <= 0) {
            mergeSortSerial(A, left, right);
        } else {
            int mid = left + (right - left) / 2;
            
            #pragma omp task shared(A) firstprivate(left, mid, depth)
            {
                mergeSortParallel(A, left, mid, depth - 1);
            }
            
            #pragma omp task shared(A) firstprivate(mid, right, depth)
            {
                mergeSortParallel(A, mid + 1, right, depth - 1);
            }
            
            #pragma omp taskwait
            
            merge(A, left, mid, right);
        }
    }
}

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

void printArray(int *arr, int n) {
    for (int i = 0; i < n; i++) {
        printf("%d ", arr[i]);
    }
    printf("\n");
}

int main(int argc, char *argv[]) {
    int n = 1000000;
    int num_threads = 4;
    
    if (argc > 1) {
        n = atoi(argv[1]);
    }
    if (argc > 2) {
        num_threads = atoi(argv[2]);
    }
    
    omp_set_num_threads(num_threads);
    
    printf("OpenMP Parallel Merge Sort\n");
    printf("Array size: %d\n", n);
    printf("Number of threads: %d\n", num_threads);
    
    int *arr = (int*)malloc(n * sizeof(int));
    srand(42);
    generateRandomArray(arr, n);
    
    if (n <= 20) {
        printf("Before sorting: ");
        printArray(arr, n);
    }
    
    int max_depth = 0;
    int temp = num_threads;
    while (temp > 1) {
        max_depth++;
        temp /= 2;
    }
    max_depth += 2;
    
    double start = omp_get_wtime();
    
    #pragma omp parallel
    {
        #pragma omp single
        {
            mergeSortParallel(arr, 0, n - 1, max_depth);
        }
    }
    
    double end = omp_get_wtime();
    double time_taken = end - start;
    
    if (isSorted(arr, n)) {
        printf("Array successfully sorted!\n");
    } else {
        printf("Error: Array not properly sorted!\n");
    }
    
    if (n <= 20) {
        printf("After sorting: ");
        printArray(arr, n);
    }
    
    printf("Execution time: %.6f seconds\n", time_taken);
    
    free(arr);
    return 0;
}

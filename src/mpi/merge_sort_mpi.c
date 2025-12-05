#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <mpi.h>
#include <string.h>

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

void mergeSort(int *A, int left, int right) {
    if (left < right) {
        int mid = left + (right - left) / 2;
        mergeSort(A, left, mid);
        mergeSort(A, mid + 1, right);
        merge(A, left, mid, right);
    }
}

int* mergeTwoSortedArrays(int *arr1, int n1, int *arr2, int n2) {
    int *result = (int*)malloc((n1 + n2) * sizeof(int));
    int i = 0, j = 0, k = 0;
    
    while (i < n1 && j < n2) {
        if (arr1[i] <= arr2[j]) {
            result[k++] = arr1[i++];
        } else {
            result[k++] = arr2[j++];
        }
    }
    
    while (i < n1) {
        result[k++] = arr1[i++];
    }
    while (j < n2) {
        result[k++] = arr2[j++];
    }
    
    return result;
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

int main(int argc, char *argv[]) {
    int rank, size;
    int n = 1000000;
    
    MPI_Init(&argc, &argv);
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);
    
    if (argc > 1) {
        n = atoi(argv[1]);
    }
    
    int *original_array = NULL;
    int local_n = n / size;
    int *local_array = (int*)malloc(local_n * sizeof(int));
    
    double start_time, end_time;
    
    if (rank == 0) {
        printf("MPI Parallel Merge Sort\n");
        printf("Array size: %d\n", n);
        printf("Number of processes: %d\n", size);
        
        original_array = (int*)malloc(n * sizeof(int));
        srand(42);
        generateRandomArray(original_array, n);
        
        start_time = MPI_Wtime();
    }
    
    MPI_Scatter(original_array, local_n, MPI_INT, 
                local_array, local_n, MPI_INT, 
                0, MPI_COMM_WORLD);
    
    mergeSort(local_array, 0, local_n - 1);
    
    int step = 1;
    while (step < size) {
        if (rank % (2 * step) == 0) {
            if (rank + step < size) {
                int recv_size = local_n;
                int *recv_buffer = (int*)malloc(recv_size * sizeof(int));
                
                MPI_Recv(recv_buffer, recv_size, MPI_INT, 
                        rank + step, 0, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
                
                int *merged = mergeTwoSortedArrays(local_array, local_n, 
                                                   recv_buffer, recv_size);
                free(local_array);
                free(recv_buffer);
                
                local_array = merged;
                local_n = local_n + recv_size;
            }
        } else {
            int dest = rank - step;
            MPI_Send(local_array, local_n, MPI_INT, dest, 0, MPI_COMM_WORLD);
            break;
        }
        step *= 2;
    }
    
    if (rank == 0) {
        end_time = MPI_Wtime();
        
        for (int i = 0; i < n; i++) {
            original_array[i] = local_array[i];
        }
        
        if (isSorted(original_array, n)) {
            printf("Array successfully sorted!\n");
        } else {
            printf("Error: Array not properly sorted!\n");
        }
        
        printf("Execution time: %.6f seconds\n", end_time - start_time);
        
        free(original_array);
    }
    
    free(local_array);
    MPI_Finalize();
    return 0;
}

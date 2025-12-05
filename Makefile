CC = gcc
MPICC = mpicc
NVCC = nvcc

CFLAGS = -O3 -Wall
OMPFLAGS = -fopenmp
MPIFLAGS = -O3
CUDAFLAGS = -O3

SRC_DIR = src
SERIAL_DIR = $(SRC_DIR)/serial
OPENMP_DIR = $(SRC_DIR)/openmp
MPI_DIR = $(SRC_DIR)/mpi
CUDA_DIR = $(SRC_DIR)/cuda

SERIAL_EXEC = $(SERIAL_DIR)/merge_sort_serial
OPENMP_EXEC = $(OPENMP_DIR)/merge_sort_openmp
MPI_EXEC = $(MPI_DIR)/merge_sort_mpi
CUDA_EXEC = $(CUDA_DIR)/merge_sort_cuda

.PHONY: all serial openmp mpi cuda clean

all: serial openmp mpi

serial: $(SERIAL_EXEC)

openmp: $(OPENMP_EXEC)

mpi: $(MPI_EXEC)

cuda: $(CUDA_EXEC)

$(SERIAL_EXEC): $(SERIAL_DIR)/merge_sort_serial.c
	$(CC) $(CFLAGS) -o $(SERIAL_EXEC) $(SERIAL_DIR)/merge_sort_serial.c

$(OPENMP_EXEC): $(OPENMP_DIR)/merge_sort_openmp.c
	$(CC) $(CFLAGS) $(OMPFLAGS) -o $(OPENMP_EXEC) $(OPENMP_DIR)/merge_sort_openmp.c

$(MPI_EXEC): $(MPI_DIR)/merge_sort_mpi.c
	$(MPICC) $(MPIFLAGS) -o $(MPI_EXEC) $(MPI_DIR)/merge_sort_mpi.c

$(CUDA_EXEC): $(CUDA_DIR)/merge_sort_cuda.cu
	$(NVCC) $(CUDAFLAGS) -o $(CUDA_EXEC) $(CUDA_DIR)/merge_sort_cuda.cu

clean:
	rm -f $(SERIAL_EXEC) $(OPENMP_EXEC) $(MPI_EXEC) $(CUDA_EXEC)
	rm -f results/*.txt results/*.csv

run-serial:
	$(SERIAL_EXEC) 1000000

run-openmp:
	$(OPENMP_EXEC) 1000000 4

run-mpi:
	mpirun -np 4 $(MPI_EXEC) 1000000

run-cuda:
	$(CUDA_EXEC) 1048576 256

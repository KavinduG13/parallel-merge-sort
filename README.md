# Parallel Merge Sort

This project implements merge sort in multiple parallel programming models: Serial, OpenMP, MPI, and CUDA.

## Prerequisites

### For Windows with WSL Ubuntu

1. **Install WSL 2 with Ubuntu**
   ```powershell
   wsl --install -d Ubuntu
   ```

2. **Update Ubuntu packages**
   ```bash
   sudo apt update
   sudo apt upgrade -y
   ```

3. **Install required build tools**
   ```bash
   sudo apt install -y build-essential gcc g++ make
   ```

4. **Install OpenMP development libraries**
   ```bash
   sudo apt install -y libomp-dev
   ```

5. **Install MPI (OpenMPI or MPICH)**
   ```bash
   # Option A: OpenMPI
   sudo apt install -y openmpi-bin libopenmpi-dev
   
   # Option B: MPICH
   sudo apt install -y mpich libmpich-dev
   ```

6. **Install CUDA (Optional, for GPU acceleration)**
   ```bash
   # Visit https://developer.nvidia.com/cuda-downloads for latest instructions
   # Or use WSL-specific CUDA installation
   sudo apt install -y nvidia-cuda-toolkit
   ```

## Building the Project

Navigate to the project directory and use the Makefile to build:

```bash
cd /mnt/f/SLIITComputerScience/Y3S1/PC/Assignment3/Parallel\ Merge\ Sort

# Build all implementations (serial, OpenMP, MPI)
make all

# Build individual implementations
make serial    # Serial version
make openmp    # OpenMP version
make mpi       # MPI version
make cuda      # CUDA version (requires NVIDIA GPU)
```

## Running the Project

### Serial Version
```bash
make run-serial
# Or manually:
./src/serial/merge_sort_serial 1000000
```

### OpenMP Version (Multi-threaded)
```bash
make run-openmp
# Or manually with 4 threads:
./src/openmp/merge_sort_openmp 1000000 4

# Or with different thread counts:
OMP_NUM_THREADS=8 ./src/openmp/merge_sort_openmp 1000000
```

### MPI Version (Distributed Memory)
```bash
make run-mpi
# Or manually with 4 processes:
mpirun -np 4 ./src/mpi/merge_sort_mpi 1000000

# With different process counts:
mpirun -np 8 ./src/mpi/merge_sort_mpi 1000000
```

### CUDA Version (GPU)
```bash
make run-cuda
# Or manually:
./src/cuda/merge_sort_cuda 1048576 256
```

## Complete Workflow

```bash
# 1. Build all versions
make all

# 2. Run all implementations
make run-serial
make run-openmp
make run-mpi
make run-cuda

# 3. Clean build artifacts
make clean
```

## Project Structure

```
├── src/
│   ├── serial/          # Serial implementation
│   ├── openmp/          # OpenMP (shared-memory parallel)
│   ├── mpi/             # MPI (distributed-memory parallel)
│   └── cuda/            # CUDA (GPU acceleration)
├── results/             # Performance results and graphs
├── data/                # Input data files
└── Makefile             # Build configuration
```

## Command Line Arguments

- **Serial**: `./src/serial/merge_sort_serial <size>`
- **OpenMP**: `./src/openmp/merge_sort_openmp <size> [threads]`
- **MPI**: `mpirun -np <procs> ./src/mpi/merge_sort_mpi <size>`
- **CUDA**: `./src/cuda/merge_sort_cuda <size> <block_size>`

Example:
```bash
./src/serial/merge_sort_serial 10000000     # Sort 10 million elements
./src/openmp/merge_sort_openmp 10000000 8   # With 8 threads
mpirun -np 16 ./src/mpi/merge_sort_mpi 10000000  # With 16 MPI processes
./src/cuda/merge_sort_cuda 16777216 512    # GPU with 512 block size
```

## Performance Analysis

Results are typically saved to the `results/` directory with CSV files for each implementation:
- `serial_results.txt`
- `openmp_results.csv`
- `mpi_results.csv`
- `cuda_results.csv`

## Troubleshooting

### Make command not found
If using Windows PowerShell directly, use WSL:
```powershell
wsl make all
wsl make run-serial
```

### MPI not found
Ensure MPI is installed:
```bash
which mpirun
mpicc --version
```

### CUDA not available
CUDA on WSL requires an NVIDIA GPU. Check availability:
```bash
nvidia-smi
```

### Permission denied errors
Make executables have execute permissions:
```bash
chmod +x src/serial/merge_sort_serial
chmod +x src/openmp/merge_sort_openmp
chmod +x src/mpi/merge_sort_mpi
chmod +x src/cuda/merge_sort_cuda
```

## Notes

- The serial version serves as a baseline for performance comparison
- OpenMP is best for shared-memory systems (single machine, multi-core)
- MPI is designed for distributed-memory systems (multiple machines/clusters)
- CUDA provides GPU acceleration for suitable workloads
- Array sizes should be powers of 2 for optimal performance with some implementations

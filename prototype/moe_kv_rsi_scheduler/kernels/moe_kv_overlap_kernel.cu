// Reference CUDA Persistent Kernel Skeleton for Concurrent MoE + KV Cache Overlap
// Illustrates EVOLVE-BLOCK mutation boundaries & PTX concurrency invariants
// described in Section 4.9 of the RSI Academic Survey (2026).

#include <cuda_runtime.h>
#include <stdint.h>

// Privileged helper declarations (outside EVOLVE-BLOCK; immutable by RSI mutations)
__device__ __forceinline__ void cp_async_copy_tile(void* smem_dst, const void* gmem_src, int bytes);
__device__ __forceinline__ void cp_async_commit_group();
__device__ __forceinline__ void cp_async_wait_group(int n);
__device__ __forceinline__ void ring_ibgda_doorbell(volatile uint64_t* doorbell_ptr, uint64_t ticket);

struct MoEKVKernelParams {
    const float* __restrict__ hidden_states;
    float* __restrict__ expert_out;
    volatile uint64_t* ibgda_doorbell;
    int num_tokens;
    int hidden_dim;
    int kv_slice_kb;
    int pipeline_stages;
};

// Persistent Warp-Specialized Kernel launched on isolated CUDA Green Contexts:
//   - Warp Group 0 (Producer): async HBM -> SMEM prefetch via cp.async
//   - Warp Group 1 (Consumer): MoE matmul + NVLink/IBGDA dispatch
extern "C" __global__ __launch_bounds__(256, 2)
void moe_kv_overlap_persistent_kernel(const MoEKVKernelParams params) {
    extern __shared__ float smem_buf[];
    const int tid = threadIdx.x;
    const int warp_id = tid >> 5;

    // EVOLVE-BLOCK-START
    const int stages = params.pipeline_stages;
    const int tile_bytes = 4096;

    // Producer warp prefetches double/triple-buffered tiles asynchronously
    if (warp_id < 2) {
        for (int s = 0; s < stages; ++s) {
            cp_async_copy_tile(
                smem_buf + s * (tile_bytes / sizeof(float)),
                params.hidden_states + s * (tile_bytes / sizeof(float)),
                tile_bytes
            );
            cp_async_commit_group();
        }
    }

    // Mandatory synchronization barrier before consumer reads SMEM
    cp_async_wait_group(0);
    __syncthreads();

    // Consumer warps execute MoE token combine and publish via NVLink/IBGDA
    if (warp_id >= 2 && tid < params.hidden_dim) {
        float acc = smem_buf[tid];
        params.expert_out[tid] = acc;
    }
    __syncthreads();

    // PTX-001 Invariant: System-scope memory fence MUST precede IBGDA doorbell write
    // so remote NIC / peer NVLink GPUs observe payload prior to doorbell trigger.
    if (tid == 0) {
        __threadfence_system();
        ring_ibgda_doorbell(params.ibgda_doorbell, static_cast<uint64_t>(params.num_tokens));
    }
    // EVOLVE-BLOCK-END
}

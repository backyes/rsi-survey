---------------------------- MODULE moe_kv_protocol ----------------------------
(*
  Formal Spec & Invariant Contract (Layer 1) for Concurrent GPU MoE + KV Cache
  Traffic Scheduling (Section 4.9 of the RSI Academic Survey, 2026).

  Verifies two core safety invariants under concurrent bursts:
    1. NoChannelDeadlock: MoE Dispatch/Combine (NVLink/IBGDA) and KV Cache
       Migration (GPUDirect RDMA/NIXL) never form a cyclic resource wait.
    2. MemoryVisibilityBeforeDoorbell: No IBGDA/RDMA doorbell is rung prior
       to a system-scope memory fence (__threadfence_system).
*)
EXTENDS Naturals, Sequences

CONSTANTS
    NumStreams,      \* Concurrent CUDA streams / Green Context partitions
    MaxInflightKV    \* Maximum bounded in-flight KV RDMA slices

VARIABLES
    moePhase,        \* "IDLE" | "FENCED" | "DISPATCHING" | "COMBINING"
    kvInflight,      \* Number of active KV RDMA slices in flight
    nvlinkOwner,     \* "NONE" | "MOE" | "KV"
    rdmaOwner,       \* "NONE" | "MOE" | "KV"
    fenceIssued      \* BOOLEAN: whether __threadfence_system() preceded doorbell

vars == <<moePhase, kvInflight, nvlinkOwner, rdmaOwner, fenceIssued>>

TypeOK ==
    /\ moePhase \in {"IDLE", "FENCED", "DISPATCHING", "COMBINING"}
    /\ kvInflight \in 0..MaxInflightKV
    /\ nvlinkOwner \in {"NONE", "MOE", "KV"}
    /\ rdmaOwner \in {"NONE", "MOE", "KV"}
    /\ fenceIssued \in BOOLEAN

Init ==
    /\ moePhase = "IDLE"
    /\ kvInflight = 0
    /\ nvlinkOwner = "NONE"
    /\ rdmaOwner = "NONE"
    /\ fenceIssued = FALSE

\* Step 1: MoE issues system memory fence before ringing IBGDA doorbell
MoEIssueFence ==
    /\ moePhase = "IDLE"
    /\ moePhase' = "FENCED"
    /\ fenceIssued' = TRUE
    /\ UNCHANGED <<kvInflight, nvlinkOwner, rdmaOwner>>

\* Step 2: MoE anchors strictly to NVLink scale-up domain (TENT-style decoupling)
MoEDispatch ==
    /\ moePhase = "FENCED"
    /\ fenceIssued = TRUE
    /\ nvlinkOwner = "NONE"
    /\ moePhase' = "DISPATCHING"
    /\ nvlinkOwner' = "MOE"
    /\ UNCHANGED <<kvInflight, rdmaOwner, fenceIssued>>

MoECombineDone ==
    /\ moePhase = "DISPATCHING"
    /\ moePhase' = "IDLE"
    /\ nvlinkOwner' = "NONE"
    /\ fenceIssued' = FALSE
    /\ UNCHANGED <<kvInflight, rdmaOwner>>

\* KV Cache sprays bounded slices exclusively onto RDMA NIC path
KVLaunchSlice ==
    /\ kvInflight < MaxInflightKV
    /\ rdmaOwner \in {"NONE", "KV"}
    /\ kvInflight' = kvInflight + 1
    /\ rdmaOwner' = "KV"
    /\ UNCHANGED <<moePhase, nvlinkOwner, fenceIssued>>

KVCompleteSlice ==
    /\ kvInflight > 0
    /\ kvInflight' = kvInflight - 1
    /\ rdmaOwner' = IF kvInflight - 1 = 0 THEN "NONE" ELSE "KV"
    /\ UNCHANGED <<moePhase, nvlinkOwner, fenceIssued>>

Next ==
    \/ MoEIssueFence
    \/ MoEDispatch
    \/ MoECombineDone
    \/ KVLaunchSlice
    \/ KVCompleteSlice

Spec == Init /\ [][Next]_vars

\* Core Safety Invariants
NoChannelDeadlock ==
    ~(nvlinkOwner = "KV" /\ rdmaOwner = "MOE")

MemoryVisibilityBeforeDoorbell ==
    (moePhase = "DISPATCHING") => fenceIssued = TRUE

BoundedKVQueue ==
    kvInflight <= MaxInflightKV

=============================================================================

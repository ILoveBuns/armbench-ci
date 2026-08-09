# ArmBench optimization gate: PASS

| Check | Actual | Requirement | Result |
|---|---:|---:|:---:|
| Native Arm architecture | aarch64 | one of aarch64, arm64 | PASS |
| Measurement protocol: intra_op_threads | 1 | 1 | PASS |
| Measurement protocol: inter_op_threads | 1 | 1 | PASS |
| Measurement protocol: execution_mode | sequential | sequential | PASS |
| Raw metrics | valid | positive finite measurements; accuracy in [0, 1] | PASS |
| Size reduction derivation | 73.3949% | recomputed 73.3949% | PASS |
| Size reduction | 73.3949% | >= 60.0000% | PASS |
| Median throughput speedup derivation | 2.82994× | recomputed 2.82994× | PASS |
| Median throughput speedup | 2.8299× | >= 1.5000× | PASS |
| p50 latency speedup derivation | 1.06313× | recomputed 1.06313× | PASS |
| p50 latency speedup | 1.0631× | >= 0.9500× | PASS |
| p95 latency speedup derivation | 1.1455× | recomputed 1.1455× | PASS |
| p95 latency speedup | 1.1455× | >= 0.9500× | PASS |
| Accuracy delta derivation | -0.0075 | recomputed -0.0075 | PASS |
| Accuracy delta | -0.0075 | >= -0.0200 | PASS |

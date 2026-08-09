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
| Median throughput speedup derivation | 2.8605× | recomputed 2.8605× | PASS |
| Median throughput speedup | 2.8605× | >= 1.5000× | PASS |
| p50 latency speedup derivation | 1.05563× | recomputed 1.05563× | PASS |
| p50 latency speedup | 1.0556× | >= 0.9500× | PASS |
| p95 latency speedup derivation | 1.12468× | recomputed 1.12468× | PASS |
| p95 latency speedup | 1.1247× | >= 0.9500× | PASS |
| Accuracy delta derivation | -0.0075 | recomputed -0.0075 | PASS |
| Accuracy delta | -0.0075 | >= -0.0200 | PASS |

This committed gate corresponds to `results/arm64-report.json` and the
policy-enforced native main run [31324682330](https://github.com/ILoveBuns/armbench-ci/actions/runs/31324682330).

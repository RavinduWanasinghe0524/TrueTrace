# Local concurrent upload check

Run on 2026-12-05 with `python -m tools.measure_load` on this Windows development machine. Each request used the same generated 512×512 JPEG (235,528 bytes), ran through the real ASGI upload and detector pipeline, and mocked MongoDB and Redis. These numbers measure local resource behavior, not production capacity or detection accuracy.

| Concurrent uploads | Before limit: wall time / peak process memory | With one analysis slot: wall time / peak process memory |
|---|---:|---:|
| 1 | 0.53 s / 107.9 MB | 0.56 s / 110.0 MB |
| 2 | 1.44 s / 125.1 MB | 1.20 s / 110.7 MB |
| 4 | 3.26 s / 178.1 MB | 2.58 s / 115.8 MB |

The one-at-a-time limit is per API process. Recheck on deployment hardware and with large photos before raising upload or worker limits.

## Phase 5 local release load check

The Windows API process handled 1, 2, and 4 simultaneous uncached uploads of a 1536 × 1536 synthetic JPEG (2,115,853 bytes). Storage was simulated. The run used the ASGI app directly and did not include the hosted frontend proxy.

| Concurrent uploads | Batch time | Slowest request | Process peak working set |
| --- | --- | --- | --- |
| 1 | 3.16 s | 3.16 s | 335.8 MiB |
| 2 | 5.21 s | 5.18 s | 349.0 MiB |
| 4 | 9.67 s | 9.67 s | 390.5 MiB |

The peak is cumulative within a single process. Treat four concurrent requests as a local test workload. Verify hosted memory and latency at the actual launch traffic, including representative large inputs near the accepted dimension and upload limits.

## AI origin model enabled

The same 1536 × 1536 synthetic JPEG workload also passed with the local ONNX model enabled and storage simulated.

| Concurrent uploads | Batch time | Slowest request | Process peak working set |
| --- | --- | --- | --- |
| 1 | 3.15 s | 3.15 s | 344.3 MiB |
| 2 | 5.16 s | 5.14 s | 471.9 MiB |
| 4 | 10.63 s | 10.60 s | 505.2 MiB |

The 9.70 MiB full upload smoke case also passed locally with the model enabled. The reported peak comes from the concurrent JPEG test. Check memory headroom on staging with larger inputs before enabling the model for hosted traffic.

# Local concurrent upload check

Run on 2026-12-05 with `python -m tools.measure_load` on this Windows development machine. Each request used the same generated 512×512 JPEG (235,528 bytes), ran through the real ASGI upload and detector pipeline, and mocked MongoDB and Redis. These numbers measure local resource behavior, not production capacity or detection accuracy.

| Concurrent uploads | Before limit: wall time / peak process memory | With one analysis slot: wall time / peak process memory |
|---|---:|---:|
| 1 | 0.53 s / 107.9 MB | 0.56 s / 110.0 MB |
| 2 | 1.44 s / 125.1 MB | 1.20 s / 110.7 MB |
| 4 | 3.26 s / 178.1 MB | 2.58 s / 115.8 MB |

The one-at-a-time limit is per API process. Recheck on deployment hardware and with large photos before raising upload or worker limits.

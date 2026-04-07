# Benchmark: CPU vs GPU Encoding

This recipe provides a methodology for comparing CPU (libx264) and GPU (h264_nvenc) encoding, along with typical results.

## Benchmark Methodology

1. Use the same source video for all tests
2. Encode with comparable quality settings
3. Measure: encoding speed (fps), output file size, and visual quality (VMAF)
4. Run each test 3 times and average the results

## Test Command: CPU (libx264)

```bash
time ffmpeg -y -i test_1080p.mp4 -c:v libx264 -crf 23 -preset medium -an cpu_output.mp4
```

## Test Command: GPU (h264_nvenc)

```bash
time ffmpeg -y -hwaccel cuda -i test_1080p.mp4 -c:v h264_nvenc -preset p4 -rc constqp -qp 23 -an gpu_output.mp4
```

## Quality Measurement (VMAF)

```bash
ffmpeg -i cpu_output.mp4 -i test_1080p.mp4 -lavfi libvmaf=model_path=/usr/share/model/vmaf_v0.6.1.json -f null -
ffmpeg -i gpu_output.mp4 -i test_1080p.mp4 -lavfi libvmaf=model_path=/usr/share/model/vmaf_v0.6.1.json -f null -
```

## Typical Results (1080p, 5-minute clip, RTX 3070)

| Metric | libx264 (medium) | h264_nvenc (p4) | Difference |
|--------|------------------|-----------------|------------|
| Encode Speed | 45 fps | 350 fps | 7.8x faster |
| Encode Time | 4m 00s | 0m 31s | 87% less |
| Output Size | 48 MB | 62 MB | 29% larger |
| VMAF Score | 95.2 | 93.1 | 2.1 points lower |

## Typical Results (4K, 5-minute clip, RTX 3070)

| Metric | libx264 (medium) | h264_nvenc (p4) | Difference |
|--------|------------------|-----------------|------------|
| Encode Speed | 12 fps | 120 fps | 10x faster |
| Encode Time | 15m 00s | 1m 30s | 90% less |
| Output Size | 180 MB | 230 MB | 28% larger |
| VMAF Score | 96.1 | 94.0 | 2.1 points lower |

## Preset Comparison (GPU only, 1080p)

| Preset | Speed (fps) | Size (MB) | VMAF |
|--------|-------------|-----------|------|
| p1 | 500 | 78 | 91.5 |
| p4 | 350 | 62 | 93.1 |
| p7 | 180 | 55 | 94.2 |

## When to Use GPU Encoding

**Choose GPU when:**
- Batch processing large video libraries
- Live streaming or real-time encoding
- Encoding speed matters more than file size
- Processing 4K or higher resolution content

**Choose CPU when:**
- Archival quality is the priority
- File size must be minimized (bandwidth-constrained delivery)
- No compatible GPU is available
- Encoding quality at low bitrates is critical

## Automated Benchmark Script

See `scripts/benchmark_gpu.py` for a Python script that automates this comparison.

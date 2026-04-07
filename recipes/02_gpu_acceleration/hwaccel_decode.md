# Hardware-Accelerated Decoding

Hardware-accelerated decoding offloads video decoding from the CPU to the GPU. Combined with CUDA filters and NVENC encoding, you can build a full GPU pipeline where video data never touches the CPU.

## The Full GPU Pipeline

```
Input File -> [GPU Decode] -> [CUDA Filter] -> [NVENC Encode] -> Output File
                  ^                                   ^
              -hwaccel cuda                    -c:v h264_nvenc
```

## Key Flags

| Flag | Description |
|------|-------------|
| `-hwaccel cuda` | Use CUDA for hardware decoding |
| `-hwaccel_output_format cuda` | Keep decoded frames in GPU memory |
| `-hwaccel_device 0` | Select GPU device (multi-GPU systems) |

## Example 1: Basic Hardware Decode + Encode

```bash
ffmpeg -hwaccel cuda -i input.mp4 -c:v h264_nvenc -preset p4 -c:a copy output.mp4
```

Decoding happens on GPU but frames are copied to CPU memory. Encoding uses NVENC. Faster than full CPU but not optimal.

## Example 2: Full GPU Pipeline (Zero-Copy)

```bash
ffmpeg -hwaccel cuda -hwaccel_output_format cuda -i input.mp4 \
  -c:v h264_nvenc -preset p5 -rc constqp -qp 22 -c:a copy output.mp4
```

With `-hwaccel_output_format cuda`, decoded frames stay in GPU memory and are passed directly to NVENC. No CPU-GPU transfer overhead.

## Example 3: GPU Decode + Scale + Encode

```bash
ffmpeg -hwaccel cuda -hwaccel_output_format cuda -i 4k_input.mp4 \
  -vf "scale_cuda=1920:1080" \
  -c:v hevc_nvenc -preset p5 -rc constqp -qp 24 -c:a copy 1080p_output.mp4
```

Complete 4K-to-1080p downscale pipeline on GPU. Decoding, scaling, and encoding all happen on the GPU.

## Example 4: GPU Decode with CPU Filter

```bash
ffmpeg -hwaccel cuda -hwaccel_output_format cuda -i input.mp4 \
  -vf "hwdownload,format=nv12,eq=brightness=0.1:contrast=1.2,hwupload_cuda" \
  -c:v h264_nvenc -preset p4 -c:a copy output.mp4
```

When you need a CPU-only filter (like `eq`), download frames, process, and upload back to GPU.

## Example 5: Multi-GPU Selection

```bash
# Use second GPU (index 1)
ffmpeg -hwaccel cuda -hwaccel_device 1 -hwaccel_output_format cuda -i input.mp4 \
  -c:v h264_nvenc -gpu 1 -preset p4 -c:a copy output.mp4
```

On systems with multiple NVIDIA GPUs, specify which GPU to use for decoding and encoding.

## Supported Codecs for HW Decode

| Codec | GPU Generations |
|-------|----------------|
| H.264 | Kepler (GTX 600) and newer |
| H.265 | Maxwell (GTX 900) and newer |
| VP9 | Pascal (GTX 1000) and newer |
| AV1 | Ada Lovelace (RTX 40) and newer |

## Performance Impact

| Pipeline | 1080p fps | 4K fps |
|----------|-----------|--------|
| CPU decode + CPU encode | 45 | 12 |
| GPU decode + CPU encode | 55 | 18 |
| CPU decode + GPU encode | 200 | 80 |
| GPU decode + GPU encode | 350 | 120 |

## Troubleshooting

- **"No decoder surfaces left"**: Reduce number of parallel streams or increase `extra_hw_frames`
- **"Cannot allocate memory"**: GPU VRAM exhausted -- lower resolution or reduce concurrent jobs
- Check supported decode capabilities: `ffmpeg -hwaccels` and `nvidia-smi`

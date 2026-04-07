# NVIDIA NVENC Encoding Basics

NVENC is NVIDIA's hardware video encoder built into GeForce, Quadro, and Tesla GPUs. It offloads encoding from the CPU to dedicated hardware, achieving 3-10x faster encoding with competitive quality.

## Prerequisites

- NVIDIA GPU (GTX 600 series or newer)
- NVIDIA drivers installed (version 470+)
- FFmpeg built with `--enable-nvenc` (most distributions include this)

Check availability:

```bash
ffmpeg -encoders | grep nvenc
```

## Encoders

| Encoder | Codec | Description |
|---------|-------|-------------|
| `h264_nvenc` | H.264 | Most compatible |
| `hevc_nvenc` | H.265 | Better compression |
| `av1_nvenc` | AV1 | Best compression (RTX 40 series+) |

## Preset Mapping

NVENC uses numbered presets (p1-p7):

| Preset | Speed | Quality | Equivalent |
|--------|-------|---------|------------|
| p1 | Fastest | Lowest | ultrafast |
| p2 | Very fast | Low | superfast |
| p3 | Fast | Medium-low | veryfast |
| p4 | Medium | Medium | medium |
| p5 | Slow | Medium-high | slow |
| p6 | Slower | High | slower |
| p7 | Slowest | Highest | veryslow |

## Rate Control Modes

| Mode | Flag | Description |
|------|------|-------------|
| Constant QP | `-rc constqp -qp 23` | Fixed quality, variable bitrate |
| VBR | `-rc vbr -b:v 5M -maxrate 8M` | Variable bitrate with target |
| CBR | `-rc cbr -b:v 5M` | Constant bitrate (streaming) |

## Example 1: Basic NVENC Encoding

```bash
ffmpeg -i input.mp4 -c:v h264_nvenc -preset p4 -rc constqp -qp 23 -c:a copy output.mp4
```

## Example 2: HEVC with High Quality

```bash
ffmpeg -i input.mp4 -c:v hevc_nvenc -preset p6 -rc constqp -qp 24 -c:a aac -b:a 192k output.mp4
```

## Example 3: VBR for Streaming

```bash
ffmpeg -i input.mp4 -c:v h264_nvenc -preset p4 -rc vbr -b:v 5M -maxrate 8M -bufsize 10M -c:a aac -b:a 128k output.mp4
```

## Example 4: B-Frames for Better Compression

```bash
ffmpeg -i input.mp4 -c:v h264_nvenc -preset p5 -rc constqp -qp 22 -bf 3 -c:a copy output.mp4
```

B-frames improve compression by 10-20% at the cost of slightly higher latency. Supported on Turing (RTX 20 series) and newer.

## Example 5: Low-Latency Encoding

```bash
ffmpeg -i input.mp4 -c:v h264_nvenc -preset p1 -tune ll -rc cbr -b:v 4M -c:a aac output.mp4
```

The `-tune ll` flag optimizes for low latency, suitable for live streaming or real-time applications.

## Quality Comparison Notes

- NVENC quality at p5/p6 is close to libx264 medium but not identical
- For archival quality, CPU encoding (libx264 -preset veryslow) still wins
- NVENC excels when encoding speed is the priority (batch processing, live streaming)
- QP values are not directly comparable to CRF values

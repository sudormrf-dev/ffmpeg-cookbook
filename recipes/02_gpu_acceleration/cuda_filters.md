# CUDA-Accelerated Filters

CUDA filters run on the GPU, avoiding expensive CPU-GPU data transfers. The key is keeping data on the GPU through the entire pipeline with `hwupload` and `hwdownload`.

## Available CUDA Filters

| Filter | CPU Equivalent | Description |
|--------|---------------|-------------|
| `scale_cuda` | `scale` | Resize video |
| `overlay_cuda` | `overlay` | Overlay/watermark |
| `yadif_cuda` | `yadif` | Deinterlacing |
| `thumbnail_cuda` | `thumbnail` | Thumbnail selection |
| `transpose_cuda` | `transpose` | Rotation |

## Example 1: GPU-Accelerated Scaling

```bash
ffmpeg -hwaccel cuda -hwaccel_output_format cuda -i input.mp4 \
  -vf "scale_cuda=1280:720" \
  -c:v h264_nvenc -preset p4 -c:a copy output.mp4
```

The video never leaves the GPU: decode (CUDA) -> scale (CUDA) -> encode (NVENC).

## Example 2: Deinterlacing on GPU

```bash
ffmpeg -hwaccel cuda -hwaccel_output_format cuda -i interlaced.mp4 \
  -vf "yadif_cuda=0:-1:0" \
  -c:v h264_nvenc -preset p5 -c:a copy progressive.mp4
```

## Example 3: Mixed CPU+GPU Filter Chain

```bash
ffmpeg -hwaccel cuda -hwaccel_output_format cuda -i input.mp4 \
  -vf "scale_cuda=1920:1080,hwdownload,format=nv12,drawtext=text='Watermark':fontsize=24:x=10:y=10,hwupload_cuda" \
  -c:v h264_nvenc -preset p4 -c:a copy output.mp4
```

When a filter has no CUDA equivalent, download frames to CPU, apply the filter, then upload back to GPU.

## Example 4: Scale and Encode Pipeline

```bash
ffmpeg -hwaccel cuda -hwaccel_output_format cuda -i 4k_input.mp4 \
  -vf "scale_cuda=1920:1080:interp_algo=lanczos" \
  -c:v hevc_nvenc -preset p6 -rc constqp -qp 24 -c:a copy 1080p_output.mp4
```

## Example 5: Transpose (Rotate) on GPU

```bash
ffmpeg -hwaccel cuda -hwaccel_output_format cuda -i input.mp4 \
  -vf "transpose_cuda=1" \
  -c:v h264_nvenc -preset p4 -c:a copy rotated.mp4
```

## hwupload / hwdownload Flow

```
CPU Memory          GPU Memory
-----------         -----------
[decode]  --hwupload-->  [cuda filter]
                         [cuda filter]
          <--hwdownload-- [output]
```

For best performance, keep data on the GPU as long as possible. Every `hwdownload`/`hwupload` pair adds latency.

## Tips

- Always use `-hwaccel cuda -hwaccel_output_format cuda` to decode directly to GPU memory
- Chain multiple CUDA filters without intermediate transfers
- If you see "Impossible to convert between the formats," add explicit format conversion
- Not all filters have CUDA versions -- check with `ffmpeg -filters | grep cuda`

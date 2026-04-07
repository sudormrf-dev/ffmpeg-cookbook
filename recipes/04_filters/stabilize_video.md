# Stabilize Shaky Video

Video stabilization in FFmpeg uses a two-pass approach with the `vid.stab` library: first detect motion (vidstabdetect), then correct it (vidstabtransform).

## Prerequisites

FFmpeg must be built with `--enable-libvidstab`. Check:

```bash
ffmpeg -filters | grep vidstab
```

## Two-Pass Workflow

### Pass 1: Detect Motion

```bash
ffmpeg -i shaky.mp4 -vf "vidstabdetect=shakiness=5:accuracy=15:result=transforms.trf" -f null -
```

This analyzes the video and writes motion data to `transforms.trf`.

### Pass 2: Apply Stabilization

```bash
ffmpeg -i shaky.mp4 -vf "vidstabtransform=input=transforms.trf:smoothing=10:crop=black:zoom=2" \
  -c:v libx264 -crf 23 -c:a copy stabilized.mp4
```

## Key Parameters

### vidstabdetect

| Parameter | Range | Default | Description |
|-----------|-------|---------|-------------|
| shakiness | 1-10 | 5 | Expected shakiness (higher = more analysis) |
| accuracy | 1-15 | 15 | Detection accuracy (higher = slower, better) |
| stepsize | 1-32 | 6 | Region search step size |
| mincontrast | 0-1 | 0.25 | Minimum contrast for feature detection |

### vidstabtransform

| Parameter | Range | Default | Description |
|-----------|-------|---------|-------------|
| smoothing | 0-100 | 10 | Smoothing strength (frames to average) |
| crop | keep/black | keep | How to handle borders |
| zoom | -100-100 | 0 | Zoom percentage to hide borders |
| optzoom | 0/1/2 | 1 | Automatic zoom to avoid borders |

## Example 1: Light Stabilization (Handheld)

```bash
ffmpeg -i input.mp4 -vf "vidstabdetect=shakiness=3:accuracy=10:result=transforms.trf" -f null -
ffmpeg -i input.mp4 -vf "vidstabtransform=input=transforms.trf:smoothing=5:optzoom=1" \
  -c:v libx264 -crf 23 -c:a copy output.mp4
```

## Example 2: Heavy Stabilization (Action Camera)

```bash
ffmpeg -i input.mp4 -vf "vidstabdetect=shakiness=8:accuracy=15:result=transforms.trf" -f null -
ffmpeg -i input.mp4 -vf "vidstabtransform=input=transforms.trf:smoothing=30:zoom=5:optzoom=2" \
  -c:v libx264 -crf 23 -c:a copy output.mp4
```

Higher smoothing and zoom compensate for aggressive camera movement.

## Example 3: Stabilize with Tripod Mode

```bash
ffmpeg -i input.mp4 -vf "vidstabdetect=shakiness=5:tripod=1:result=transforms.trf" -f null -
ffmpeg -i input.mp4 -vf "vidstabtransform=input=transforms.trf:tripod=1" \
  -c:v libx264 -crf 23 -c:a copy output.mp4
```

Tripod mode locks the camera to a fixed position. Best for footage that should be static but has minor vibration.

## Example 4: Stabilize + Scale to Avoid Borders

```bash
ffmpeg -i input.mp4 -vf "vidstabdetect=result=transforms.trf" -f null -
ffmpeg -i input.mp4 -vf "vidstabtransform=input=transforms.trf:smoothing=15:crop=black:zoom=0:optzoom=2,scale=1920:1080" \
  -c:v libx264 -crf 23 -c:a copy output.mp4
```

## Tips

- Always clean up the transforms file: `rm transforms.trf`
- Higher smoothing = smoother result but may crop more of the frame
- `optzoom=2` automatically zooms in just enough to avoid black borders
- For 4K footage, stabilization is more effective because cropping has less visible impact
- Combine with `unsharp=5:5:0.8` after stabilization to counteract slight blur from transformation

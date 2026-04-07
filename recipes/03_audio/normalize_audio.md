# Normalize Audio with FFmpeg

Audio normalization ensures consistent volume levels across files or within a single file. FFmpeg offers three approaches: loudnorm (EBU R128), dynaudnorm, and the simple volume filter.

## Methods Compared

| Method | Type | Best For |
|--------|------|----------|
| `loudnorm` | Integrated loudness (EBU R128) | Broadcast, podcasts, music |
| `dynaudnorm` | Dynamic range normalization | Speech, dialogue |
| `volume` | Simple gain adjustment | Quick fixes |

## Example 1: EBU R128 Normalization (Single Pass)

```bash
ffmpeg -i input.mp4 -af "loudnorm=I=-16:TP=-1.5:LRA=11" -c:v copy output.mp4
```

Targets -16 LUFS integrated loudness (standard for podcasts and streaming). TP (True Peak) at -1.5 dBTP prevents clipping.

## Example 2: Two-Pass Loudnorm (Precision)

```bash
# Pass 1: Analyze
ffmpeg -i input.mp4 -af "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json" -f null - 2>&1 | tail -12

# Pass 2: Apply with measured values
ffmpeg -i input.mp4 -af "loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=-20.1:measured_TP=-2.3:measured_LRA=8.5:measured_thresh=-30.2:offset=0.3:linear=true" -c:v copy output.mp4
```

Two-pass is more accurate because the second pass uses the exact measurements from the first pass instead of estimating in real-time.

## Example 3: Dynamic Normalization

```bash
ffmpeg -i input.mp4 -af "dynaudnorm=f=150:g=15:p=0.95:m=10" -c:v copy output.mp4
```

dynaudnorm adjusts volume frame-by-frame, making quiet parts louder and loud parts quieter. Good for dialogue with varying volume levels.

## Example 4: Simple Volume Adjustment

```bash
# Increase volume by 50%
ffmpeg -i input.mp4 -af "volume=1.5" -c:v copy louder.mp4

# Decrease volume by 3dB
ffmpeg -i input.mp4 -af "volume=-3dB" -c:v copy quieter.mp4

# Double the volume
ffmpeg -i input.mp4 -af "volume=6dB" -c:v copy doubled.mp4
```

## Example 5: Detect Current Volume

```bash
ffmpeg -i input.mp4 -af "volumedetect" -f null - 2>&1 | grep -E "mean_volume|max_volume"
```

This prints the mean and max volume in dB, helping you decide how much to adjust.

## Loudness Targets

| Platform | Target LUFS | True Peak |
|----------|-------------|-----------|
| YouTube | -14 | -1.0 dBTP |
| Spotify | -14 | -1.0 dBTP |
| Apple Podcasts | -16 | -1.0 dBTP |
| Broadcast TV (EU) | -23 | -1.0 dBTP |
| Broadcast TV (US) | -24 | -2.0 dBTP |

## Tips

- Always use two-pass loudnorm for final deliverables
- dynaudnorm can produce pumping artifacts on music -- use loudnorm instead
- The volume filter clips if you exceed 0 dBFS -- use loudnorm to prevent this
- For batch normalization, pair with the batch processing recipe

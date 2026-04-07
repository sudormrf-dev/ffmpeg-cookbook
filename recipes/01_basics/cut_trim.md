# Cut and Trim Videos with FFmpeg

Cutting and trimming is the most common FFmpeg operation. Understanding the difference between input seeking and output seeking is critical for accuracy and speed.

## Key Flags

| Flag | Description |
|------|-------------|
| `-ss` | Start time (seek position) |
| `-to` | End time (absolute timestamp) |
| `-t` | Duration (relative from start) |

## Input Seeking vs Output Seeking

**Input seeking** (fast, uses keyframes): place `-ss` before `-i`.
**Output seeking** (slow, frame-accurate): place `-ss` after `-i`.

## Example 1: Fast Cut from 00:01:00 to 00:02:30

```bash
ffmpeg -ss 00:01:00 -i input.mp4 -to 00:01:30 -c copy output.mp4
```

Input seeking jumps to the nearest keyframe before 1:00, then copies streams without re-encoding. The `-to` here is relative to the seeked position, so this extracts 1m30s starting from the 1:00 mark.

## Example 2: Frame-Accurate Cut (Re-encodes)

```bash
ffmpeg -i input.mp4 -ss 00:01:00 -to 00:02:30 -c:v libx264 -c:a aac output.mp4
```

Output seeking decodes every frame from the start, so the cut is frame-accurate. Re-encoding is required because the cut points may not align with keyframes.

## Example 3: Extract First 30 Seconds

```bash
ffmpeg -i input.mp4 -t 30 -c copy output.mp4
```

The `-t` flag specifies duration rather than an absolute end time.

## Example 4: Cut with Seconds Instead of Timestamps

```bash
ffmpeg -ss 65.5 -i input.mp4 -t 120 -c copy output.mp4
```

You can use decimal seconds instead of HH:MM:SS format. This starts at 65.5 seconds and extracts 120 seconds.

## Example 5: Keyframe-Accurate Fast Cut

```bash
ffmpeg -ss 00:05:00 -i input.mp4 -t 60 -c copy -avoid_negative_ts make_zero output.mp4
```

The `-avoid_negative_ts make_zero` flag fixes timestamp issues that can cause playback problems in some players when using stream copy.

## Example 6: Cut and Re-encode for Precision

```bash
ffmpeg -ss 00:02:15 -i input.mp4 -t 45 -c:v libx264 -crf 18 -preset fast -c:a aac -b:a 192k output.mp4
```

When frame-perfect cuts matter (e.g., for social media clips), re-encoding gives exact start/end points at the cost of processing time.

## Common Pitfalls

- **Black frames at start**: Use `-avoid_negative_ts make_zero` with stream copy
- **Audio desync**: Add `-async 1` or re-encode the audio stream
- **Wrong duration with `-to`**: Remember that `-to` is absolute when used with output seeking but relative to `-ss` with input seeking
- **Container format matters**: Some containers (MKV) handle non-keyframe cuts better than others (MP4)

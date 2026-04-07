# Sync Audio and Video

Audio-video synchronization issues are common when combining sources, converting formats, or working with variable frame rate content. FFmpeg provides several tools to fix sync problems.

## Diagnosing Sync Issues

```bash
# Check stream timestamps
ffprobe -show_entries stream=codec_type,start_time,duration -of compact input.mp4
```

If audio and video have different `start_time` values, they are out of sync.

## Example 1: Delay Audio with -itsoffset

```bash
# Delay audio by 0.5 seconds (audio starts later)
ffmpeg -i input.mp4 -itsoffset 0.5 -i input.mp4 -map 0:v -map 1:a -c copy output.mp4
```

The `-itsoffset` flag shifts timestamps of the input that follows it. This reads the video from the first input and the (delayed) audio from the second input.

## Example 2: Advance Audio (Audio Plays Earlier)

```bash
# Audio starts 0.3 seconds earlier
ffmpeg -itsoffset 0.3 -i input.mp4 -i input.mp4 -map 0:v -map 1:a -c copy output.mp4
```

Here the video is delayed by 0.3 seconds, which effectively makes the audio play 0.3 seconds earlier relative to the video.

## Example 3: Speed Up Audio with atempo

```bash
# Speed up audio by 2% to match video duration
ffmpeg -i input.mp4 -af "atempo=1.02" -c:v copy output.mp4
```

The `atempo` filter adjusts audio speed. Range is 0.5 to 100.0. Values above 2.0 or below 0.5 require chaining:

```bash
# Slow down audio to 25% speed
ffmpeg -i input.mp4 -af "atempo=0.5,atempo=0.5" -c:v copy output.mp4
```

## Example 4: Fix Drift with aresample

```bash
ffmpeg -i input.mp4 -af "aresample=async=1:first_pts=0" -c:v copy output.mp4
```

The `aresample` filter with `async=1` corrects gradual audio drift by resampling. `first_pts=0` aligns the audio start with the video start.

## Example 5: Force Audio Duration to Match Video

```bash
ffmpeg -i input.mp4 -af "apad" -shortest -c:v copy output.mp4
```

The `apad` filter pads audio with silence if it is shorter than the video. `-shortest` trims to the shortest stream.

## Example 6: Fix Variable Frame Rate Sync

```bash
ffmpeg -i vfr_input.mp4 -vf "fps=30" -af "aresample=async=1000" -c:v libx264 -crf 23 output.mp4
```

Variable frame rate (VFR) content (common from phones and screen recorders) often causes sync issues. Converting to constant frame rate with timestamp correction fixes this.

## Troubleshooting Checklist

1. **Check start times**: `ffprobe -show_entries stream=start_time`
2. **Check durations**: Are audio and video the same length?
3. **Check frame rate**: Is the source VFR? (`ffprobe -show_entries stream=r_frame_rate,avg_frame_rate`)
4. **Check container**: Some containers (AVI) handle timestamps poorly

## Tips

- `-itsoffset` works with stream copy (no re-encoding needed)
- `atempo` and `aresample` require audio re-encoding
- For screen recordings, always convert VFR to CFR before editing
- If sync drifts over time (starts fine, gets worse), the issue is clock drift -- use `aresample=async`

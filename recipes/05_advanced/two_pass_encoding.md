# Two-Pass Encoding

Two-pass encoding analyzes the video in the first pass and encodes in the second, allowing optimal bit allocation across the entire file. This is the best approach when targeting a specific bitrate or file size.

## Why Two-Pass?

Single-pass CBR/VBR must allocate bits on the fly without knowing what comes next. Two-pass knows the entire video's complexity upfront, so it gives more bits to complex scenes (action, motion) and fewer to simple ones (static shots, credits).

## Example 1: H.264 Two-Pass

```bash
# Pass 1: Analyze (output discarded)
ffmpeg -y -i input.mp4 -c:v libx264 -b:v 2M -pass 1 -an -f null /dev/null

# Pass 2: Encode with analysis data
ffmpeg -i input.mp4 -c:v libx264 -b:v 2M -pass 2 -c:a aac -b:a 192k output.mp4
```

Pass 1 creates `ffmpeg2pass-0.log` which Pass 2 reads for bit allocation decisions.

## Example 2: VP9 Two-Pass

```bash
# Pass 1
ffmpeg -y -i input.mp4 -c:v libvpx-vp9 -b:v 1M -pass 1 -an -f null /dev/null

# Pass 2
ffmpeg -i input.mp4 -c:v libvpx-vp9 -b:v 1M -pass 2 -c:a libopus -b:a 128k output.webm
```

## Example 3: Target File Size

Calculate the required video bitrate:

```
video_bitrate = (target_MB * 8192 / duration_seconds) - audio_bitrate_kbps
```

For a 50 MB file, 300-second video, 128k audio:

```
video_bitrate = (50 * 8192 / 300) - 128 = 1237 kbps
```

```bash
ffmpeg -y -i input.mp4 -c:v libx264 -b:v 1237k -pass 1 -an -f null /dev/null
ffmpeg -i input.mp4 -c:v libx264 -b:v 1237k -pass 2 -c:a aac -b:a 128k output.mp4
```

## Example 4: Two-Pass with Preset

```bash
ffmpeg -y -i input.mp4 -c:v libx264 -b:v 3M -preset slow -pass 1 -an -f null /dev/null
ffmpeg -i input.mp4 -c:v libx264 -b:v 3M -preset slow -pass 2 -c:a aac -b:a 192k output.mp4
```

Slower presets improve compression efficiency at the target bitrate.

## Example 5: H.265 Two-Pass

```bash
ffmpeg -y -i input.mp4 -c:v libx265 -b:v 1.5M -x265-params pass=1 -an -f null /dev/null
ffmpeg -i input.mp4 -c:v libx265 -b:v 1.5M -x265-params pass=2 -c:a aac -b:a 192k output.mp4
```

Note: libx265 uses `-x265-params pass=N` instead of FFmpeg's `-pass N`.

## When to Use Two-Pass vs CRF

| Scenario | Recommendation |
|----------|---------------|
| Target file size | Two-pass |
| Target bitrate (streaming) | Two-pass |
| Best quality at any size | CRF (single pass) |
| Quick encode, quality focus | CRF |
| Bandwidth-constrained delivery | Two-pass |

## Tips

- Always use `-y` on pass 1 (it writes to /dev/null but needs overwrite permission for the log)
- Pass 1 with `-an` and `-f null /dev/null` skips audio and output for speed
- Use the same `-preset` and `-b:v` on both passes
- Clean up log files after encoding: `rm ffmpeg2pass-0.log*`
- For multiple encodes at different bitrates, use `-passlogfile prefix` to avoid log conflicts

# Compress Video with FFmpeg

Video compression is a balance between file size, visual quality, and encoding speed. The CRF (Constant Rate Factor) mode is the recommended approach for most use cases.

## Understanding CRF

CRF controls quality on a logarithmic scale:

| CRF | Quality | Use Case |
|-----|---------|----------|
| 0 | Lossless | Archival |
| 18 | Visually lossless | High-quality master |
| 23 | Default | Good balance (recommended) |
| 28 | Noticeable loss | Small file size |
| 51 | Worst | Not recommended |

Every +6 CRF roughly doubles the compression (halves file size).

## Presets

Presets control encoding speed vs compression efficiency:

```
ultrafast > superfast > veryfast > faster > fast > medium > slow > slower > veryslow
```

Slower presets produce smaller files at the same CRF but take longer to encode. `medium` is the default and a good starting point.

## Example 1: Standard Compression

```bash
ffmpeg -i input.mp4 -c:v libx264 -crf 23 -preset medium -c:a copy output.mp4
```

Default settings. Audio is stream-copied to avoid unnecessary re-encoding.

## Example 2: High Quality, Smaller File

```bash
ffmpeg -i input.mp4 -c:v libx264 -crf 20 -preset slow -c:a aac -b:a 192k output.mp4
```

CRF 20 with slow preset -- better compression for archival-quality output.

## Example 3: Fast Compression for Previews

```bash
ffmpeg -i input.mp4 -c:v libx264 -crf 28 -preset veryfast -c:a aac -b:a 128k preview.mp4
```

Quick encoding with acceptable quality for preview/draft purposes.

## Example 4: Two-Pass Encoding for Target Bitrate

```bash
# Pass 1
ffmpeg -y -i input.mp4 -c:v libx264 -b:v 2M -pass 1 -an -f null /dev/null

# Pass 2
ffmpeg -i input.mp4 -c:v libx264 -b:v 2M -pass 2 -c:a aac -b:a 192k output.mp4
```

Two-pass encoding targets a specific bitrate (2 Mbps here). The first pass analyzes the video; the second pass encodes with optimal bit allocation.

## Example 5: Target File Size Calculation

To hit a target file size, calculate the required bitrate:

```
bitrate (kbps) = (target_size_MB * 8192) / duration_seconds - audio_bitrate
```

For a 100 MB target on a 600-second video with 192kbps audio:

```
video_bitrate = (100 * 8192) / 600 - 192 = 1173 kbps
```

```bash
ffmpeg -y -i input.mp4 -c:v libx264 -b:v 1173k -pass 1 -an -f null /dev/null
ffmpeg -i input.mp4 -c:v libx264 -b:v 1173k -pass 2 -c:a aac -b:a 192k output.mp4
```

## Example 6: H.265 Compression (Better Ratio)

```bash
ffmpeg -i input.mp4 -c:v libx265 -crf 28 -preset medium -c:a copy output.mp4
```

H.265 achieves ~40% smaller files than H.264 at equivalent quality. CRF 28 for H.265 is roughly equivalent to CRF 23 for H.264.

## Tips

- Always preview a short segment before encoding a long video
- Use `-movflags +faststart` for web-destined MP4 files
- Monitor quality with VMAF: `ffmpeg -i ref.mp4 -i encoded.mp4 -lavfi libvmaf -f null -`
- For 4K content, consider H.265 or AV1 for significantly better compression

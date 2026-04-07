# Convert Video Formats with FFmpeg

Format conversion is about understanding the difference between containers (MP4, MKV, WebM) and codecs (H.264, VP9, AV1). The container is the box; the codec is what is inside.

## Container vs Codec

| Container | Common Codecs | Use Case |
|-----------|--------------|----------|
| MP4 | H.264, H.265, AAC | Universal playback |
| WebM | VP9, AV1, Opus | Web streaming |
| MKV | Any codec | Archival, flexibility |
| AVI | Legacy codecs | Legacy compatibility |

## Example 1: MOV to MP4 (Stream Copy)

```bash
ffmpeg -i input.mov -c copy output.mp4
```

When the source codec is already H.264/AAC, stream copy remuxes without re-encoding. This is instant and lossless.

## Example 2: MP4 to WebM (VP9)

```bash
ffmpeg -i input.mp4 -c:v libvpx-vp9 -crf 30 -b:v 0 -c:a libopus -b:a 128k output.webm
```

VP9 with `-b:v 0` enables pure CRF mode. CRF 30 for VP9 is roughly equivalent to CRF 23 for H.264.

## Example 3: MKV to MP4 (H.264)

```bash
ffmpeg -i input.mkv -c:v libx264 -crf 23 -preset medium -c:a aac -b:a 192k output.mp4
```

Standard conversion with good quality-to-size ratio. CRF 23 is the libx264 default and a solid starting point.

## Example 4: AVI to MP4 (Modern Codec)

```bash
ffmpeg -i input.avi -c:v libx264 -crf 20 -preset slow -c:a aac -b:a 256k -movflags +faststart output.mp4
```

The `-movflags +faststart` moves the moov atom to the beginning of the file, enabling progressive playback in web browsers.

## Example 5: MP4 to AV1 (Best Compression)

```bash
ffmpeg -i input.mp4 -c:v libaom-av1 -crf 30 -cpu-used 4 -row-mt 1 -c:a libopus -b:a 128k output.mkv
```

AV1 delivers ~30% better compression than H.264 but is significantly slower to encode. `-cpu-used 4` balances speed and quality (0 = slowest/best, 8 = fastest).

## Codec Selection Guide

| Priority | Codec | Why |
|----------|-------|-----|
| Universal | libx264 (H.264) | Plays everywhere, fast encoding |
| Web-focused | libvpx-vp9 | Royalty-free, good for streaming |
| Future-proof | libaom-av1 | Best compression, slow encoding |
| Apple ecosystem | libx265 (H.265) | Great quality, patent concerns |

## Tips

- Always use `-movflags +faststart` for MP4 files intended for web playback
- Use `-map 0` to copy all streams (video, audio, subtitles) from input
- Check codec compatibility: `ffmpeg -codecs | grep <name>`
- For batch conversion, see the batch processing recipe in `05_advanced/`

# Extract Audio from Video with FFmpeg

The `-vn` flag tells FFmpeg to drop the video stream, keeping only audio. Combined with codec selection, you can extract and convert audio in a single step.

## Key Flags

| Flag | Description |
|------|-------------|
| `-vn` | No video (discard video stream) |
| `-c:a` | Audio codec selection |
| `-b:a` | Audio bitrate |
| `-ar` | Sample rate |
| `-ac` | Number of audio channels |

## Example 1: Extract Audio as MP3

```bash
ffmpeg -i input.mp4 -vn -c:a libmp3lame -b:a 320k output.mp3
```

Extracts audio and encodes to MP3 at 320kbps (highest standard MP3 bitrate).

## Example 2: Extract Audio as AAC

```bash
ffmpeg -i input.mp4 -vn -c:a aac -b:a 192k output.m4a
```

AAC at 192kbps is considered transparent quality for most listeners.

## Example 3: Extract Lossless Audio as FLAC

```bash
ffmpeg -i input.mkv -vn -c:a flac output.flac
```

FLAC is lossless -- no quality loss from the source audio stream. File sizes are larger but the audio is bit-perfect.

## Example 4: Extract Raw WAV

```bash
ffmpeg -i input.mp4 -vn -c:a pcm_s16le -ar 44100 output.wav
```

Uncompressed PCM audio at 44.1kHz, 16-bit. Useful for audio editing workflows.

## Example 5: Copy Audio Without Re-encoding

```bash
ffmpeg -i input.mp4 -vn -c:a copy output.aac
```

Stream copy extracts the audio track as-is. The output format must match the source codec (check with `ffprobe`).

## Example 6: Extract Specific Audio Track

```bash
ffmpeg -i input.mkv -map 0:a:1 -c:a libmp3lame -b:a 256k output.mp3
```

The `-map 0:a:1` selects the second audio track (zero-indexed). Useful for multi-language files.

## Example 7: Preserve Metadata

```bash
ffmpeg -i input.mp4 -vn -c:a libmp3lame -b:a 256k -map_metadata 0 -id3v2_version 3 output.mp3
```

The `-map_metadata 0` copies metadata from the input file. `-id3v2_version 3` ensures MP3 tag compatibility.

## Bitrate Guide

| Codec | Low | Medium | High | Transparent |
|-------|-----|--------|------|-------------|
| MP3 | 128k | 192k | 256k | 320k |
| AAC | 96k | 128k | 192k | 256k |
| Opus | 64k | 96k | 128k | 160k |
| FLAC | N/A | N/A | N/A | Lossless |

## Tips

- Use `ffprobe input.mp4` to check existing audio codec and bitrate before extracting
- Opus offers better quality per bitrate than MP3 or AAC but has less player support
- For podcasts and speech, 64k Opus or 128k MP3 is sufficient

# Add Subtitles with FFmpeg

FFmpeg supports both hard subtitles (burned into the video) and soft subtitles (embedded as a separate stream). Hard subs are always visible; soft subs can be toggled by the player.

## Methods

| Method | Type | Pros | Cons |
|--------|------|------|------|
| `subtitles` filter | Hard (burn-in) | Always visible, universal | Cannot disable, re-encodes video |
| `ass` filter | Hard (styled) | Rich formatting, animations | Cannot disable, re-encodes video |
| `movtext` | Soft (MP4) | Toggleable, no re-encode | Player must support |
| `srt` stream copy | Soft (MKV) | Toggleable, no re-encode | MKV container only |

## Example 1: Burn SRT Subtitles into Video

```bash
ffmpeg -i input.mp4 -vf "subtitles=subs.srt" -c:v libx264 -crf 23 -c:a copy output.mp4
```

The `subtitles` filter renders SRT text directly onto the video frames. Requires re-encoding.

## Example 2: Styled Subtitles with ASS

```bash
ffmpeg -i input.mp4 -vf "subtitles=subs.ass" -c:v libx264 -crf 23 -c:a copy output.mp4
```

ASS format supports fonts, colors, positioning, and animations.

## Example 3: Burn-in with Custom Font

```bash
ffmpeg -i input.mp4 \
  -vf "subtitles=subs.srt:force_style='FontName=Arial,FontSize=24,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,Outline=2'" \
  -c:v libx264 -crf 23 -c:a copy output.mp4
```

Override SRT styling with ASS-style formatting options.

## Example 4: Soft Subtitles in MP4 (movtext)

```bash
ffmpeg -i input.mp4 -i subs.srt -c:v copy -c:a copy -c:s mov_text output.mp4
```

Embeds subtitles as a toggleable stream. No re-encoding needed. The player must support MP4 subtitle tracks.

## Example 5: Soft Subtitles in MKV

```bash
ffmpeg -i input.mp4 -i subs.srt -c:v copy -c:a copy -c:s srt output.mkv
```

MKV supports multiple subtitle formats natively. Stream copy preserves the original SRT format.

## Example 6: Extract Subtitles from Video

```bash
# Extract to SRT
ffmpeg -i input.mkv -map 0:s:0 output.srt

# Extract all subtitle tracks
ffmpeg -i input.mkv -map 0:s subs.srt
```

## Example 7: Multiple Subtitle Languages

```bash
ffmpeg -i input.mp4 -i english.srt -i french.srt \
  -map 0:v -map 0:a -map 1 -map 2 \
  -c:v copy -c:a copy -c:s mov_text \
  -metadata:s:s:0 language=eng -metadata:s:s:1 language=fre \
  output.mp4
```

## Font Configuration for Burn-in

If fonts are not rendering correctly:

```bash
# Set font directory
ffmpeg -i input.mp4 -vf "subtitles=subs.srt:fontsdir=/path/to/fonts" -c:v libx264 output.mp4

# On Linux, ensure fontconfig is available
fc-list | grep "Arial"
```

## Tips

- Hard subs are best for social media (Instagram, Twitter) where players may not support soft subs
- Soft subs are better for YouTube and streaming platforms that handle subtitles natively
- For SRT files with special characters, ensure UTF-8 encoding
- The `subtitles` filter requires FFmpeg built with libass support

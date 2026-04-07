# Thumbnail Generation

FFmpeg can extract frames for thumbnails using several strategies: keyframe extraction, interval-based sampling, scene detection, and contact sheet generation.

## Example 1: Single Thumbnail at Specific Time

```bash
ffmpeg -i input.mp4 -ss 00:00:10 -frames:v 1 thumbnail.jpg
```

Extracts one frame at the 10-second mark. Fast because it uses input seeking.

## Example 2: Extract Keyframes Only

```bash
ffmpeg -i input.mp4 -vf "select=eq(pict_type\,I)" -vsync vfr -frames:v 10 keyframe_%03d.jpg
```

Extracts up to 10 I-frames (keyframes). These are typically the sharpest frames since they are fully encoded without reference to other frames.

## Example 3: One Frame Per Second

```bash
ffmpeg -i input.mp4 -vf "fps=1" frame_%04d.jpg
```

Outputs one frame every second. For one frame every 10 seconds: `fps=1/10`.

## Example 4: Scene Change Detection

```bash
ffmpeg -i input.mp4 -vf "select='gt(scene,0.3)',setpts=N/FRAME_RATE/TB" -vsync vfr scene_%03d.jpg
```

Extracts frames where scene change score exceeds 0.3 (range 0-1). Higher values = fewer, more distinct scenes.

## Example 5: Contact Sheet (Tile Grid)

```bash
ffmpeg -i input.mp4 -vf "fps=1/30,scale=320:180,tile=4x4" -frames:v 1 contact_sheet.jpg
```

Creates a 4x4 grid of thumbnails, one frame every 30 seconds, each scaled to 320x180.

## Example 6: High-Quality Thumbnail with Scale

```bash
ffmpeg -i input.mp4 -ss 00:01:00 -frames:v 1 -vf "scale=1280:720:force_original_aspect_ratio=decrease" -q:v 2 thumbnail.jpg
```

`-q:v 2` sets JPEG quality (1-31, lower = better). The scale filter maintains aspect ratio.

## Example 7: Batch Thumbnails for Video Library

```bash
for f in *.mp4; do
  ffmpeg -i "$f" -ss 00:00:05 -frames:v 1 -vf "scale=640:-1" -q:v 3 "thumbs/${f%.mp4}.jpg"
done
```

## Example 8: Animated GIF Thumbnail

```bash
ffmpeg -ss 00:00:30 -t 3 -i input.mp4 \
  -vf "fps=8,scale=320:-1:flags=lanczos,palettegen" palette.png
ffmpeg -ss 00:00:30 -t 3 -i input.mp4 -i palette.png \
  -lavfi "fps=8,scale=320:-1:flags=lanczos [x]; [x][1:v] paletteuse" thumbnail.gif
```

A 3-second animated GIF thumbnail starting at 30 seconds.

## Tips

- Input seeking (`-ss` before `-i`) is much faster for long videos
- Use `-q:v 2` for high-quality JPEG, `-q:v 5` for smaller files
- For video platforms, extract multiple thumbnails and let users choose the best one
- Scene change detection produces more interesting thumbnails than fixed intervals
- Contact sheets are useful for video review and cataloging

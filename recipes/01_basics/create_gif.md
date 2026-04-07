# Create GIFs from Video with FFmpeg

GIF creation requires a two-pass approach for quality: first generate an optimized palette, then use that palette to create the GIF. Without this, GIFs look washed out due to the 256-color limitation.

## Why Two Passes?

GIF supports only 256 colors. The default palette is generic. By analyzing the video first, FFmpeg builds a palette optimized for your specific content, dramatically improving quality.

## Example 1: Basic GIF (Low Quality)

```bash
ffmpeg -i input.mp4 -vf "fps=10,scale=480:-1" output.gif
```

Quick but low quality. Uses the default palette.

## Example 2: High-Quality Two-Pass GIF

```bash
# Pass 1: Generate palette
ffmpeg -i input.mp4 -vf "fps=10,scale=480:-1:flags=lanczos,palettegen" palette.png

# Pass 2: Create GIF with palette
ffmpeg -i input.mp4 -i palette.png -lavfi "fps=10,scale=480:-1:flags=lanczos [x]; [x][1:v] paletteuse" output.gif
```

The `lanczos` scaling algorithm produces sharper results than the default bilinear.

## Example 3: GIF from Specific Time Range

```bash
ffmpeg -ss 00:00:30 -t 5 -i input.mp4 -vf "fps=15,scale=640:-1:flags=lanczos,palettegen" palette.png
ffmpeg -ss 00:00:30 -t 5 -i input.mp4 -i palette.png -lavfi "fps=15,scale=640:-1:flags=lanczos [x]; [x][1:v] paletteuse" output.gif
```

Extract 5 seconds starting at the 30-second mark, at 15fps and 640px width.

## Example 4: Looping Control

```bash
# Loop forever (default)
ffmpeg -i input.mp4 -i palette.png -lavfi "fps=10,scale=480:-1 [x]; [x][1:v] paletteuse" -loop 0 output.gif

# Play once (no loop)
ffmpeg -i input.mp4 -i palette.png -lavfi "fps=10,scale=480:-1 [x]; [x][1:v] paletteuse" -loop -1 output.gif

# Loop 3 times
ffmpeg -i input.mp4 -i palette.png -lavfi "fps=10,scale=480:-1 [x]; [x][1:v] paletteuse" -loop 3 output.gif
```

## Example 5: Palette Modes

```bash
# diff mode: better for video with motion (smaller file)
ffmpeg -i input.mp4 -vf "fps=10,scale=480:-1:flags=lanczos,palettegen=stats_mode=diff" palette.png
ffmpeg -i input.mp4 -i palette.png -lavfi "fps=10,scale=480:-1:flags=lanczos [x]; [x][1:v] paletteuse=dither=bayer:bayer_scale=5" output.gif

# full mode: better for static scenes (better colors)
ffmpeg -i input.mp4 -vf "fps=10,scale=480:-1:flags=lanczos,palettegen=stats_mode=full" palette.png
```

## Size Optimization Tips

| Setting | Effect on Size |
|---------|---------------|
| Lower FPS (fps=8) | Fewer frames, smaller file |
| Smaller width (scale=320:-1) | Less pixel data |
| Fewer seconds | Fewer frames |
| diff palette mode | Better compression for motion |
| bayer dithering | Smaller than default sierra2_4a |

## Tips

- GIFs are inherently large. For web use, consider MP4 with `<video autoplay loop>` instead
- Keep GIFs under 10 seconds and 480px wide for reasonable file sizes
- Clean up the palette file after generation: `rm palette.png`
- For text-heavy content (screencasts), increase colors with `max_colors=256`

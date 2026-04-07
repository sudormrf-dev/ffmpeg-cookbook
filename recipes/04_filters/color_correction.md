# Color Correction and Grading

FFmpeg provides several filters for color adjustment: `eq` for basic brightness/contrast, `curves` for precise tonal control, `colorbalance` for color shifts, and LUT application for cinematic looks.

## Example 1: Basic Brightness/Contrast/Saturation (eq)

```bash
ffmpeg -i input.mp4 -vf "eq=brightness=0.06:contrast=1.2:saturation=1.3:gamma=1.1" \
  -c:v libx264 -crf 23 -c:a copy output.mp4
```

| Parameter | Range | Default | Description |
|-----------|-------|---------|-------------|
| brightness | -1.0 to 1.0 | 0 | Brightness adjustment |
| contrast | -1000 to 1000 | 1.0 | Contrast multiplier |
| saturation | 0 to 3.0 | 1.0 | Color saturation |
| gamma | 0.1 to 10.0 | 1.0 | Gamma correction |

## Example 2: Curves Filter (Precise Tonal Control)

```bash
# S-curve for contrast
ffmpeg -i input.mp4 -vf "curves=preset=cross_process" -c:v libx264 -crf 23 -c:a copy output.mp4
```

Built-in presets: `none`, `color_negative`, `cross_process`, `darker`, `increase_contrast`, `lighter`, `linear_contrast`, `medium_contrast`, `negative`, `strong_contrast`, `vintage`.

## Example 3: Custom Curves

```bash
ffmpeg -i input.mp4 \
  -vf "curves=r='0/0 0.25/0.20 0.5/0.55 0.75/0.85 1/1':g='0/0 0.5/0.5 1/1':b='0/0.05 0.25/0.20 0.5/0.45 0.75/0.75 1/0.95'" \
  -c:v libx264 -crf 23 -c:a copy output.mp4
```

Define custom curves per channel. Each point is `input/output` with values 0-1.

## Example 4: Color Balance

```bash
ffmpeg -i input.mp4 \
  -vf "colorbalance=rs=0.1:gs=-0.05:bs=0.15:rm=0.05:gm=0:bm=0.1:rh=-0.05:gh=0:bh=0.1" \
  -c:v libx264 -crf 23 -c:a copy output.mp4
```

Adjusts red/green/blue in shadows (rs/gs/bs), midtones (rm/gm/bm), and highlights (rh/gh/bh). Range: -1.0 to 1.0.

## Example 5: Apply a LUT File

```bash
# Apply a .cube LUT file
ffmpeg -i input.mp4 -vf "lut3d=cinematic.cube" -c:v libx264 -crf 23 -c:a copy output.mp4

# Apply with reduced intensity (blend with original)
ffmpeg -i input.mp4 \
  -filter_complex "[0:v]split=2[a][b];[b]lut3d=cinematic.cube[graded];[a][graded]blend=all_opacity=0.7" \
  -c:v libx264 -crf 23 -c:a copy output.mp4
```

LUT files (.cube, .3dl) are standard color grading presets used across video editing software.

## Example 6: Convert to Black and White

```bash
ffmpeg -i input.mp4 -vf "hue=s=0" -c:v libx264 -crf 23 -c:a copy bw_output.mp4
```

Setting saturation to 0 removes all color. For a warmer B&W look, combine with colorbalance.

## Example 7: Histogram Analysis

```bash
# Display histogram alongside video
ffmpeg -i input.mp4 -vf "split[main][hist];[hist]histogram[h];[main][h]overlay=W-w:0" \
  -c:v libx264 -crf 23 -c:a copy histogram_output.mp4
```

## Tips

- Apply color correction before scaling to preserve maximum color information
- Use histograms to verify your adjustments are not clipping highlights or crushing blacks
- LUT files from DaVinci Resolve, Premiere Pro, and other editors work with FFmpeg's lut3d filter
- Chain multiple color filters: `-vf "eq=...,curves=...,colorbalance=..."`
- Preview changes on a single frame before processing the full video

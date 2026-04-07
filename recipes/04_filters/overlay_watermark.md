# Overlay Images and Text (Watermarks)

The overlay filter places one video/image on top of another. The drawtext filter renders text directly. Both are essential for watermarking, branding, and lower thirds.

## Overlay Positioning

| Position | Coordinates |
|----------|------------|
| Top-left | `overlay=10:10` |
| Top-right | `overlay=W-w-10:10` |
| Bottom-left | `overlay=10:H-h-10` |
| Bottom-right | `overlay=W-w-10:H-h-10` |
| Center | `overlay=(W-w)/2:(H-h)/2` |

`W`/`H` = main video dimensions, `w`/`h` = overlay dimensions.

## Example 1: Image Watermark (Bottom-Right)

```bash
ffmpeg -i video.mp4 -i logo.png \
  -filter_complex "[1:v]scale=100:-1[logo];[0:v][logo]overlay=W-w-10:H-h-10" \
  -c:v libx264 -crf 23 -c:a copy output.mp4
```

## Example 2: Semi-Transparent Watermark

```bash
ffmpeg -i video.mp4 -i logo.png \
  -filter_complex "[1:v]format=rgba,colorchannelmixer=aa=0.3,scale=150:-1[logo];[0:v][logo]overlay=W-w-20:20" \
  -c:v libx264 -crf 23 -c:a copy output.mp4
```

`colorchannelmixer=aa=0.3` sets 30% opacity.

## Example 3: Text Watermark with drawtext

```bash
ffmpeg -i video.mp4 \
  -vf "drawtext=text='Sample':fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:fontsize=36:fontcolor=white@0.5:x=W-tw-20:y=H-th-20" \
  -c:v libx264 -crf 23 -c:a copy output.mp4
```

`@0.5` sets 50% transparency on the text color.

## Example 4: Timestamp Overlay

```bash
ffmpeg -i video.mp4 \
  -vf "drawtext=text='%{pts\:hms}':fontsize=24:fontcolor=yellow:x=10:y=10:box=1:boxcolor=black@0.5:boxborderw=5" \
  -c:v libx264 -crf 23 -c:a copy output.mp4
```

Displays the current timestamp on each frame with a semi-transparent background box.

## Example 5: Tiled Watermark (Repeated Pattern)

```bash
ffmpeg -i video.mp4 -i logo.png \
  -filter_complex "[1:v]scale=80:-1,format=rgba,colorchannelmixer=aa=0.15[wm]; \
   [0:v][wm]overlay=0:0:repeatlast=1[v1]; \
   [v1][wm]overlay=200:0[v2]; \
   [v2][wm]overlay=400:0[v3]; \
   [v3][wm]overlay=0:200[v4]; \
   [v4][wm]overlay=200:200[v5]; \
   [v5][wm]overlay=400:200" \
  -c:v libx264 -crf 23 -c:a copy output.mp4
```

## Tips

- Always scale the watermark relative to the video resolution
- Use `format=rgba` to preserve transparency in PNG overlays
- For moving watermarks, use expressions: `overlay='mod(t*50,W)':10`
- `drawtext` supports `fontfile` for custom fonts or `font` for system fonts
- Test positioning on a single frame: `ffmpeg -i video.mp4 -vf "..." -frames:v 1 test.png`

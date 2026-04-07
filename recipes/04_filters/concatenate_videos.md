# Concatenate Videos with FFmpeg

There are two main approaches to joining videos: the concat demuxer (fast, same codec) and the concat filter (flexible, different codecs). Choose based on whether your source files share the same codec and resolution.

## Method 1: Concat Demuxer (Fast, Same Codec)

The demuxer joins files without re-encoding. All files must have the same codec, resolution, and frame rate.

### Step 1: Create a File List

```
# filelist.txt
file 'part1.mp4'
file 'part2.mp4'
file 'part3.mp4'
```

### Step 2: Concatenate

```bash
ffmpeg -f concat -safe 0 -i filelist.txt -c copy output.mp4
```

`-safe 0` allows absolute paths in the file list.

## Method 2: Concat Filter (Flexible, Re-encodes)

The filter handles different codecs and resolutions by re-encoding everything.

```bash
ffmpeg -i part1.mp4 -i part2.mp4 -i part3.mp4 \
  -filter_complex "[0:v][0:a][1:v][1:a][2:v][2:a]concat=n=3:v=1:a=1[v][a]" \
  -map "[v]" -map "[a]" output.mp4
```

`n=3` specifies the number of segments. `v=1:a=1` means one video and one audio stream.

## Example 1: Quick Concat from Shell

```bash
# Generate file list dynamically
for f in clip_*.mp4; do echo "file '$f'"; done > filelist.txt
ffmpeg -f concat -safe 0 -i filelist.txt -c copy output.mp4
```

## Example 2: Concat with Different Resolutions

```bash
ffmpeg -i 720p.mp4 -i 1080p.mp4 \
  -filter_complex "[0:v]scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2[v0]; \
   [v0][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]" \
  -map "[v]" -map "[a]" output.mp4
```

Scale the smaller video up and pad to match the larger one before concatenating.

## Example 3: Crossfade Transition

```bash
ffmpeg -i part1.mp4 -i part2.mp4 \
  -filter_complex \
  "[0:v][1:v]xfade=transition=fade:duration=1:offset=4[v]; \
   [0:a][1:a]acrossfade=d=1[a]" \
  -map "[v]" -map "[a]" output.mp4
```

`offset=4` means the crossfade starts at second 4 of the first clip. `duration=1` is the transition length.

## Available Transitions (xfade)

fade, fadeblack, fadewhite, distance, wipeleft, wiperight, wipeup, wipedown, slideleft, slideright, slideup, slidedown, circlecrop, rectcrop, circleclose, circleopen, horzclose, horzopen, vertclose, vertopen, diagbl, diagbr, diagtl, diagtr, hlslice, hrslice, vuslice, vdslice, dissolve, pixelize, radial, hblur, wipetl, wipetr, wipebl, wipebr, squeezeh, squeezev, smoothleft, smoothright, smoothup, smoothdown

## Example 4: Concat with Fade to Black

```bash
ffmpeg -i part1.mp4 -i part2.mp4 \
  -filter_complex \
  "[0:v]fade=t=out:st=4:d=1[v0]; \
   [1:v]fade=t=in:st=0:d=1[v1]; \
   [v0][0:a][v1][1:a]concat=n=2:v=1:a=1[v][a]" \
  -map "[v]" -map "[a]" output.mp4
```

## Tips

- Always use the concat demuxer when files have matching codecs (much faster)
- For the concat demuxer, file paths in the list are relative to the list file's location
- When using the concat filter, ensure all inputs have both video and audio streams
- The xfade filter requires knowing the exact duration of the first clip for the offset

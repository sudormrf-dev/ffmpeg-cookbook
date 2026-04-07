# Understanding FFmpeg Filter Graphs

Filter graphs are the core of FFmpeg's processing power. Understanding the difference between simple filters (`-vf`), filter chains, and complex filter graphs (`-filter_complex`) is essential.

## Three Levels of Filtering

### 1. Simple Filter (-vf / -af)

Single input, single output:

```bash
ffmpeg -i input.mp4 -vf "scale=1280:720" output.mp4
```

### 2. Filter Chain (comma-separated)

Multiple filters applied sequentially:

```bash
ffmpeg -i input.mp4 -vf "scale=1280:720,eq=brightness=0.1,drawtext=text='Hello'" output.mp4
```

### 3. Complex Filter Graph (-filter_complex)

Multiple inputs, multiple outputs, branching:

```bash
ffmpeg -i main.mp4 -i overlay.png -filter_complex "[0:v][1:v]overlay=10:10" output.mp4
```

## Input/Output Labels

Labels connect filters in complex graphs:

```
[input_label] filter=params [output_label]
```

- `[0:v]` -- first input, video stream
- `[0:a]` -- first input, audio stream
- `[1:v]` -- second input, video stream
- Custom labels: `[tmp]`, `[bg]`, `[watermarked]`

## Example 1: Split and Process

```bash
ffmpeg -i input.mp4 -filter_complex \
  "[0:v]split=2[original][copy]; \
   [copy]scale=320:240,drawtext=text='PIP':fontsize=20[pip]; \
   [original][pip]overlay=W-w-10:H-h-10" \
  output.mp4
```

Splits the video into two streams, scales one down, adds text, then overlays it as a picture-in-picture.

## Example 2: Side-by-Side Comparison

```bash
ffmpeg -i original.mp4 -i processed.mp4 -filter_complex \
  "[0:v]scale=640:480[left]; \
   [1:v]scale=640:480[right]; \
   [left][right]hstack" \
  comparison.mp4
```

## Example 3: Audio and Video Processing Together

```bash
ffmpeg -i input.mp4 -filter_complex \
  "[0:v]scale=1280:720,eq=contrast=1.2[v]; \
   [0:a]volume=1.5,loudnorm[a]" \
  -map "[v]" -map "[a]" output.mp4
```

Process video and audio independently, then map both to the output.

## Visual Diagram

```
Input 0 ──┬── [0:v] ── scale ── eq ──── [v] ──┐
           │                                     ├── Output
           └── [0:a] ── volume ── loudnorm ─ [a]┘
```

## Filter Graph Syntax Rules

1. Filters in a chain are separated by commas: `scale=1280:720,eq=brightness=0.1`
2. Chains are separated by semicolons: `[0:v]scale...[v];[0:a]volume...[a]`
3. Input labels go before the filter: `[0:v]scale=...`
4. Output labels go after the filter: `...scale=...[scaled]`
5. Spaces around semicolons are optional but improve readability

## Tips

- Use `-filter_complex` whenever you have multiple inputs or need branching
- Always map outputs explicitly with `-map "[label]"` in complex graphs
- Test complex graphs with a short clip first: `-t 5`
- FFmpeg's `-filter_complex_script` reads the graph from a file (useful for long graphs)

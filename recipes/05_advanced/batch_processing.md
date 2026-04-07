# Batch Processing with FFmpeg

Processing multiple files at once saves time and ensures consistency. This recipe covers shell loops, parallel processing with xargs, and directory watching.

## Example 1: Simple Bash For Loop

```bash
for f in *.avi; do
  ffmpeg -i "$f" -c:v libx264 -crf 23 -preset medium -c:a aac -b:a 192k "${f%.avi}.mp4"
done
```

The `${f%.avi}.mp4` syntax replaces the `.avi` extension with `.mp4`.

## Example 2: Parallel Processing with xargs

```bash
ls *.avi | xargs -P 4 -I {} ffmpeg -i {} -c:v libx264 -crf 23 -c:a aac {}.mp4
```

`-P 4` runs 4 parallel FFmpeg processes. Adjust based on CPU cores.

## Example 3: Find + Exec (Recursive)

```bash
find /path/to/videos -name "*.mov" -exec sh -c \
  'ffmpeg -i "$1" -c:v libx264 -crf 23 -c:a aac "${1%.mov}.mp4"' _ {} \;
```

Recursively finds all `.mov` files and converts them.

## Example 4: GNU Parallel (Best for Large Batches)

```bash
find . -name "*.mkv" | parallel -j 4 ffmpeg -i {} -c:v libx264 -crf 23 -c:a aac {.}.mp4
```

GNU parallel handles filenames with spaces correctly and provides progress reporting.

## Example 5: Batch with Output Directory

```bash
mkdir -p converted
for f in raw/*.mp4; do
  filename=$(basename "$f")
  ffmpeg -i "$f" -c:v libx264 -crf 23 -preset slow -c:a aac "converted/$filename"
done
```

## Example 6: Directory Watching with inotifywait

```bash
inotifywait -m -e create --format '%w%f' /path/to/incoming/ | while read file; do
  if [[ "$file" == *.mp4 ]]; then
    ffmpeg -i "$file" -c:v libx264 -crf 23 -c:a aac "/path/to/processed/$(basename "$file")"
  fi
done
```

Monitors a directory and automatically processes new files as they arrive. Requires `inotify-tools`.

## Example 7: Batch Thumbnail Generation

```bash
for f in *.mp4; do
  ffmpeg -i "$f" -ss 00:00:05 -frames:v 1 "thumbs/${f%.mp4}.jpg"
done
```

## Example 8: Batch with Error Handling

```bash
for f in *.mp4; do
  echo "Processing: $f"
  if ffmpeg -i "$f" -c:v libx264 -crf 23 -c:a aac "output/${f}" 2>/dev/null; then
    echo "  Success: $f"
  else
    echo "  FAILED: $f" >> errors.log
  fi
done
```

## Python Alternative

For more control, see the `batch_convert()` function in `scripts/ffmpeg_wrapper.py`.

## Tips

- Always test your command on a single file before running the batch
- Use `-n` flag to skip files that already exist (avoid re-processing)
- Monitor system resources: `htop` or `watch -n 1 nvidia-smi` for GPU batches
- For GPU encoding, run sequential jobs (GPU handles one encode at a time efficiently)
- Log output: append `2>> batch.log` to each ffmpeg command

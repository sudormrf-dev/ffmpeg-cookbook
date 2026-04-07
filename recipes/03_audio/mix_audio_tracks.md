# Mix and Merge Audio Tracks

FFmpeg can combine multiple audio streams, adjust their timing, and control individual volumes using the amix, amerge, and adelay filters.

## Key Filters

| Filter | Purpose |
|--------|---------|
| `amix` | Mix multiple audio inputs into one output |
| `amerge` | Merge channels (e.g., two mono into stereo) |
| `adelay` | Delay an audio stream |
| `volume` | Adjust volume per stream |

## Example 1: Mix Two Audio Files

```bash
ffmpeg -i music.mp3 -i voiceover.mp3 \
  -filter_complex "amix=inputs=2:duration=longest:dropout_transition=2" \
  output.mp3
```

`duration=longest` keeps going until the longest input ends. `dropout_transition=2` fades out when a shorter input ends.

## Example 2: Mix with Volume Control

```bash
ffmpeg -i music.mp3 -i voiceover.mp3 \
  -filter_complex "[0:a]volume=0.3[music];[1:a]volume=1.0[voice];[music][voice]amix=inputs=2:duration=longest" \
  output.mp3
```

Background music at 30% volume, voiceover at full volume.

## Example 3: Merge Mono to Stereo

```bash
ffmpeg -i left.wav -i right.wav \
  -filter_complex "amerge=inputs=2" \
  -ac 2 stereo_output.wav
```

Combines two mono files into a single stereo file.

## Example 4: Delay Audio for Sync

```bash
ffmpeg -i music.mp3 -i sfx.mp3 \
  -filter_complex "[1:a]adelay=3000|3000[delayed];[0:a][delayed]amix=inputs=2" \
  output.mp3
```

Delays the second input by 3000ms (3 seconds) before mixing. The delay value is specified per channel (left|right).

## Example 5: Add Audio to Video

```bash
ffmpeg -i video.mp4 -i background_music.mp3 \
  -filter_complex "[1:a]volume=0.2[bg];[0:a][bg]amix=inputs=2:duration=first" \
  -c:v copy output.mp4
```

Adds background music at 20% volume to an existing video. `duration=first` ensures the output matches the video duration.

## Example 6: Replace Audio Track

```bash
ffmpeg -i video.mp4 -i new_audio.mp3 \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k \
  output.mp4
```

Takes video from the first input and audio from the second input.

## Tips

- Use `volume` filter before `amix` to balance levels between sources
- `adelay` values are in milliseconds
- For complex mixes, draw out the filter graph on paper first
- `amix` normalizes volume by default -- add `:normalize=0` to disable

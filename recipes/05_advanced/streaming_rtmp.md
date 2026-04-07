# RTMP Streaming with FFmpeg

FFmpeg can stream video to RTMP servers (Twitch, YouTube Live, Facebook Live) or receive RTMP streams. This recipe covers common streaming scenarios.

## Example 1: Stream to Twitch

```bash
ffmpeg -re -i video.mp4 \
  -c:v libx264 -preset veryfast -maxrate 3500k -bufsize 7000k \
  -c:a aac -b:a 128k -ar 44100 \
  -f flv "rtmp://live.twitch.tv/app/YOUR_STREAM_KEY"
```

`-re` reads input at native frame rate (prevents sending too fast). Essential for file-based streaming.

## Example 2: Stream to YouTube Live

```bash
ffmpeg -re -i video.mp4 \
  -c:v libx264 -preset veryfast -g 60 -sc_threshold 0 \
  -b:v 4500k -maxrate 4500k -bufsize 9000k \
  -c:a aac -b:a 128k -ar 44100 \
  -f flv "rtmp://a.rtmp.youtube.com/live2/YOUR_STREAM_KEY"
```

YouTube requires `-g 60` (keyframe every 2 seconds at 30fps) and consistent bitrate.

## Example 3: Stream Desktop (Linux)

```bash
ffmpeg -f x11grab -video_size 1920x1080 -framerate 30 -i :0.0 \
  -f pulse -i default \
  -c:v libx264 -preset ultrafast -tune zerolatency -b:v 3000k \
  -c:a aac -b:a 128k \
  -f flv "rtmp://live.twitch.tv/app/YOUR_STREAM_KEY"
```

Captures screen and system audio on Linux.

## Example 4: Re-Stream (Receive and Forward)

```bash
ffmpeg -listen 1 -i rtmp://0.0.0.0:1935/live/stream \
  -c copy -f flv "rtmp://live.twitch.tv/app/YOUR_KEY" \
  -c copy -f flv "rtmp://a.rtmp.youtube.com/live2/YOUR_KEY"
```

Receives an RTMP stream locally and forwards to multiple destinations.

## Example 5: Low-Latency Settings

```bash
ffmpeg -re -i input.mp4 \
  -c:v libx264 -preset ultrafast -tune zerolatency \
  -g 30 -keyint_min 30 -sc_threshold 0 \
  -b:v 2500k -maxrate 2500k -bufsize 2500k \
  -c:a aac -b:a 96k \
  -f flv "rtmp://server/live/stream"
```

`-tune zerolatency` disables features that add latency (B-frames, lookahead). `-bufsize` equal to `-maxrate` minimizes buffering delay.

## Example 6: Stream with GPU Encoding

```bash
ffmpeg -re -i input.mp4 \
  -c:v h264_nvenc -preset p1 -tune ll -b:v 4000k -maxrate 4500k -bufsize 8000k \
  -c:a aac -b:a 128k \
  -f flv "rtmp://live.twitch.tv/app/YOUR_STREAM_KEY"
```

NVENC encoding frees up CPU for other tasks during streaming.

## Platform Requirements

| Platform | Max Bitrate | Keyframe Interval | Audio |
|----------|------------|-------------------|-------|
| Twitch | 6000 kbps | 2 seconds | AAC 128k, 44.1kHz |
| YouTube | 51000 kbps | 2 seconds | AAC 128k, 44.1kHz |
| Facebook | 4000 kbps | 2 seconds | AAC 128k, 44.1kHz |

## Tips

- Always use `-re` when streaming from a file (not needed for live capture)
- Set keyframe interval to 2x framerate: `-g 60` for 30fps
- Test your stream locally first with `ffplay rtmp://localhost/live/stream`
- Monitor dropped frames in FFmpeg output -- increase `-bufsize` if needed
- For production streams, use a local RTMP server (nginx-rtmp) as an intermediary

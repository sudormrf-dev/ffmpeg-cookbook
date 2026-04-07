"""Python wrapper for common FFmpeg operations."""
from __future__ import annotations

import re
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

_ALLOWED_AUDIO_CODECS = frozenset({"aac", "mp3", "flac", "pcm_s16le", "opus", "vorbis"})
_BITRATE_RE = re.compile(r"^\d+k$")


@dataclass
class FFmpegResult:
    """Result of an FFmpeg operation."""

    success: bool
    output_path: Path | None
    duration_seconds: float
    command: list[str]
    stderr: str = ""


def _run_ffmpeg(cmd: list[str]) -> FFmpegResult:
    """Execute an FFmpeg command and return structured result.

    Args:
        cmd: FFmpeg command as list of strings.

    Returns:
        FFmpegResult with success status and timing.
    """
    start = time.perf_counter()
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    elapsed = time.perf_counter() - start
    output_path = None
    for i, arg in enumerate(cmd):
        if arg == "-y" or arg.startswith("-"):
            continue
        if i > 0 and not cmd[i - 1].startswith("-"):
            output_path = Path(arg)
    return FFmpegResult(
        success=result.returncode == 0,
        output_path=output_path,
        duration_seconds=round(elapsed, 3),
        command=cmd,
        stderr=result.stderr[:500],
    )


def compress_video(
    input_path: Path,
    output_path: Path,
    crf: int = 23,
    use_gpu: bool = False,
) -> FFmpegResult:
    """Compress video with H.264 encoding.

    Args:
        input_path: Path to input video file.
        output_path: Path for output video file.
        crf: Constant Rate Factor (0-51, lower = better quality).
        use_gpu: Use NVENC hardware acceleration if available.

    Returns:
        FFmpegResult with success status and output path.
    """
    if not (0 <= crf <= 51):
        raise ValueError(f"crf must be between 0 and 51, got {crf}")
    if use_gpu:
        cmd = [
            "ffmpeg", "-y", "-i", str(input_path),
            "-c:v", "h264_nvenc", "-preset", "p4",
            "-rc", "constqp", "-qp", str(crf),
            "-c:a", "copy", str(output_path),
        ]
    else:
        cmd = [
            "ffmpeg", "-y", "-i", str(input_path),
            "-c:v", "libx264", "-crf", str(crf),
            "-preset", "medium", "-c:a", "copy",
            str(output_path),
        ]
    return _run_ffmpeg(cmd)


def extract_audio(
    input_path: Path,
    output_path: Path,
    codec: str = "aac",
    bitrate: str = "192k",
) -> FFmpegResult:
    """Extract audio track from video file.

    Args:
        input_path: Path to input video file.
        output_path: Path for output audio file.
        codec: Audio codec (aac, mp3, flac, pcm_s16le).
        bitrate: Audio bitrate (e.g., '128k', '192k', '320k').

    Returns:
        FFmpegResult with success status and output path.
    """
    if codec not in _ALLOWED_AUDIO_CODECS:
        raise ValueError(f"Unsupported codec '{codec}'. Allowed: {sorted(_ALLOWED_AUDIO_CODECS)}")
    if not _BITRATE_RE.match(bitrate):
        raise ValueError(f"Invalid bitrate '{bitrate}'. Expected format: '192k', '320k', etc.")
    cmd = [
        "ffmpeg", "-y", "-i", str(input_path),
        "-vn", "-c:a", codec, "-b:a", bitrate,
        str(output_path),
    ]
    return _run_ffmpeg(cmd)


def create_gif(
    input_path: Path,
    output_path: Path,
    fps: int = 10,
    width: int = 480,
) -> FFmpegResult:
    """Create GIF from video with optimized palette.

    Args:
        input_path: Path to input video file.
        output_path: Path for output GIF file.
        fps: Frames per second for GIF.
        width: Output width in pixels (height auto-calculated).

    Returns:
        FFmpegResult with success status and output path.
    """
    if not (1 <= fps <= 60):
        raise ValueError(f"fps must be between 1 and 60, got {fps}")
    if not (1 <= width <= 3840):
        raise ValueError(f"width must be between 1 and 3840, got {width}")
    palette = output_path.with_suffix(".palette.png")
    # Generate palette
    _run_ffmpeg([
        "ffmpeg", "-y", "-i", str(input_path),
        "-vf", f"fps={fps},scale={width}:-1:flags=lanczos,palettegen",
        str(palette),
    ])
    # Create GIF with palette
    result = _run_ffmpeg([
        "ffmpeg", "-y", "-i", str(input_path), "-i", str(palette),
        "-lavfi", f"fps={fps},scale={width}:-1:flags=lanczos [x]; [x][1:v] paletteuse",
        str(output_path),
    ])
    palette.unlink(missing_ok=True)
    return result


def batch_convert(
    input_dir: Path,
    output_dir: Path,
    input_ext: str = ".avi",
    output_ext: str = ".mp4",
    crf: int = 23,
) -> list[FFmpegResult]:
    """Batch convert all videos in a directory.

    Args:
        input_dir: Directory containing input video files.
        output_dir: Directory for output files.
        input_ext: Input file extension to match.
        output_ext: Output file extension.
        crf: Constant Rate Factor for compression.

    Returns:
        List of FFmpegResult for each conversion.
    """
    if not (0 <= crf <= 51):
        raise ValueError(f"crf must be between 0 and 51, got {crf}")
    output_dir.mkdir(parents=True, exist_ok=True)
    results = []
    for f in sorted(input_dir.glob(f"*{input_ext}")):
        out = output_dir / f"{f.stem}{output_ext}"
        results.append(compress_video(f, out, crf=crf))
    return results

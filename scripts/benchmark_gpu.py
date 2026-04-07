"""Benchmark CPU vs GPU encoding performance."""
from __future__ import annotations

import subprocess
import time
from dataclasses import dataclass
from pathlib import Path


@dataclass
class BenchmarkResult:
    """Result of an encoding benchmark."""

    encoder: str
    duration_seconds: float
    fps: float
    output_size_mb: float


def check_nvenc_available() -> bool:
    """Check if NVENC hardware encoding is available.

    Returns:
        True if NVENC is available, False otherwise.
    """
    try:
        result = subprocess.run(
            ["ffmpeg", "-encoders"],
            capture_output=True, text=True, timeout=10,
        )
        return "h264_nvenc" in result.stdout
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


def run_benchmark(
    input_path: Path,
    output_dir: Path,
) -> list[BenchmarkResult]:
    """Run CPU vs GPU encoding benchmark.

    Args:
        input_path: Path to test video file.
        output_dir: Directory for benchmark output files.

    Returns:
        List of BenchmarkResult for each encoder tested.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    results: list[BenchmarkResult] = []

    encoders = [("libx264", "cpu"), ("h264_nvenc", "gpu")]
    for encoder, label in encoders:
        if label == "gpu" and not check_nvenc_available():
            continue
        out = output_dir / f"bench_{label}.mp4"
        cmd = [
            "ffmpeg", "-y", "-i", str(input_path),
            "-c:v", encoder, "-preset", "medium" if label == "cpu" else "p4",
            "-an", str(out),
        ]
        start = time.perf_counter()
        subprocess.run(cmd, capture_output=True, timeout=300)
        elapsed = time.perf_counter() - start
        size_mb = out.stat().st_size / (1024 * 1024) if out.exists() else 0
        results.append(BenchmarkResult(
            encoder=encoder,
            duration_seconds=round(elapsed, 2),
            fps=0.0,
            output_size_mb=round(size_mb, 2),
        ))

    return results

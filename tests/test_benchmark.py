"""Tests for benchmark module."""
from unittest.mock import patch, MagicMock
from scripts.benchmark_gpu import check_nvenc_available, BenchmarkResult


def test_check_nvenc_not_found():
    with patch("scripts.benchmark_gpu.subprocess.run", side_effect=FileNotFoundError):
        assert check_nvenc_available() is False


def test_check_nvenc_available():
    with patch("scripts.benchmark_gpu.subprocess.run") as mock:
        mock.return_value = MagicMock(stdout="h264_nvenc")
        assert check_nvenc_available() is True


def test_benchmark_result_dataclass():
    r = BenchmarkResult(encoder="libx264", duration_seconds=5.0, fps=30.0, output_size_mb=10.5)
    assert r.encoder == "libx264"

"""Tests for FFmpeg wrapper (mocked -- no real FFmpeg needed)."""
import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock
from scripts.ffmpeg_wrapper import (
    compress_video,
    extract_audio,
    create_gif,
    batch_convert,
    FFmpegResult,
)


@pytest.fixture
def mock_subprocess():
    with patch("scripts.ffmpeg_wrapper.subprocess.run") as mock:
        mock.return_value = MagicMock(returncode=0, stderr="", stdout="")
        yield mock


def test_compress_video_cpu(mock_subprocess, tmp_path):
    result = compress_video(tmp_path / "in.mp4", tmp_path / "out.mp4", crf=23)
    assert result.success is True
    assert mock_subprocess.called
    cmd = mock_subprocess.call_args[0][0]
    assert "libx264" in cmd
    assert "-crf" in cmd


def test_compress_video_gpu(mock_subprocess, tmp_path):
    result = compress_video(tmp_path / "in.mp4", tmp_path / "out.mp4", use_gpu=True)
    assert result.success is True
    cmd = mock_subprocess.call_args[0][0]
    assert "h264_nvenc" in cmd


def test_extract_audio(mock_subprocess, tmp_path):
    result = extract_audio(tmp_path / "in.mp4", tmp_path / "out.mp3", codec="mp3")
    assert result.success is True
    cmd = mock_subprocess.call_args[0][0]
    assert "-vn" in cmd
    assert "mp3" in cmd


def test_create_gif(mock_subprocess, tmp_path):
    result = create_gif(tmp_path / "in.mp4", tmp_path / "out.gif", fps=15, width=320)
    assert result.success is True
    assert mock_subprocess.call_count == 2  # palette + gif


def test_compress_video_failure(tmp_path):
    with patch("scripts.ffmpeg_wrapper.subprocess.run") as mock:
        mock.return_value = MagicMock(returncode=1, stderr="error", stdout="")
        result = compress_video(tmp_path / "in.mp4", tmp_path / "out.mp4")
        assert result.success is False


def test_ffmpeg_result_dataclass():
    r = FFmpegResult(success=True, output_path=Path("out.mp4"), duration_seconds=1.5, command=["ffmpeg"])
    assert r.success is True
    assert r.duration_seconds == 1.5


def test_extract_audio_aac(mock_subprocess, tmp_path):
    extract_audio(tmp_path / "in.mp4", tmp_path / "out.aac")
    cmd = mock_subprocess.call_args[0][0]
    assert "aac" in cmd


def test_batch_convert_empty(mock_subprocess, tmp_path):
    (tmp_path / "input").mkdir()
    results = batch_convert(tmp_path / "input", tmp_path / "output")
    assert results == []


def test_batch_convert_with_files(mock_subprocess, tmp_path):
    (tmp_path / "input").mkdir()
    (tmp_path / "input" / "a.avi").touch()
    (tmp_path / "input" / "b.avi").touch()
    results = batch_convert(tmp_path / "input", tmp_path / "output")
    assert len(results) == 2


def test_compress_default_crf(mock_subprocess, tmp_path):
    compress_video(tmp_path / "i.mp4", tmp_path / "o.mp4")
    cmd = mock_subprocess.call_args[0][0]
    assert "23" in cmd


def test_compress_invalid_crf(tmp_path):
    with pytest.raises(ValueError, match="crf must be between"):
        compress_video(tmp_path / "i.mp4", tmp_path / "o.mp4", crf=99)


def test_extract_audio_invalid_codec(tmp_path):
    with pytest.raises(ValueError, match="Unsupported codec"):
        extract_audio(tmp_path / "i.mp4", tmp_path / "o.mp3", codec="; rm -rf /")


def test_extract_audio_invalid_bitrate(tmp_path):
    with pytest.raises(ValueError, match="Invalid bitrate"):
        extract_audio(tmp_path / "i.mp4", tmp_path / "o.mp3", codec="mp3", bitrate="DROP TABLE")


def test_create_gif_invalid_fps(tmp_path):
    with pytest.raises(ValueError, match="fps must be between"):
        create_gif(tmp_path / "i.mp4", tmp_path / "o.gif", fps=0)


def test_create_gif_invalid_width(tmp_path):
    with pytest.raises(ValueError, match="width must be between"):
        create_gif(tmp_path / "i.mp4", tmp_path / "o.gif", width=0)


def test_batch_convert_invalid_crf(tmp_path):
    with pytest.raises(ValueError, match="crf must be between"):
        batch_convert(tmp_path / "input", tmp_path / "output", crf=-1)

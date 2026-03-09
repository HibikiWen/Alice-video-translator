"""从视频中提取音频（WAV），供 Whisper 使用。依赖系统已安装 ffmpeg。"""
import os
import shutil
import subprocess
import tempfile
from pathlib import Path


def _find_ffmpeg() -> str:
    """返回 ffmpeg 可执行路径；若未找到则抛出说明性错误。"""
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    # Homebrew 常见路径（未加入 PATH 时）
    for path in ("/opt/homebrew/bin/ffmpeg", "/usr/local/bin/ffmpeg"):
        if os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    raise FileNotFoundError(
        "未找到 ffmpeg。请先安装并确保在 PATH 中，例如：\n"
        "  macOS: brew install ffmpeg\n"
        "  安装后若仍报错，可在终端执行 which ffmpeg 确认路径。"
    )


def extract_audio(
    video_path: str,
    sample_rate: int = 16000,
    channels: int = 1,
    output_path: str | None = None,
) -> str:
    """
    使用 ffmpeg 从视频提取单声道 16kHz WAV。
    若未指定 output_path，则写入临时文件，调用方需自行删除。
    返回生成的 WAV 文件路径。
    """
    video_path = Path(video_path).resolve()
    if not video_path.exists():
        raise FileNotFoundError(f"视频文件不存在: {video_path}")

    if output_path is None:
        fd, output_path = tempfile.mkstemp(suffix=".wav")
        os.close(fd)
    output_path = Path(output_path).resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    ffmpeg_exe = _find_ffmpeg()
    cmd = [
        ffmpeg_exe,
        "-y",
        "-i", str(video_path),
        "-vn",
        "-acodec", "pcm_s16le",
        "-ar", str(sample_rate),
        "-ac", str(channels),
        str(output_path),
    ]
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=600,
    )
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg 提取音频失败: {result.stderr}")

    return str(output_path)

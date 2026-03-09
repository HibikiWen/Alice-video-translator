"""将带时间戳的片段写入 SRT / VTT 字幕文件。"""


def _format_srt_time(seconds: float) -> str:
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = int((seconds % 1) * 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _format_vtt_time(seconds: float) -> str:
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = int((seconds % 1) * 1000)
    return f"{h:02d}:{m:02d}:{s:02d}.{ms:03d}"


def segments_to_srt(segments: list[tuple[float, float, str]]) -> str:
    """[(start, end, text), ...] -> SRT 字符串。"""
    lines = []
    for i, (start, end, text) in enumerate(segments, 1):
        if not text:
            continue
        lines.append(str(i))
        lines.append(f"{_format_srt_time(start)} --> {_format_srt_time(end)}")
        lines.append(text.replace("\n", " "))
        lines.append("")
    return "\n".join(lines)


def segments_to_vtt(segments: list[tuple[float, float, str]]) -> str:
    """[(start, end, text), ...] -> VTT 字符串。"""
    lines = ["WEBVTT", ""]
    for start, end, text in segments:
        if not text:
            continue
        lines.append(f"{_format_vtt_time(start)} --> {_format_vtt_time(end)}")
        lines.append(text.replace("\n", " "))
        lines.append("")
    return "\n".join(lines)


def write_srt(path: str, segments: list[tuple[float, float, str]]) -> None:
    """将片段写入 SRT 文件（UTF-8）。"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(segments_to_srt(segments))


def write_vtt(path: str, segments: list[tuple[float, float, str]]) -> None:
    """将片段写入 VTT 文件（UTF-8）。"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(segments_to_vtt(segments))

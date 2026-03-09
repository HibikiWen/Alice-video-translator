"""使用 openai-whisper 对音频进行语音识别，返回带时间戳的片段。"""
from dataclasses import dataclass

import whisper


@dataclass
class Segment:
    start: float
    end: float
    text: str


def transcribe(
    audio_path: str,
    model_size: str = "base",
    device: str = "cpu",
    compute_type: str = "int8",  # 为兼容原有配置参数，实际在 openai-whisper 中不会使用
    language: str | None = None,
) -> tuple[list[Segment], str]:
    """
    使用 openai-whisper 转录音频，返回 (片段列表, 检测到的语言代码)。

    - model_size: tiny / base / small / medium / large
    - device: "cpu" 或 "cuda"
    - language: None 表示自动检测，否则使用指定语言代码（如 "ja"）
    """
    model = whisper.load_model(model_size, device=device)

    # language=None 表示自动检测；指定时可略微提升准确率和速度
    result = model.transcribe(
        audio_path,
        language=language,
        task="transcribe",
        verbose=False,
    )

    detected_lang = result.get("language") or (language or "en")

    segs: list[Segment] = []
    for seg in result.get("segments", []):
        text = (seg.get("text") or "").strip()
        if not text:
            continue
        start = float(seg.get("start", 0.0))
        end = float(seg.get("end", start))
        segs.append(Segment(start=start, end=end, text=text))

    return segs, detected_lang


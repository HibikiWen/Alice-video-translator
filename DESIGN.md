# 本地自动视频翻译系统 - 设计说明

## 目标

- 上传视频 → 自动语音识别（ASR）→ 翻译 → 输出字幕文件（SRT/VTT）
- **全部在本地运行**，无需联网、无需 API Key

## 系统架构

```
┌─────────────┐    ┌──────────────┐    ┌─────────────┐    ┌──────────────┐    ┌─────────────┐
│  视频输入   │ -> │ 提取音频     │ -> │ 语音识别    │ -> │ 文本翻译     │ -> │ 字幕文件    │
│  (mp4/mkv…) │    │ (ffmpeg)     │    │ (Whisper)   │    │ (本地模型)   │    │ (SRT/VTT)   │
└─────────────┘    └──────────────┘    └─────────────┘    └──────────────┘    └─────────────┘
```

## 技术选型（纯本地）

| 环节     | 方案                | 说明 |
|----------|---------------------|------|
| 音视频处理 | **ffmpeg**          | 从视频提取 WAV/16kHz 单声道，便于 ASR |
| 语音识别   | **openai-whisper**  | 本地 Whisper（官方实现），带时间戳片段，避免 ctranslate2 崩溃问题 |
| 翻译       | **transformers + NLLB/MarianMT** 或 **Ollama** | 可选：轻量 Marian 模型（如 opus-mt）或 NLLB-200；或本地 LLM 做翻译 |
| 字幕输出   | 自写逻辑            | 按片段时间戳生成 SRT/VTT |

## 目录结构

```
video-translator/
├── DESIGN.md           # 本设计文档
├── README.md           # 使用说明
├── requirements.txt    # Python 依赖
├── config.yaml         # 可选的运行时配置（语言、模型名等）
├── main.py             # 命令行入口
├── src/
│   ├── __init__.py
│   ├── audio.py        # 用 ffmpeg 提取音频
│   ├── transcribe.py   # faster-whisper 转录
│   ├── translate.py    # 本地翻译（Marian/NLLB 或 Ollama）
│   └── subtitles.py    # 生成 SRT/VTT
└── output/             # 默认输出目录（可配置）
```

## 数据流

1. **输入**: 视频路径（本地文件）
2. **audio.py**: 调用 ffmpeg，输出临时 WAV（例如 16kHz 单声道）
3. **transcribe.py**: 用 openai-whisper 转录音频 → `List[{start, end, text}]`
4. **translate.py**: 按片段或合并句子翻译（保持与片段对应，便于对齐字幕）
5. **subtitles.py**: 将 (start, end, 翻译文本) 写成 SRT/VTT
6. **输出**: 同名的 `.srt` / `.vtt` 及可选的原文 `.srt`

## 依赖与环境

- **Python**: 3.10+
- **ffmpeg**: 需在系统 PATH 中（`brew install ffmpeg`）
- **CUDA 可选**: 有 NVIDIA GPU 时，faster-whisper 与 PyTorch 可用 GPU 加速

## 可配置项（config.yaml 示例）

- `source_language`: 源语言（留空则自动检测）
- `target_language`: 目标语言（如 zh, en）
- `whisper_model`: 如 `base`, `small`, `medium`, `large-v3`
- `whisper_device`: `cpu` / `cuda`
- `translate_model`: 如 `Helsinki-NLP/opus-mt-en-zh` 或 NLLB 模型名
- `output_dir`: 字幕输出目录
- `keep_original_subtitles`: 是否同时输出原文字幕

## 扩展方向

- 支持批量视频、目录遍历
- 支持「仅转录不翻译」模式
- 可选：用 VAD 做静音检测，减少误识别
- 可选：本地 LLM（Ollama）做翻译以更好处理口语、俚语

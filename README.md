# 本地自动视频翻译系统

将视频上传后，自动识别语音并翻译，输出字幕文件（SRT/VTT），**全部在本地运行**，无需 API Key。

## 流程

1. **提取音频**：用 ffmpeg 从视频中抽出 16kHz 单声道 WAV  
2. **语音识别**：openai-whisper 转写，得到带时间戳的片段  
3. **翻译**：本地 MarianMT 模型（如英→中、日→中链式）  
4. **输出**：生成 `视频名_translated.srt` / `.vtt`，可选保留 `_original.srt`

## 环境准备

- **Python 3.10 / 3.11 / 3.12**（PyTorch 暂不支持 3.13、3.14，若用系统自带的 3.14 需先安装 3.12）
- **ffmpeg**（必须）：`brew install ffmpeg`
- 可选：NVIDIA GPU + CUDA，可加速 Whisper 与翻译

## 安装

```bash
cd video-translator
# 若系统默认是 Python 3.14，请用 3.12 创建虚拟环境，例如：
# python3.12 -m venv .venv  或  py -3.12 -m venv .venv
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

首次运行会自动下载 Whisper 与翻译模型（需联网，Whisper 从 openai 公共模型源下载，翻译模型从 Hugging Face 或镜像下载），之后可完全离线。

## 配置

复制并编辑 `config.yaml`：

- `source_language`：留空自动检测
- `target_language`：目标语言（如 `zh`, `en`）
- `whisper_model`：`tiny` / `base` / `small` / `medium` / `large-v3`，CPU 建议 `base` 或 `small`
- `whisper_device`：`cpu` 或 `cuda`
- `translate_model`：如 `Helsinki-NLP/opus-mt-en-zh`（英→中），其他语向见 [Helsinki-NLP](https://huggingface.co/Helsinki-NLP)
- `keep_original_subtitles`：是否同时输出原文字幕

## 使用

```bash
# 转录 + 翻译，输出到 config 中的 output_dir
python main.py /path/to/video.mp4

# 指定输出目录
python main.py /path/to/video.mp4 -o ./my_subtitles

# 仅转录，不翻译
python main.py /path/to/video.mp4 --no-translate

# 只输出 SRT
python main.py /path/to/video.mp4 --format srt

# 使用指定配置文件
python main.py /path/to/video.mp4 -c my_config.yaml
```

## 目录结构

```
video-translator/
├── main.py           # 入口
├── config.yaml       # 配置
├── requirements.txt
├── DESIGN.md         # 设计说明
├── src/
│   ├── audio.py      # 提取音频
│   ├── transcribe.py # Whisper 转录
│   ├── translate.py  # 本地翻译
│   └── subtitles.py  # SRT/VTT 生成
└── output/           # 默认输出目录
```

## 说明

- 首次运行会从 Hugging Face 下载 Whisper 与 Marian 模型，请保证网络畅通。  
- 翻译模型按语向选择，例如中→英可改为 `Helsinki-NLP/opus-mt-zh-en`。  
- 若需更多语言或更好翻译质量，可后续接入本地 Ollama 等大模型做翻译（见 DESIGN.md 扩展方向）。

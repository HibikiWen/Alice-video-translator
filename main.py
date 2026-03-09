#!/usr/bin/env python3
"""
本地视频翻译：视频 -> 提取音频 -> 语音识别 -> 翻译 -> 输出 SRT/VTT 字幕。
全部在本地运行，无需 API。
"""
from pathlib import Path

import click
import yaml

from src.audio import extract_audio
from src.transcribe import transcribe, Segment
from src.translate import translate_segments
from src.subtitles import write_srt, write_vtt


def load_config(config_path: str | None) -> dict:
    if config_path and Path(config_path).exists():
        with open(config_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    return {}


@click.command()
@click.argument("video_path", type=click.Path(exists=True, path_type=Path))
@click.option(
    "--config", "-c",
    type=click.Path(path_type=Path),
    default="config.yaml",
    help="配置文件路径",
)
@click.option(
    "--output-dir", "-o",
    type=click.Path(path_type=Path),
    default=None,
    help="字幕输出目录（默认与 config 或 ./output 一致）",
)
@click.option(
    "--no-translate",
    is_flag=True,
    help="仅转录，不翻译；输出原文字幕",
)
@click.option(
    "--format", "fmt",
    type=click.Choice(["srt", "vtt", "both"]),
    default="both",
    help="输出字幕格式",
)
def run(
    video_path: Path,
    config: Path,
    output_dir: Path | None,
    no_translate: bool,
    fmt: str,
):
    """对 VIDEO_PATH 进行语音识别并（可选）翻译，输出字幕文件。"""
    cfg = load_config(str(config))
    out_dir = Path(output_dir or cfg.get("output_dir", "output"))
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. 提取音频
    click.echo("正在提取音频...")
    sample_rate = cfg.get("sample_rate", 16000)
    channels = cfg.get("channels", 1)
    temp_wav = None
    try:
        wav_path = extract_audio(
            str(video_path),
            sample_rate=sample_rate,
            channels=channels,
        )
        temp_wav = wav_path
    except FileNotFoundError as e:
        click.echo(str(e), err=True)
        raise click.Abort()
    except Exception as e:
        click.echo(f"提取音频失败: {e}", err=True)
        raise click.Abort()

    try:
        # 2. 语音识别
        click.echo("正在语音识别（Whisper）...")
        model_size = cfg.get("whisper_model", "base")
        device = cfg.get("whisper_device", "cpu")
        compute_type = cfg.get("whisper_compute_type", "int8")
        src_lang = cfg.get("source_language") or None
        if src_lang == "":
            src_lang = None

        segments, detected_lang = transcribe(
            wav_path,
            model_size=model_size,
            device=device,
            compute_type=compute_type,
            language=src_lang,
        )
        click.echo(f"检测语言: {detected_lang}，共 {len(segments)} 个片段。")

        # 片段格式 (start, end, text)
        seg_tuples = [(s.start, s.end, s.text) for s in segments]

        # 3. 翻译（可选）
        if no_translate:
            translated = [(s[0], s[1], s[2], s[2]) for s in seg_tuples]
        else:
            click.echo("正在翻译...")
            trans_model = cfg.get("translate_model", "Helsinki-NLP/opus-mt-en-zh")
            translated = translate_segments(
                [(s.start, s.end, s.text) for s in segments],
                model_name=trans_model,
            )

        # 4. 输出字幕
        base_name = video_path.stem
        out_trans = [(s[0], s[1], s[3]) for s in translated]  # start, end, 目标语
        out_orig = [(s[0], s[1], s[2]) for s in translated]   # start, end, 原文

        def write_out(segments_list: list, name_suffix: str):
            p_srt = out_dir / f"{base_name}{name_suffix}.srt"
            p_vtt = out_dir / f"{base_name}{name_suffix}.vtt"
            if fmt in ("srt", "both"):
                write_srt(str(p_srt), segments_list)
                click.echo(f"已写入: {p_srt}")
            if fmt in ("vtt", "both"):
                write_vtt(str(p_vtt), segments_list)
                click.echo(f"已写入: {p_vtt}")

        write_out(out_trans, "_translated")
        if cfg.get("keep_original_subtitles", True) and not no_translate:
            write_out(out_orig, "_original")
    finally:
        if temp_wav and Path(temp_wav).exists():
            Path(temp_wav).unlink(missing_ok=True)

    click.echo("完成。")


if __name__ == "__main__":
    run()

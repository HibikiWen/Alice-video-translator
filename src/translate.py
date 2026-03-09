"""使用本地 Hugging Face 翻译模型（如 MarianMT）对文本列表进行翻译。"""
from transformers import MarianMTModel, MarianTokenizer


def get_translator(model_name: str):
    """加载 Marian 模型与分词器，返回 (tokenizer, model)。"""
    tokenizer = MarianTokenizer.from_pretrained(model_name)
    model = MarianMTModel.from_pretrained(model_name)
    return tokenizer, model


def translate_batch(
    texts: list[str],
    model_name: str,
    tokenizer=None,
    model=None,
    max_length: int = 512,
) -> list[str]:
    """
    翻译一批文本。可传入已加载的 tokenizer/model 避免重复加载。
    """
    if tokenizer is None or model is None:
        tokenizer, model = get_translator(model_name)

    if not texts:
        return []

    translated = model.generate(
        **tokenizer(
            texts,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=max_length,
        ).to(model.device)
    )
    return [
        tokenizer.decode(t, skip_special_tokens=True)
        for t in translated
    ]


def translate_segments(
    segments: list[tuple[float, float, str]],
    model_name: str | list[str],
    batch_size: int = 8,
) -> list[tuple[float, float, str, str]]:
    """
    输入: [(start, end, text), ...]
    输出: [(start, end, original_text, translated_text), ...]

    model_name 可以是单个模型名，或模型名列表（链式翻译，如日→英→中）。
    """
    if not segments:
        return []

    models = [model_name] if isinstance(model_name, str) else model_name
    if not models:
        return [(s[0], s[1], s[2], s[2]) for s in segments]

    # 当前要翻译的文本：初始为原文
    current_texts = [s[2] for s in segments]
    for one_model in models:
        tokenizer, model = get_translator(one_model)
        next_texts = []
        for i in range(0, len(current_texts), batch_size):
            batch = current_texts[i : i + batch_size]
            trans = translate_batch(batch, one_model, tokenizer=tokenizer, model=model)
            next_texts.extend(t.strip() for t in trans)
        current_texts = next_texts

    return [
        (segments[i][0], segments[i][1], segments[i][2], current_texts[i])
        for i in range(len(segments))
    ]

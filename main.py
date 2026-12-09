def clean(text):
    text = html.unescape(text)
    text = re.sub(
        r"</?[A-Za-z][A-Za-z0-9]*(?:\s+[^<>]*?)?\s*/?>",
        " ", text
    )
    return " ".join(text.split())
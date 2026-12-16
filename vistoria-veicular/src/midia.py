"""Valida e reduz imagens recebidas pela interface antes do envio multimodal."""
import base64
import io
from pathlib import Path
from PIL import Image, ImageOps, UnidentifiedImageError
from src.config import LADO_MAXIMO, LIMITE_FOTOS, LIMITE_MB

TIPOS = {".jpg", ".jpeg", ".png", ".webp"}

def preparar_uploads(uploads):
    """Recebe uploads do Streamlit; devolve [(nome, data_uri)] ou lança ValueError."""
    if not uploads:
        raise ValueError("Envie pelo menos uma foto.")
    if len(uploads) > LIMITE_FOTOS:
        raise ValueError(f"Envie no máximo {LIMITE_FOTOS} fotos por vistoria.")
    resultado = []
    for indice, arquivo in enumerate(uploads, start=1):
        nome_original = Path(arquivo.name).name[:120]
        if Path(nome_original).suffix.lower() not in TIPOS:
            raise ValueError(f"Formato não aceito em {nome_original}. Use JPG, PNG ou WEBP.")
        # O nome original pode conter dados pessoais; o provedor recebe apenas um rótulo neutro.
        nome = f"Foto {indice:02d}.jpg"
        bruto = arquivo.getvalue()
        if len(bruto) > LIMITE_MB * 1024 * 1024:
            raise ValueError(f"{nome_original} excede o limite de {LIMITE_MB} MB.")
        try:
            imagem = Image.open(io.BytesIO(bruto))
            imagem = ImageOps.exif_transpose(imagem).convert("RGB")
            imagem.thumbnail((LADO_MAXIMO, LADO_MAXIMO))
        except (UnidentifiedImageError, OSError, ValueError) as erro:
            raise ValueError(f"Não foi possível ler {nome_original}. Verifique se o arquivo é uma imagem válida.") from erro
        buffer = io.BytesIO()
        imagem.save(buffer, format="JPEG", quality=85, optimize=True)
        codificada = base64.b64encode(buffer.getvalue()).decode("ascii")
        resultado.append((nome, f"data:image/jpeg;base64,{codificada}"))
    return resultado

"""Carrega configurações sem segredos embutidos no código."""
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").strip() or None
MODELO_VISAO = os.getenv("VISION_MODEL", "gpt-4o-mini").strip()
PRECO_ENTRADA_1M = float(os.getenv("PRICE_INPUT_USD_PER_1M", "0") or 0)
PRECO_SAIDA_1M = float(os.getenv("PRICE_OUTPUT_USD_PER_1M", "0") or 0)
LIMITE_FOTOS = int(os.getenv("MAX_PHOTOS", "10"))
LIMITE_MB = int(os.getenv("MAX_IMAGE_MB", "12"))
LADO_MAXIMO = int(os.getenv("IMAGE_MAX_SIDE", "1600"))
CONFIDENCIA_MINIMA = float(os.getenv("CONFIDENCE_REVIEW_THRESHOLD", "0.6"))

if PRECO_ENTRADA_1M < 0 or PRECO_SAIDA_1M < 0:
    raise ValueError("Os preços configurados não podem ser negativos.")
if not 0 <= CONFIDENCIA_MINIMA <= 1:
    raise ValueError("CONFIDENCE_REVIEW_THRESHOLD deve estar entre 0 e 1.")

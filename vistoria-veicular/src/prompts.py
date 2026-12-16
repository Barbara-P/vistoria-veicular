"""Carrega prompts versionados que direcionam validação e análise visual."""
from pathlib import Path

PASTA = Path(__file__).resolve().parents[1] / "prompts"

def carregar_prompt(nome: str) -> str:
    """Lê um prompt Markdown da pasta prompts/ e devolve seu texto."""
    caminho = PASTA / f"{nome}.md"
    if not caminho.is_file():
        raise FileNotFoundError(f"Prompt não encontrado: {nome}")
    return caminho.read_text(encoding="utf-8")

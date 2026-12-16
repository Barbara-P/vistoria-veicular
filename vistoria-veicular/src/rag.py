"""RAG lexical local: recupera critérios curtos do checklist sem enviar documentos à API."""
import re
from pathlib import Path

ARQUIVO = Path(__file__).resolve().parents[1] / "dados" / "checklist.md"

def _tokens(texto):
    """Normaliza tokens e remove palavras funcionais que distorcem a relevância lexical."""
    stopwords = {"a", "ao", "as", "com", "da", "das", "de", "do", "dos", "e", "em", "na", "nas", "no", "nos", "o", "os", "para", "por", "que", "sem", "um", "uma"}
    tokens = set()
    for token in re.findall(r"[a-zà-ÿ0-9]+", texto.lower()):
        if len(token) > 4 and token.endswith("s"):
            token = token[:-1]
        if token and token not in stopwords:
            tokens.add(token)
    return tokens

def carregar_checklist():
    """Lê os registros [Cxx] do checklist local como documentos recuperáveis."""
    itens = []
    for linha in ARQUIVO.read_text(encoding="utf-8").splitlines():
        if linha.startswith("[") and "]" in linha:
            codigo, resto = linha.split("]", 1)
            partes = resto.strip().split(" | ", 2)
            if len(partes) == 3:
                itens.append({"id": codigo.strip("["), "titulo": partes[0], "texto": partes[1], "fonte": partes[2]})
    return itens

def recuperar(consulta, k=2):
    """Retorna os k critérios mais relacionados por sobreposição lexical determinística."""
    termos = _tokens(consulta)
    pontuados = []
    for item in carregar_checklist():
        candidatos = _tokens(item["titulo"] + " " + item["texto"])
        score = len(termos & candidatos)
        if score:
            pontuados.append((score, item))
    pontuados.sort(key=lambda x: (-x[0], x[1]["id"]))
    return [item for _, item in pontuados[:k]]

def criterio_para_avaria(avaria):
    """Gera critério e fonte para um achado; recupera um trecho, sem inferir aprovação legal."""
    texto = f"{avaria.tipo} {avaria.regiao} {avaria.descricao}".lower()
    if any(palavra in texto for palavra in ("pneu", "pneus", "roda", "rodas")):
        encontrados = [item for item in carregar_checklist() if item["id"] == "C05"]
    elif any(palavra in texto for palavra in ("vidro", "vidros", "para-brisa", "parabrisa", "parabrisa")):
        encontrados = [item for item in carregar_checklist() if item["id"] == "C07"]
    elif any(palavra in texto for palavra in ("farol", "faróis", "iluminação", "luz", "lanterna")):
        codigo = "C04" if "traseir" in texto or "lanterna" in texto else "C03"
        encontrados = [item for item in carregar_checklist() if item["id"] == codigo]
    elif "para-choque" in texto or "parachoque" in texto:
        encontrados = [item for item in carregar_checklist() if item["id"] == "C06"]
    else:
        encontrados = recuperar(texto, k=1)
    if not encontrados:
        encontrados = recuperar(avaria.regiao, k=1)
    if not encontrados:
        return None, None
    item = encontrados[0]
    return f"[{item['id']}] {item['texto']}", f"[{item['id']}] {item['fonte']}"

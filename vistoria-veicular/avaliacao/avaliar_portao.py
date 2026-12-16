"""Avalia regras determinísticas do portão (não mede acurácia do modelo de visão)."""
import json
from pathlib import Path
from src.esquemas import ResultadoValidacao, ValidacaoFoto
from src.validacao import avaliar_portao

ARQUIVO = Path(__file__).with_name("casos.json")

def executar():
    """Roda cenários representados como saídas simuladas do classificador."""
    casos = json.loads(ARQUIVO.read_text(encoding="utf-8"))
    acertos = 0
    for caso in casos:
        fotos = []
        for i, regiao in enumerate(caso["regioes"]):
            e_carro = caso["todos_sao_carros"]
            fotos.append(ValidacaoFoto(foto=f"foto_{i}.jpg", e_automovel=e_carro,
                visivel=caso["todas_visiveis"], regiao=regiao,
                problema=None if e_carro and caso["todas_visiveis"] else "foto inválida",
                como_corrigir=None if e_carro and caso["todas_visiveis"] else "refaça a foto"))
        mesmo_veiculo = caso.get("mesmo_veiculo", "sim")
        justificativa = {
            "sim": "Detalhes visuais compatíveis com o mesmo carro.",
            "nao": "As imagens mostram veículos diferentes.",
            "incerto": "Não foi possível confirmar a identidade física.",
        }[mesmo_veiculo]
        resultado = ResultadoValidacao(fotos=fotos, mesmo_veiculo=mesmo_veiculo,
                                       justificativa_consistencia=justificativa,
                                       resumo="saída simulada para teste unitário")
        aprovado, _, _ = avaliar_portao(resultado, [f"foto_{i}.jpg" for i in range(len(fotos))])
        observado = "aprovada" if aprovado else "reenvio_necessario"
        passou = observado == caso["esperado"]
        acertos += int(passou)
        print(f"{'OK' if passou else 'FALHOU'} {caso['id']} — esperado={caso['esperado']} observado={observado}: {caso['descricao']}")
    total = len(casos)
    print(f"Resultado das regras do portão: {acertos}/{total} ({acertos/total:.0%})")
    return acertos == total

if __name__ == "__main__":
    raise SystemExit(0 if executar() else 1)

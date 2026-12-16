"""Regras de negócio: não confiar somente no modelo para aprovar cobertura fotográfica."""
import re
import unicodedata
from src.esquemas import ComparacaoCampo, ComparacaoDados, DadosInformados, ResultadoValidacao, Veiculo

ESSENCIAIS = ("frente", "traseira", "lateral_esquerda", "lateral_direita")
COBERTURA = {
    "frente": {"frente"}, "traseira": {"traseira"},
    "lateral_esquerda": {"lateral_esquerda"}, "lateral_direita": {"lateral_direita"},
    "frente_lateral_esquerda": {"frente", "lateral_esquerda"},
    "frente_lateral_direita": {"frente", "lateral_direita"},
    "traseira_lateral_esquerda": {"traseira", "lateral_esquerda"},
    "traseira_lateral_direita": {"traseira", "lateral_direita"},
    "pneu": set(), "detalhe": set(), "indefinida": set(),
}

def avaliar_portao(resultado: ResultadoValidacao, nomes_esperados: list[str]):
    """Devolve (aprovado, regiões ausentes, problemas); falha fechada em divergência ou dúvida."""
    erros = []
    por_nome = {foto.foto: foto for foto in resultado.fotos}
    if len(por_nome) != len(nomes_esperados) or set(por_nome) != set(nomes_esperados):
        erros.append("A validação não corresponde a todas as fotos enviadas.")
    if resultado.mesmo_veiculo == "nao":
        erros.append("As fotos parecem mostrar veículos diferentes. Envie um novo conjunto de imagens do mesmo carro.")
    elif resultado.mesmo_veiculo == "incerto":
        erros.append("Não foi possível confirmar que todas as fotos mostram o mesmo carro. Reenvie imagens mais claras do mesmo veículo.")
    faltantes = set(ESSENCIAIS)
    for foto in resultado.fotos:
        if not foto.e_automovel:
            erros.append(f"{foto.foto}: a imagem não foi reconhecida como automóvel.")
        if not foto.visivel:
            erros.append(f"{foto.foto}: {foto.problema or 'a imagem não está suficientemente visível'}.")
        faltantes -= COBERTURA.get(foto.regiao, set())
        if not foto.e_automovel or not foto.visivel:
            dica = foto.como_corrigir or "Refaça a foto na horizontal, com boa luz, foco e o veículo inteiro visível."
            erros.append(f"Reenvio sugerido para {foto.foto}: {dica}")
    if faltantes:
        nomes = ", ".join(sorted(faltantes))
        erros.append(f"Faltam vistas essenciais: {nomes}. Envie fotos dessas regiões.")
    return not erros, sorted(faltantes), erros

def _normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]", "", texto.lower())

def _comparar_texto(campo: str, informado: str | None, estimado: str | None) -> ComparacaoCampo:
    if not informado:
        return ComparacaoCampo(campo=campo, informado=None, estimado_visualmente=estimado,
                               status="nao_informado", observacao="Nenhum dado foi informado para comparar.")
    if not estimado or not estimado.strip():
        return ComparacaoCampo(campo=campo, informado=informado, estimado_visualmente=estimado,
                               status="nao_verificavel", observacao="O modelo não conseguiu estimar este dado visualmente.")
    status = "confere" if _normalizar(informado) == _normalizar(estimado) else "divergencia"
    observacao = "Os valores informados e estimados são iguais após normalização." if status == "confere" else "O valor informado difere da estimativa visual; confira manualmente."
    return ComparacaoCampo(campo=campo, informado=informado, estimado_visualmente=estimado,
                           status=status, observacao=observacao)

def _comparar_ano(informado: int | None, estimado: str | None) -> ComparacaoCampo:
    texto_informado = str(informado) if informado is not None else None
    if informado is None:
        return ComparacaoCampo(campo="Ano", informado=None, estimado_visualmente=estimado,
                               status="nao_informado", observacao="Nenhum ano foi informado para comparar.")
    anos = [int(ano) for ano in re.findall(r"(?<!\d)(?:19|20|21)\d{2}(?!\d)", estimado or "")]
    if not anos:
        return ComparacaoCampo(campo="Ano", informado=texto_informado, estimado_visualmente=estimado,
                               status="nao_verificavel", observacao="A estimativa visual não informa um ano comparável.")
    if len(anos) == 1:
        confere = informado == anos[0]
    else:
        confere = min(anos) <= informado <= max(anos)
    status = "confere" if confere else "divergencia"
    observacao = ("O ano informado está dentro da estimativa visual." if confere
                  else "O ano informado difere do ano/intervalo estimado visualmente; confira manualmente.")
    return ComparacaoCampo(campo="Ano", informado=texto_informado, estimado_visualmente=estimado,
                           status=status, observacao=observacao)

def comparar_dados_informados(dados: DadosInformados, veiculo: Veiculo) -> ComparacaoDados:
    """Compara apenas marca/modelo/ano estimados. A placa nunca é lida ou comparada por visão."""
    placa_status = "nao_verificavel" if dados.placa else "nao_informado"
    texto_placa = ("A placa digitada não é comparável visualmente: o sistema não faz leitura de placas."
                   if dados.placa else "Nenhuma placa foi informada.")
    placa = ComparacaoCampo(campo="Placa", informado=dados.placa, estimado_visualmente=None,
                            status=placa_status, observacao=texto_placa)
    return ComparacaoDados(
        nome_marca=_comparar_texto("Nome / marca", dados.nome_carro, veiculo.marca),
        modelo=_comparar_texto("Modelo", dados.modelo, veiculo.modelo),
        ano=_comparar_ano(dados.ano, veiculo.ano_estimado),
        placa=placa,
    )

def checklist_regioes(resultado: ResultadoValidacao, avarias):
    """Monta o status visual por região; não afirma que itens ocultos ou funcionamento foram testados."""
    avaliadas = set()
    for foto in resultado.fotos:
        avaliadas |= COBERTURA.get(foto.regiao, set())
    mapa = {regiao: ("sem_avaria_aparente" if regiao in avaliadas else "nao_avaliado") for regiao in ESSENCIAIS}
    for avaria in avarias:
        texto = avaria.regiao.lower()
        if "frente" in texto or "dianteir" in texto:
            mapa["frente"] = "com_avaria"
        if "traseir" in texto:
            mapa["traseira"] = "com_avaria"
        if ("lateral" in texto or "porta" in texto) and ("esquerda" in texto or "lado esquerdo" in texto):
            mapa["lateral_esquerda"] = "com_avaria"
        if ("lateral" in texto or "porta" in texto) and ("direita" in texto or "lado direito" in texto):
            mapa["lateral_direita"] = "com_avaria"
        for regiao in ESSENCIAIS:
            if regiao.replace("_", " ") in texto or regiao in texto:
                mapa[regiao] = "com_avaria"
    return mapa

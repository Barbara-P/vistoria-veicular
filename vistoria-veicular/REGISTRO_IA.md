# Registro do uso de IA

**Projeto:** Pré-vistoria de veículos por imagens  
**Data desta revisão:** 15/12/2026  
**Integrantes:** a informar pela equipe  
**Repositório GitHub:** URL a informar pela equipe  
**Modelo configurado por padrão:** `gpt-4o-mini`, substituível por variáveis no `.env`.  
**Execução real de API registrada neste documento:** não. Os testes locais usam respostas simuladas; não medem qualidade de visão, latência ou custo real.

Este registro resume o apoio de ferramentas de IA na construção e revisão do protótipo. A equipe continua responsável por revisar o código, configurar o provedor e conferir todos os resultados da pré-vistoria.

| Etapa | Uso de assistente de IA | Decisão/revisão registrada no projeto | Sugestão rejeitada ou corrigida |
|---|---|---|---|
| Requisitos e escopo | Síntese do enunciado e da proposta de vistoria | Mantido o fluxo de fotos, validação, análise de avarias, checklist e revisão humana | Não copiar quizzes ou exercícios das práticas; exemplos servem apenas como referência |
| Arquitetura | Rascunho de módulos Streamlit, serviço, cliente, esquemas, prompts e RAG | Separadas as regras de negócio, chamadas multimodais e interface | Rejeitada a aprovação final baseada somente em texto livre do modelo |
| Entrada multimodal | Apoio para preparar imagens e montar mensagens do provedor | Tipos e tamanho são validados; orientação EXIF é corrigida; fotos são reduzidas em memória e recebem rótulos neutros | Rejeitada a gravação de nomes originais, imagens e respostas em logs |
| Identificação e privacidade | Sugestões sobre dados manuais, placas e privacidade | Marca/modelo/ano digitados são comparados com a estimativa; placa não é enviada nem lida por OCR | Rejeitada a leitura ou transcrição de placas e identificadores |
| Consistência de imagens | Apoio na formulação do critério de mesmo automóvel físico | O portão rejeita evidência de veículos diferentes e pede reenvio quando a identidade é incerta | Rejeitada a suposição de que mesma marca/modelo/cor prova ser o mesmo carro |
| Danos | Apoio para distinguir validação de foto da análise de danos | Carro visivelmente avariado não é reprovado só por isso; avarias aparentes seguem para a etapa de análise | Corrigida a interpretação de que foto com dano deveria ser inválida |
| Prompts e saída | Apoio nos prompts versionados e nos esquemas Pydantic | Mantidos `validacao_fotos_v1.md` e `analise_avarias_v1.md`; respostas estruturadas são validadas antes do uso | Rejeitada a invenção de dados não visíveis e de aprovação mecânica/oficial |
| Contexto (RAG) | Apoio na organização do checklist local | Recuperação lexical local e trechos com fonte/ID; o resultado não é apresentado como determinação legal | Rejeitada a apresentação de norma estadual como regra nacional automática |
| Segurança | Sugestões para armazenamento e registros | Chave permanece no `.env`; logs registram métricas técnicas, sem prompt, foto, resposta, placa ou nome de arquivo | Rejeitada a persistência de histórico identificável ou de dados pessoais |
| Avaliação | Apoio na construção de cenários e testes | 23 testes unitários passaram; 13/13 regras de portão passaram com respostas simuladas | Rejeitada qualquer alegação de acurácia em imagens reais com base nesses testes |
| Documentação | Apoio ao README, relatório preliminar e roteiro da demonstração | Custo mensal é explicitado como cenário hipotético; integrantes, URL e capturas reais serão inseridos quando fornecidos | Rejeitada a apresentação de preço ilustrativo como fatura ou medição do provedor |

## Evidências e limites

A última execução local reportada compilou os módulos e passou em 23 testes unitários. O avaliador `python -m avaliacao.avaliar_portao` apresentou 13/13 cenários aprovados pelas regras esperadas. Esses cenários são simulados e não contêm fotografias. Eles não medem identificação de veículos, precisão de avarias, falsos positivos ou falsos negativos.

O arquivo `.env.example` define `gpt-4o-mini` como padrão, mas não há registro de uma chamada real a esse modelo para este conjunto de dados. Gemini e Groq são alternativas documentadas, não comparações empíricas concluídas. Custos, latência e qualidade da visão devem ser registrados após uma demonstração autorizada com imagens anonimizadas e credenciais locais.

## Itens de identificação a completar

- Nomes completos dos integrantes.
- URL pública ou autorizada do repositório GitHub.
- Provedor e nome do modelo efetivamente usado na demonstração.
- Resultados de uma execução com fotos autorizadas e as capturas reais, removendo placas, rostos, credenciais e outros dados pessoais.

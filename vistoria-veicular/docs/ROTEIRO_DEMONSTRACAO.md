# Roteiro da demonstração — pré-vistoria por imagens

**Duração sugerida:** 5 a 7 minutos.  
**Estado:** preparado; a demonstração com fotos reais depende do envio das imagens autorizadas do veículo.

## Antes de apresentar

1. Instale o projeto seguindo `README.md` e teste a execução local.
2. Configure o provedor e a chave somente no arquivo `.env` da máquina de demonstração. Não mostre esse arquivo, painel de credenciais ou segredo na gravação.
3. Separe fotos anonimizadas do mesmo veículo, com frente, traseira, lateral esquerda e lateral direita. Se houver avaria visível e autorizada, escolha uma imagem que a mostre com nitidez. Cubra placas e remova rostos, documentos e números de chassi.
4. Separe outra imagem de um automóvel diferente para o caso de erro. Mantenha cobertos os identificadores pessoais.
5. Abra a aplicação e feche notificações ou outras janelas que exponham dados privados.
6. Confirme que o relatório contém os nomes dos integrantes e o link do GitHub antes de gravar a apresentação.

## Sequência de apresentação

| Tempo | Demonstração | O que explicar |
|---|---|---|
| 0:00–0:40 | Apresentar o objetivo e o problema | A ferramenta organiza uma triagem visual de fotos, não substitui vistoria presencial nem laudo oficial. |
| 0:40–1:20 | Mostrar a interface e os campos | Marca/nome, modelo, ano e placa são opcionais. A placa manual não é enviada ao modelo nem lida na imagem. |
| 1:20–2:50 | Executar o caso válido com fotos do mesmo carro | Mostrar que todas as fotos precisam ser do mesmo automóvel e cobrir as quatro vistas. Uma avaria visível não reprova a foto; a análise deve listá-la como achado. |
| 2:50–3:40 | Mostrar comparação e resultado | Apontar o que foi informado, a estimativa visual, divergências/não verificáveis, checklist e indicação de revisão humana. |
| 3:40–4:30 | Executar caso de erro com uma foto de outro carro | Mostrar a mensagem de divergência/identidade não confirmada e explicar que a análise de danos é interrompida. |
| 4:30–5:20 | Mostrar teste offline e registro | Executar os comandos abaixo. Explicar que os cenários são simulados e não equivalem à acurácia do modelo em fotos reais. |
| 5:20–6:00 | Encerrar com limitações | Reforçar que o sistema pode errar, não avalia mecânica oculta e exige conferência humana. |

## Comandos de verificação

Na raiz `vistoria-veicular/`, com `.venv` ativado:

```powershell
python -m pytest -q
python -m avaliacao.avaliar_portao
```

Resultado local esperado na versão 1.3.1: 23 testes unitários e 13/13 casos de portão. Esses comandos não fazem chamadas à API.

## Capturas para anexar ao relatório

- **Caso válido:** captura da interface com o veículo autorizado, fotos aprovadas, estimativa/comparação e avaria aparente, se houver.
- **Caso de erro:** captura da mensagem de bloqueio quando as fotos mostram veículos diferentes ou quando a identidade não pode ser confirmada.
- **Privacidade:** antes de salvar, conferir cada imagem e captura; ocultar chaves, placas legíveis, rostos, documentos e outros identificadores.

Não fabricar resultados ou apresentar resposta simulada como execução real. Se for necessário ensaiar a sequência sem provedor, identificar claramente a execução como simulação e não usar essa captura como evidência de caso real.

# Pré-vistoria de veículos por fotos

Aplicação acadêmica multimodal para gerar uma **triagem visual** de um automóvel a partir de fotografias. A interface permite informar nome/marca, modelo, ano e placa, enviar várias fotos e conferir miniaturas quadradas. O fluxo verifica se cada imagem mostra um carro visível e se todas parecem mostrar o mesmo automóvel físico; só prossegue se também houver cobertura de frente, traseira e laterais. Em seguida, estima visualmente marca/modelo/ano, compara essa estimativa aos dados informados, registra avarias aparentes e associa critérios do checklist local. A placa digitada não é lida na imagem e fica como não verificável visualmente. O resultado retorna os dados digitados e a conclusão da pré-triagem; nunca declara aprovação oficial.

> **Não é laudo oficial nem inspeção mecânica.** Uma foto não comprova funcionamento de luzes, segurança/condição de pneus, integridade oculta, autenticidade de identificação, regularidade documental ou ausência de avarias. Não envie imagens de terceiros, rostos, placas legíveis, VIN/chassi, documentos ou qualquer dado pessoal.

## O que está implementado

- Entrada de várias fotos JPG, PNG ou WEBP, com validação de formato, limite de tamanho e redução de resolução.
- Interface Streamlit em português; formulário para nome/marca, modelo, ano e placa; seleção de várias fotos; miniaturas quadradas pequenas; comparação dos dados digitados com a estimativa visual (confere, divergência, não verificável ou não informado); checklist, avarias, revisão humana e download do JSON. Métricas de API não aparecem na interface nem no laudo/JSON.
- A placa digitada fica somente na sessão local e no JSON baixado pelo usuário; não é enviada ao modelo nem ao log. Fotos podem mostrar placas, por isso cubra/desfoque a placa antes do upload.
- Portão de aprovação determinístico em Python: rejeita imagem que não seja automóvel, esteja ilegível, não corresponda ao arquivo enviado, deixe de cobrir qualquer uma das quatro vistas essenciais ou cuja identidade física não seja compatível entre todas as fotos. Se a identidade for incerta, também pede reenvio. Avaria no carro não é motivo de rejeição: fotos válidas do mesmo veículo seguem para a análise de danos.
- Saída multimodal Pydantic; prompt de validação e prompt de análise versionados em `prompts/`.
- RAG lexical local sobre checklist curado, com IDs e links de fontes. Os documentos não são enviados à API.
- Chave apenas no `.env`; cliente único com timeout, retentativas para erros transitórios e mensagens claras.
- Registro em `logs/uso.csv` de tokens, latência, modelo, etapa, status e custo estimado quando preços forem configurados. Não grava prompt, imagem, resposta, nome de arquivo ou placa.
- 13 cenários reprodutíveis do portão e testes unitários, incluindo carro com avaria aparente. Eles avaliam regras e integração local; não representam precisão do modelo visual em fotos reais.
- Roteiro de demonstração separado em `docs/ROTEIRO_DEMONSTRACAO.md`; completar com capturas reais e resultados observados antes da apresentação.

## Estrutura

```text
vistoria-veicular/
├── app/assistente.py            # interface Streamlit
├── src/                         # cliente, configuração, serviço, regras, RAG, esquemas
├── prompts/                     # prompts versionados
├── dados/checklist.md            # base local com critérios e referências
├── avaliacao/                   # 13 cenários e avaliador determinístico
├── tests/                       # testes unitários
├── docs/ROTEIRO_DEMONSTRACAO.md # sequência para apresentar caso válido e caso de erro
├── logs/                         # métricas geradas durante o uso (ignorado pelo Git)
├── .env.example                 # modelo de configuração sem chave
├── VERSION.txt                  # versão do pacote
├── requirements.txt
└── REGISTRO_IA.md
```

## Instalação no Windows com VS Code

### 1. Pré-requisitos

Instale Python 3.10 ou superior (marque **Add Python to PATH**), VS Code e a extensão **Python** da Microsoft. Para usar a análise real, obtenha uma chave de API de um provedor compatível com a API OpenAI que aceite entrada de imagem e saída JSON; consulte o preço e os limites na própria conta. A aplicação não inclui chave de API.

### 2. Abrir a pasta

1. Extraia o ZIP para uma pasta local, por exemplo `C:\Users\SeuNome\Documents\vistoria-veicular`.
2. No VS Code, escolha **File → Open Folder...** e selecione a pasta `vistoria-veicular` (a pasta que contém `README.md`).
3. Abra **Terminal → New Terminal**. Os comandos seguintes são para PowerShell, executados na raiz do projeto.

### 3. Criar e ativar ambiente virtual

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Se o PowerShell impedir a ativação, libere scripts apenas nesta janela e tente de novo:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
.\.venv\Scripts\Activate.ps1
```

Confirme que o prompt do terminal começa com `(.venv)`. No VS Code, use `Ctrl+Shift+P` → **Python: Select Interpreter** → selecione `.venv`.

### 4. Instalar dependências

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 5. Configurar API e preço

Na raiz do projeto:

```powershell
Copy-Item .env.example .env
```

Abra `.env` no VS Code e preencha `OPENAI_API_KEY`. Use `OPENAI_BASE_URL` e `VISION_MODEL` compatíveis com o provedor escolhido. O modelo precisa aceitar imagens. Consulte o provedor para confirmar o nome do modelo e o suporte a `response_format={"type":"json_object"}`. Configure `PRICE_INPUT_USD_PER_1M` e `PRICE_OUTPUT_USD_PER_1M` com os preços atuais em dólar por milhão de tokens para registro técnico em `logs/uso.csv`; as métricas não são exibidas na interface nem incluídas no JSON final. Nunca cole sua chave no código, README, screenshots, GitHub ou mensagens.

### Usar Gemini API ou Groq no lugar da OpenAI

O cliente usa a biblioteca OpenAI, mas aceita APIs compatíveis. **A variável lida pelo programa para a chave continua sendo `OPENAI_API_KEY`**, mesmo quando o valor for uma chave Gemini ou Groq. O programa não lê automaticamente `GEMINI_API_KEY` nem `GROQ_API_KEY`. Use apenas um provedor por vez no `.env`, sem aspas, e reinicie o Streamlit após editar.

**Gemini (configuração mais simples para quatro ou mais fotos):** crie uma chave da Gemini Developer API no Google AI Studio e configure:

```dotenv
OPENAI_API_KEY=COLE_AQUI_SUA_CHAVE_GEMINI
OPENAI_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
VISION_MODEL=gemini-4-hydrogen
MAX_PHOTOS=10
```

No momento em que este manual foi atualizado, a documentação da Google lista Gemini 4 Hydrogen no tier gratuito, mas os limites variam por projeto/modelo e podem mudar; confirme no AI Studio se está habilitado para sua conta. A tabela da Google também informa que o conteúdo enviado no tier gratuito pode ser usado para melhorar produtos. Portanto, use apenas fotos públicas, sintéticas ou anonimizadas; cubra placas e rostos.

**Groq (modelo de visão Qwen):** crie uma chave no GroqCloud e configure:

```dotenv
OPENAI_API_KEY=COLE_AQUI_SUA_CHAVE_GROQ
OPENAI_BASE_URL=https://api.groq.com/openai/v1
VISION_MODEL=qwen/qwen3.8-27b
MAX_PHOTOS=3
```

A documentação consultada da Groq confirma que esse modelo aceita imagem e JSON, mas permite **no máximo três imagens por requisição**. Para cobrir frente, traseira e os dois lados, envie três fotos diagonais que mostrem, em conjunto, as quatro vistas essenciais; fotos extras de detalhe não cabem nessa mesma chamada. O modelo tem preço/limites próprios no GroqCloud: verifique o painel antes de usar, pois trocar de fornecedor não significa uso ilimitado nem necessariamente gratuito.

Se continuar recebendo 429 com qualquer provedor, verifique o billing/limites e o nome do modelo na conta desse provedor. As quotas Gemini são por projeto; mudar apenas a chave sem mudar o `OPENAI_BASE_URL` e `VISION_MODEL` mantém a chamada no endpoint/modelo anterior.

### 6. Organizar as imagens

Não é necessário criar uma pasta nem salvar fotos no projeto. Na página da aplicação, escolha os arquivos diretamente no seletor. Use até 10 imagens, cada uma até 12 MB. São aceitos JPG/JPEG, PNG e WEBP. Para funcionar bem, fotografe o veículo inteiro, com boa luz, foco e sem obstruções. Envie vistas frente, traseira e laterais esquerda/direita; vistas diagonais podem cobrir frente + lateral ou traseira + lateral. Cubra ou desfoque placas antes do upload. O aplicativo reduz as imagens em memória e não mantém os arquivos após a análise.

### 7. Iniciar

Da raiz do projeto e com `.venv` ativo:

```powershell
streamlit run app/assistente.py
```

O navegador abre em `http://localhost:8501`. Para encerrar, volte ao terminal e pressione `Ctrl+C`.

### 8. Utilizar

1. Leia o aviso de privacidade e segurança.
2. Preencha nome/marca, modelo, ano e placa; os campos podem ficar em branco. O ano e a placa são validados localmente.
3. Selecione várias fotos do mesmo automóvel. As miniaturas são quadradas para caber na tela; a imagem original é processada em memória. Os rótulos Foto 01, Foto 02 etc. preservam a ordem de seleção.
4. Clique **Validar imagens e gerar resultado**.
5. Se uma imagem falhar ou faltar uma vista essencial, a aplicação interrompe o fluxo e pede novas fotos; não executa a etapa de danos.
6. Confira os dados cadastrados e o quadro **Comparação: informações digitadas × estimativa visual**. Marca, modelo e ano podem aparecer como confere ou divergência; quando a visão não permite estimar, o resultado é não verificável. A placa sempre é não verificável visualmente porque o aplicativo não lê placas. Confira também o resultado: “sem avaria aparente” ou “requer conferência humana”. Fotos aprovadas significa apenas que passaram pelo portão visual e podem seguir para análise.
7. Baixe o resultado JSON se necessário. Ele inclui a placa que você digitou; guarde/compartilhe o arquivo com cuidado. Nenhum resultado é certificado, aprovação de compra/seguro ou vistoria oficial.

**Resultado esperado:** em caso aprovado, uma tabela mostra checklist das quatro regiões e avarias aparentes (se identificadas); em caso de rejeição, aparece uma instrução de reenvio por arquivo/região. Erros de chave, cota ou conexão são apresentados sem expor o segredo.

## Testar sem chamar a API

Na raiz do projeto, com ambiente virtual ativo:

```powershell
python -m pytest -q
python -m avaliacao.avaliar_portao
```

Os treze cenários incluem vistas faltantes, ângulos diagonais, foto não automóvel, imagem não visível, pneu adicional, carros diferentes, identidade incerta e veículo com avaria visível. A saída esperada do avaliador é `13/13 (100%)`. Trata-se de avaliação de **regras determinísticas com saídas simuladas**, não de acurácia em fotos, verificação de identidade real, recall de danos nem medida de qualidade do LLM. A qualidade real deve ser avaliada com fotografias anonimizadas e rótulos revisados por humanos.

## Custos e métricas

Uma vistoria aprovada faz duas chamadas de visão: validação e análise. Uma vistoria reprovada faz somente a validação. O custo é estimado pela fórmula usada pelo provedor:

```text
custo_USD = tokens_entrada × preço_entrada_USD_por_1M / 1.000.000
          + tokens_saida × preço_saida_USD_por_1M / 1.000.000
```

As contagens reais e latências de cada etapa são gravadas em `logs/uso.csv` apenas para diagnóstico técnico e não são exibidas na tela nem incluídas no laudo/JSON. Configure a tabela de preços vigente para estimar custo nesse log. Exemplo de escala: 50 usuários × 10 vistorias por dia × 30 dias = **15.000 vistorias/mês**; se todas forem aprovadas, até 30.000 chamadas/mês. Para uma estimativa ilustrativa, suponha 5.000 tokens de entrada e 800 de saída por vistoria completa e preços de exemplo (não cotação) de US$ 0,15/M entrada e US$ 0,60/M saída: 15.000 × (5.000 × 0,15 + 800 × 0,60) / 1.000.000 = **US$ 18,45/mês**. Substitua esses preços e tokens pelos valores atuais medidos; visão pode ter tarifação por imagem/resolução diferente conforme provedor/modelo, portanto use a fatura real para confirmação.

## Arquitetura e decisões

```text
Streamlit upload
   └─ valida formato/tamanho e prepara imagens (em memória)
       └─ prompt de validação + LLM de visão → Pydantic ResultadoValidacao
               └─ regras Python: automóvel + visibilidade + mesmo carro + quatro vistas
               ├─ reprovação → pedido de reenvio; sem análise de danos
               └─ aprovação → prompt de análise + LLM de visão → Pydantic AnaliseIA
                   └─ comparação manual × estimativa + RAG local + checklist + limite de confiança
                       └─ Laudo Pydantic (sem métricas de API) → interface e download JSON
```

A integração usa um único modelo configurável para simplificar a instalação. Escolha modelo multimodal compatível com imagens e JSON. Não há comparação experimental de provedores incluída, pois custos, modelos e quotas dependem da chave/conta da pessoa que executa. Para comparar modelos, mantenha exatamente as mesmas imagens anonimizadas, registre acerto/omissão de dano, falsos positivos, latência e custo; não use o conjunto sintético do portão como evidência de visão.

O RAG foi escolhido como checklist lexical pequeno e local, não como busca vetorial: o corpus é compacto, as referências são estáveis e cada trecho conserva o código da fonte. A base descreve referências brasileiras públicas (CONTRAN, Detran-MG, Detran-ES) com escopo e limitações; uma norma citada não significa que a aplicação decide conformidade legal.

## Segurança e privacidade

- A imagem é enviada ao provedor indicado por `OPENAI_BASE_URL`; confira políticas de retenção/treinamento antes de uso.
- A aplicação não faz OCR da placa e o prompt proíbe reproduzi-la. A placa digitada manualmente não é incluída nas chamadas ao modelo nem nos logs, mas é exibida na sessão e no JSON baixado. Cubra placas e rostos nas fotos antes do upload: um modelo pode falhar nessa instrução.
- Fotos, respostas e histórico não são persistidos em disco pelo código; o resultado fica na sessão Streamlit e só é exportado quando o usuário baixa o JSON. Arquivos temporários do Streamlit/navegador podem existir durante a sessão; feche a aplicação ao terminar.
- `logs/uso.csv` mantém métricas técnicas de etapa, modelo, tokens, latência, custo e status para diagnóstico. Elas não são exibidas na interface nem incluídas no laudo/JSON. O arquivo é ignorado pelo Git.
- Não há proteção contra toda injeção de prompt visual; texto em imagens é tratado como dado e não como instrução, mas essa defesa não é garantia de segurança.
- O modelo pode inventar ou deixar passar danos pequenos. O resultado deve ser revisto por uma pessoa; confiança não equivale a probabilidade calibrada.
- Sem internet/API, chave inválida ou cota excedida, a chamada falha com mensagem compreensível; o sistema não gera laudo fictício.

## Solução de problemas

| Problema | O que fazer |
|---|---|
| `py` não é reconhecido | Reinstale Python e marque **Add Python to PATH**; feche e reabra VS Code. |
| Ativação bloqueada pelo PowerShell | Execute `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process` e ative de novo. |
| `ModuleNotFoundError` | Confira se `.venv` está ativa; rode `python -m pip install -r requirements.txt` na raiz. |
| Chave ausente | Confirme que `.env` está na raiz e `OPENAI_API_KEY=...` está preenchido sem espaços indevidos; reinicie Streamlit. |
| Modelo/base URL inválidos | Confirme junto ao provedor nome, endpoint, suporte à visão e JSON; ajuste `VISION_MODEL`/`OPENAI_BASE_URL`. |
| Continua aparecendo a mensagem antiga “A API atingiu o limite de uso” | O pacote está desatualizado ou você iniciou o Streamlit de outra pasta. No PowerShell, na raiz do projeto, rode `Select-String -Path .\src\cliente.py -Pattern "cota/créditos do projeto"`. Se não encontrar o texto, extraia o ZIP atualizado em uma pasta nova, configure o `.env` nessa pasta e rode o comando a partir dela. Pare o Streamlit anterior com `Ctrl+C` antes de iniciar de novo. |
| 429: cota/créditos esgotados ou limite de gastos | Confira billing/créditos, limite mensal e organização/projeto da chave no painel do provedor. Essa condição não se corrige repetindo a chamada. A assinatura do ChatGPT, se usar OpenAI, é separada da cota da API. |
| 429: rate limit temporário | Aguarde alguns minutos, reduza o número de fotos ou confira o limite de requisições/tokens do modelo. O aplicativo diferencia esse caso de créditos insuficientes. |
| Foto ruim/reenvio necessário | Refaça as vistas essenciais com foco, luz uniforme e carro inteiro no enquadramento; evite reflexo e obstruções. |
| Não abre `localhost:8501` | Confira se o terminal não mostrou erro; encerre e rode `streamlit run app/assistente.py` novamente. |
| Precisa consultar métricas técnicas | O aplicativo registra tokens, latência e custo estimado em `logs/uso.csv`; essas métricas não aparecem na tela nem no JSON final. Preencha as tarifas atuais em `.env` para estimar custo; valores zerados não geram uma estimativa. |

## Fontes do checklist

- Detran-MG, [Orientação e padronização sobre fotos da vistoria](https://manual.transito.mg.gov.br/regulamento-tecnico-ecvs/orientacao-e-padronizacao-sobre-fotos-da-vistoria).
- Ministério dos Transportes, [Resolução CONTRAN nº 912, de 28 de março de 2022](https://www.gov.br/transportes/pt-br/assuntos/transito/conteudo-contran/resolucao-contran-no-912-de-28-de-marco-de-2022).
- Detran-ES, [Anexo I – Itens de verificação da vistoria de identificação veicular](https://detran.es.gov.br/media/Legislacao/Outras/ANEXO%20I%20IS%20244.2018.pdf).
- Estrutura de referência do curso: projeto multimodal incluído no ZIP recebido. Os quizzes e exercícios foram intencionalmente excluídos da entrega.

## Licença e uso acadêmico

Protótipo educacional. Revise com a equipe e atualize `REGISTRO_IA.md`, incluindo integrantes, uso de ferramentas, modelo e medições reais antes de entregar. Não usar para decisões automáticas sobre compra/venda, contratação, sinistro, segurança ou conformidade legal.

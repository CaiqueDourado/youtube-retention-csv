# youtube-retention-csv

[![tests](https://github.com/CaiqueDourado/youtube-retention-csv/actions/workflows/tests.yml/badge.svg)](https://github.com/CaiqueDourado/youtube-retention-csv/actions/workflows/tests.yml)
[![Licença: MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)

[Read in English](README.md)

![youtube-retention-csv](docs/img/cover.pt-BR.png)

Baixa a curva de retenção de público de todos os vídeos do seu canal do YouTube, pela API oficial de Analytics, e **salva em CSV**:

1. lista todos os uploads do canal, dos mais vistos para os menos vistos;
2. busca a curva de retenção de cada vídeo (`audienceWatchRatio` e `relativeRetentionPerformance` por `elapsedVideoTimeRatio`);
3. grava `videos.csv` (um vídeo por linha) e `retention.csv` (um ponto da curva por linha, com o segundo aproximado);
4. retoma entre um dia e outro da quota da API, sem baixar a mesma curva duas vezes.

```bash
youtube-retention-csv                  # vídeos com 200+ views, na pasta atual
youtube-retention-csv --min-views 100  # baixa o corte
youtube-retention-csv --out-dir data/  # credencial, token e CSVs em data/
```

## De onde vem

Eu gravo covers de contrabaixo. Anos deles. Queria saber quais linhas de baixo seguraram as pessoas e quais fizeram o público sair, segundo a segundo, no canal inteiro de uma vez.

Retenção não é dado público. O YouTube Studio mostra a curva um vídeo por vez, e exportar as curvas de um canal inteiro na mão não é plano. A API de Analytics devolve a mesma curva para todos os vídeos, mas só para o dono do canal, com OAuth.

Esse canal não tem nada a ver com o meu site de reviews de produtos, então eu não queria pipeline nem banco de dados. Queria um arquivo para entregar para quem for analisar, inclusive eu mesmo depois. O desenho inteiro é esse: um script, dois CSVs, análise onde for.

![Como é uma curva](docs/img/curve.pt-BR.png)

Lições que viraram código:

- **A quota manda na ordem.** A API de Analytics libera 200 consultas por dia no padrão, e cada vídeo gasta uma. Então o download vai dos mais vistos para os menos vistos, pula o que já está no CSV e para limpo quando a quota acaba. Amanhã continua de onde parou.
- **A curva é fração, não segundos.** Cerca de 100 pontos por vídeo, de 0.01 a 1.00 da duração. Num vídeo de 4 minutos, cada ponto cobre uns 2,4 segundos. O CSV leva o segundo aproximado ao lado da fração, para a análise não refazer essa conta.
- **Vídeo pequeno tem curva ruidosa, e sem retenção relativa.** O `relativeRetentionPerformance` volta vazio abaixo de certo tamanho de público, e uma curva feita de 40 views é quase só duas pessoas voltando o vídeo. O corte padrão de 200 views existe por isso.
- **Conta de marca pede a escolha certa.** Se o canal for uma conta de marca, a tela de autorização pergunta qual canal. Escolher o pessoal baixa um canal vazio, educadamente.

## Como funciona

```mermaid
flowchart TD
  A["youtube-retention-csv"] --> B{"client_secrets.json<br/>presente?"}
  B -- não --> E1["erro: onde pegar a credencial"]
  B -- sim --> C["autoriza (navegador, só na 1ª vez)<br/>escopos de leitura, token.json salvo"]
  C --> D["lista todos os uploads<br/>mais vistos primeiro"]
  D --> V["grava videos.csv"]
  V --> F{"views >= min_views<br/>e duração > 0?"}
  F -- não --> S1["pula: curva ruidosa"]
  F -- sim --> G{"já está no<br/>retention.csv?"}
  G -- sim --> S2["pula: retomada"]
  G -- não --> Q["uma consulta de Analytics<br/>a curva do vídeo"]
  Q -- "quota acabou" --> S3["para, mantém tudo<br/>roda de novo amanhã"]
  Q -- ok --> W["acrescenta ~100 linhas<br/>fração, segundo, watch ratio"]
  W --> F
```

| Arquivo | Uma linha é | Colunas |
| --- | --- | --- |
| `videos.csv` | um vídeo | `video_id`, `title`, `published_at`, `duration_sec`, `views`, `url` |
| `retention.csv` | um ponto da curva | `video_id`, `video_fraction`, `approx_second`, `watch_ratio`, `relative_retention` |

**Ordem.** Mais vistos primeiro, sempre. Se a quota cortar a execução, os vídeos que importam já entraram.

**Retomada.** O `retention.csv` é a própria memória. Vídeo cujo id já está lá nunca é consultado de novo, então rodar outra vez é barato e seguro.

**Quota.** 200 consultas de Analytics por dia na quota padrão. Canal com mais de 200 vídeos acima do corte leva dois dias, e o script avisa em vez de falhar.

## Instalar

```bash
pip install "youtube-retention-csv @ git+https://github.com/CaiqueDourado/youtube-retention-csv"
```

A partir de um clone deste repositório, use um ambiente virtual para as bibliotecas do Google ficarem dentro da pasta do projeto:

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1   # Windows PowerShell
source .venv/bin/activate    # Linux / macOS
pip install -e .
```

Se o PowerShell bloquear o script de ativação, rode `Set-ExecutionPolicy -Scope Process RemoteSigned` uma vez naquele terminal e ative de novo. Com o ambiente ativo, aparece `(.venv)` no começo do prompt. Na próxima vez é só ativar e rodar, sem reinstalar.

## Sua credencial (uma vez só)

A API só entrega retenção para o dono do canal, então você precisa de uma credencial sua do Google. Cinco minutos, uma vez:

![Pegando sua credencial do Google](docs/img/credential-steps.pt-BR.png)

1. Acesse [console.cloud.google.com](https://console.cloud.google.com) e crie um projeto novo, com o nome que quiser.
2. Em **APIs e serviços → Biblioteca**, ative duas APIs: **YouTube Data API v3** e **YouTube Analytics API**.
3. Em **APIs e serviços → Tela de consentimento OAuth**, escolha o tipo **Externo**, preencha o nome do app e seu e-mail, e adicione o seu próprio e-mail em **Usuários de teste**.
4. Em **APIs e serviços → Credenciais**, clique em **Criar credenciais → ID do cliente OAuth**, tipo **Aplicativo para computador** (Desktop).
5. Baixe o JSON, renomeie para `client_secrets.json` e coloque na pasta de onde você roda (ou no `--out-dir`). O arquivo baixado deve se parecer com o [`client_secrets.example.json`](client_secrets.example.json), com os seus valores reais no lugar dos placeholders.

O seu `client_secrets.json` e o `token.json` criado na primeira execução são privados. O `.gitignore` deste repositório já ignora os dois, e os CSVs gerados.

## Linha de comando

```bash
youtube-retention-csv                              # 200+ views, pasta atual
youtube-retention-csv --min-views 50               # inclui vídeos menores
youtube-retention-csv --out-dir data/              # credencial, token e CSVs em data/
python examples/top_moments.py data/               # momentos que seguraram/perderam, com link no segundo
```

O `examples/top_moments.py` lê os dois CSVs e imprime, por vídeo, o trecho onde o público mais segurou ou cresceu e o trecho onde mais caiu, cada um como link `youtu.be/...?t=`. O que estava na tela naquele segundo é a parte que vale estudar.

## Escopo

Isto lê o seu canal com a sua autorização, pela API oficial, com escopos de leitura. Não faz scraping do Studio, não toca no canal dos outros (a API recusaria) e o dado fica na sua pasta. O que você conclui das suas curvas é problema seu.

## Limites

- A curva tem cerca de 100 pontos por vídeo. Dá para localizar o trecho, não o frame.
- A retenção é agregada pela vida inteira do vídeo. Não existe curva por dia nesse relatório, então um vídeo que mudou de público ao longo dos anos mostra a média de tudo.
- Shorts e vídeos muito curtos têm curva pouco útil. O corte por views ajuda; filtrar por duração na análise é sábio.
- A quota de 200 consultas por dia é o padrão do Google. Dá para pedir mais no Cloud Console se o seu canal for grande.

## Relacionados

- [scrapladder](https://github.com/CaiqueDourado/scrapladder): a mesma ideia para páginas web (HTTP, TLS de navegador, navegadores headless, APIs de scraping).
- [transcriptladder](https://github.com/CaiqueDourado/transcriptladder): transcrições do YouTube que continuam funcionando (legendas primeiro, reconhecimento de fala por último).
- [llm-cost-kit](https://github.com/CaiqueDourado/llm-cost-kit): quanto cada chamada de LLM custou de verdade.
- [pros-e-contras-ptbr](https://github.com/CaiqueDourado/pros-e-contras-ptbr): prós e contras de reviews em português.

## Licença

[MIT](LICENSE) © Caique Dourado

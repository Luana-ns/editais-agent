# Plano do projeto editais-agent

Documento de trabalho em português. O resto da documentação fica em inglês, para alcançar vagas internacionais.

## 1. O que o projeto precisa provar

| O que as vagas pedem | Onde aparece no projeto |
|---|---|
| LLM além do protótipo: orquestração, tool calling, tratamento de falha | Extrator, validador e roteador, com retry limitado e fila de revisão humana |
| MCP | Servidor MCP com as mesmas tools do agente |
| Evals com golden set no CI | Gate a cada PR, comparando caso a caso com o `main` |
| Qualidade, latência e custo por execução | Métricas por caso e limites no gate |
| Python profissional, testes, CI/CD | Pacote tipado (mypy strict), testes sem chave de API, CI |
| Processamento de documentos | Extração e validação de editais em PDF |
| Open source e conteúdo técnico | Repositório público, artigo, palestra e PRs em projetos de evals |

Se uma tarefa não prova alguma dessas linhas, ela fica para depois da v0.1.

## 2. Escopo da v0.1

**Dentro:** schema e validador determinístico; tools de leitura de PDF; extrator com saída estruturada; retry guiado e roteador; servidor MCP; golden set de 30 a 60 casos; evals com Pydantic Evals; gate no CI com comparação pareada; modo replay para forks.

**Fora, por enquanto:** OCR (PDFs escaneados viram casos marcados como difíceis), LLM como juiz, interface web, banco de dados, vários provedores ao mesmo tempo.

## 3. Roadmap

Cerca de 10 a 15 horas por semana. Cada item é um PR pequeno, com testes.

| Fase | PR | Entrega | Pronto quando |
|---|---|---|---|
| 0 | docs | Arquitetura, ADRs, metodologia e este plano | Documentação no `main` |
| 0 | tooling | uv, ruff, mypy strict, pytest, pre-commit e CI | CI verde no PR |
| 1 | domínio | Schema, normalização de valores e datas, validador com CNPJ | Testes cobrem casos válidos e inválidos |
| 1 | tools | `read_pages` e `search_text` com pypdf | Testes com PDFs gerados nos próprios testes |
| 1 | golden set v0 | 30 casos rotulados e `DATACARD.md` | Data card com fontes e termos de uso |
| 2 | extrator | Saída estruturada, provedor atrás de uma função, cache de respostas | Roda localmente nos 30 casos |
| 2 | evals | Dataset e avaliadores com Pydantic Evals, relatório por caso | Relatório reprodutível |
| 2 | gate | Baseline do `main`, comparação pareada, bootstrap, comentário no PR | Um PR que piora o prompt é bloqueado e um que melhora mostra a melhora |
| 3 | orquestração | Retry guiado pelo validador e roteador | O gate mostra se o retry ajudou; se não ajudou, isso vai para o artigo |
| 3 | MCP | Servidor com as tools e o schema como resource | Funciona no Claude Desktop ou no Claude Code |
| 4 | release | Docs revisadas, GIF do comentário no PR, tag `v0.1.0` | Alguém de fora usa só com o README |
| 5 | conteúdo | Artigo, post, proposta de palestra e PRs em projetos de evals | Publicados |

Se uma fase atrasar, corte escopo, não qualidade.

## 4. Como montar o golden set

1. Baixe uns 100 editais de portais oficiais e escolha 30 pela variedade: digitais e escaneados, um e vários lotes, com e sem valor estimado, valores por extenso, modalidades diferentes.
2. Rotule cada campo à mão (pode pré-preencher com um modelo, mas confira tudo).
3. Alguns dias depois, rotule de novo 5 casos sem olhar o primeiro rótulo. Escreva no data card a regra de cada discordância.
4. Marque uns 10 casos como `smoke` e os mais importantes como `critical`.
5. Na v1, separe `holdout`: casos que você nunca usa para ajustar o prompt.

## 5. Boas práticas adotadas

- Conventional Commits e PRs pequenos, um tema por PR
- mypy strict, ruff e pytest no CI desde o início
- Testes sem chave de API e sem rede
- Nunca rodar código de fork com segredos (`pull_request_target`)
- ADR para cada decisão importante
- Diagramas em Mermaid, versionados com o código
- Lockfile (`uv.lock`) versionado: gere com `uv lock` e faça commit

## 6. Conteúdo público

- **Artigo**, em português e depois em inglês: "Evals no CI para agentes: como impedir que uma mudança de prompt quebre produção em silêncio". Roteiro: o problema; por que média não basta; como montar um golden set honesto; o gate no PR com prints; o que funcionou e o que não funcionou; a origem na sua experiência em produção, sem detalhes internos.
- **Post no LinkedIn** curto com problema, resultado e link; depois um aprendizado por semana.
- **Palestra** de 20 a 30 minutos com a demonstração do PR bloqueado; começar por meetups.
- **PRs em projetos de outras pessoas**, como o próprio Pydantic Evals ou o MCP Python SDK, quando encontrar algo real para melhorar.

## 7. Riscos

| Risco | Como evitar |
|---|---|
| O escopo cresce e o projeto não termina | Seguir a seção 2 |
| Gastar muito com API | Subconjunto `smoke` nos PRs, cache, modelo barato e limite de gasto no provedor |
| Termos de uso dos editais | Checar antes e registrar no data card |
| Expor algo da Jusbrasil | Nada de código, nome interno ou número que não esteja no seu currículo público |
| Golden set pequeno demais | O relatório mostra o intervalo de confiança e diz quando a diferença é ruído |

## 8. Como contar em entrevista

"Em produção, eu via mudanças de prompt quebrando casos sem ninguém perceber, e criei evals com golden set no CI a cada PR. Neste projeto aberto, fiz um agente que extrai dados de editais, com validação determinística, retry limitado e MCP. Cada PR é comparado caso a caso com o `main`, considerando ruído, custo e latência." Depois, mostre o PR bloqueado e uma decisão em que os dados contrariaram sua intuição.

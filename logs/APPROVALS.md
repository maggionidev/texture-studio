# Registro de aprovações

| Data | Etapa | Versão ou commit | Manifestação do usuário | Estado | Observações |
| --- | --- | --- | --- | --- | --- |
| 2026-12-09 | 01 · Preparação | `e285aa3492bb3c1150032569e8031131f24279ae` | Aguardando manifestação | **AGUARDANDO APROVAÇÃO** | A etapa 02 requer aprovação explícita da etapa 01 e nova instrução do usuário |
| 2026-12-09 | 01 · Preparação | `e285aa3492bb3c1150032569e8031131f24279ae` | “APROVADO: ETAPA 01.” | **APROVADA** | Na mesma mensagem, o usuário instruiu: “siga pro prompt 2” |
| 2026-12-09 | 02 · Fundação e interface | 0.1.0 · `82fceb90fbcadd9df7f7d5fbebed10a166496527` | Aguardando manifestação | **AGUARDANDO APROVAÇÃO** | Entrega do primeiro ZIP instalável |
| 2026-12-09 | 02 · Fundação e interface | 0.1.0 · `82fceb90fbcadd9df7f7d5fbebed10a166496527` | “etapa aprovada, pode ir pra proxima” | **APROVADA** | A mensagem também autorizou a etapa 03 |
| 2026-12-09 | 03 · Materiais PBR | 0.2.0 · `0e896561acb0e75a7cfaab3581fcbcae5ce9c0c5` | Aguardando manifestação | **AGUARDANDO APROVAÇÃO** | Entrega dos materiais gerenciados |
| 2026-12-09 | 03 · Materiais PBR | 0.2.0 · `0e896561acb0e75a7cfaab3581fcbcae5ce9c0c5` | “perfeito, proxima etapa” | **APROVADA** | A mensagem também autorizou a etapa 04 |
| 2026-12-09 | 04A · Fill Layers | 0.3.0 · `db389c565445ddb9f7b52b43174ca09f1d507cdb` | Aguardando manifestação | **AGUARDANDO APROVAÇÃO** | Grupos e cópia entre materiais ficam na 04B |
| 2026-12-09 | 04A · Fill Layers | 0.3.0 · `db389c565445ddb9f7b52b43174ca09f1d507cdb` | “perfeito. partiu **04B**” | **APROVADA** | A mensagem também autorizou a 04B |
| 2026-12-09 | 04B · Grupos e cópia entre materiais | 0.4.0 · `3d2f7fca21be9dbb6704a161957a5161973b5aac` | Aguardando manifestação | **AGUARDANDO APROVAÇÃO** | Entrega final do escopo da etapa 04 |
| 2026-12-09 | 04B · Sistema de camadas | 0.4.0 · `3d2f7fca21be9dbb6704a161957a5161973b5aac` | “ok, pode ir pra proxima etapa” | **APROVADA** | A mensagem também autorizou a etapa 05 |
| 2026-12-09 | 05A · Máscaras de imagem e ruído | 0.5.0 · `a46f3de07584672cb04dd2708448e46250e04835` | Aguardando manifestação | **AGUARDANDO APROVAÇÃO** | Mesclagem por canal, normal e bump ficam na 05B |
| 2026-12-09 | 05A · Máscaras de imagem e ruído | 0.5.0 · `a46f3de07584672cb04dd2708448e46250e04835` | “perfeito. continue” | **APROVADA** | A mensagem também autorizou a 05B |
| 2026-12-09 | 05B · Mesclagem, normal e bump | 0.6.0 · `5814392e059ce79de6c8446fd60d3a3b25ecd3cd` | Aguardando manifestação | **AGUARDANDO APROVAÇÃO** | Entrega final da etapa 05 |
| 2026-12-09 | 05B · Correção de desempenho | 0.6.0 | Relatou material branco e demora ao ocultar máscaras, criar camadas e criar máscaras | **CORREÇÃO SOLICITADA** | Ajuste dentro da 05B |
| 2026-12-09 | 05B · Correção de desempenho | 0.6.1 · `13bdaf697eb597d3b5c0e2564440774092f102cf` | Aguardando manifestação | **AGUARDANDO APROVAÇÃO** | Revisão da entrega da etapa 05 |
| 2026-12-09 | 05B · Otimização da viewport | 0.6.1 | “criar mascaras e layers continua extremamente lento pra carregar a visualizacao” e “trabalhe na optimizacao” | **CORREÇÃO SOLICITADA** | Trabalho autorizado dentro da etapa 05B |
| 2026-12-09 | 05B · Otimização da viewport | 0.6.2 · `9d5f5fd55823ce8f1bb352aaa399d9ee76e5ee91` | Aguardando manifestação | **AGUARDANDO APROVAÇÃO** | Roteamento revisado e medição do Material Preview em Vulkan e OpenGL |
| 2026-12-10 | 05B · Otimização da viewport | 0.6.2 · `9d5f5fd55823ce8f1bb352aaa399d9ee76e5ee91` | “Aprovo a etapa 05B (v0.6.2). Pode seguir com prompts/06_procedurais.txt.” | **APROVADA** | Execução da etapa 06 autorizada |
| 2026-12-10 | 06A · Padrões e mapeamento | 0.7.0 · `db56e1d4eaad9af04d8bba67e8c1328b46024965` | Aguardando manifestação | **AGUARDANDO APROVAÇÃO** | Combinação de padrões, triplanar e bake de prova ficam para a 06B |
| 2026-12-10 | Workspace Texture Studio · Direção | Escopo baseado na 0.7.0 | “Aprovo essa direção. Pode implementar o primeiro Workspace Texture Studio com as funcionalidades da 0.7.0, mantendo a barra N nos outros Workspaces.” | **DIREÇÃO APROVADA** | A autorização inclui verificar a sincronização em tempo real. Pintura e presets seguem o roadmap |
| 2026-12-10 | Workspace Texture Studio · Primeira entrega | 0.7.1 · `206c8b0ce083c1ec6a1e2a1bd5ced9e2435f72ec` | Aguardando manifestação | **AGUARDANDO APROVAÇÃO** | Estado da 06A continua pendente conforme seu registro |
| 2026-12-10 | Workspace Texture Studio · Primeira entrega | 0.7.1 · `206c8b0ce083c1ec6a1e2a1bd5ced9e2435f72ec` | “beleza, aprovado as modificacdcoes. proxima etapa e qual?” | **APROVADA** | Aprovação registrada para a entrega do Workspace. O usuário consultou a próxima etapa |
| 2026-12-10 | 06A · Padrões e mapeamento | 0.7.0 · `db56e1d4eaad9af04d8bba67e8c1328b46024965` | “beleza, pode ir pra proxima etapa, so resuma antes oque sera feito e por que” | **APROVADA** | Mensagem em resposta ao estado pendente da 06A, com autorização para avançar à 06B |
| 2026-12-10 | 06B1 · Combinação de padrões | 0.7.2 · `9f1beb609fea7750c4b5c60ed2d51037dcfaea29` | Aguardando manifestação | **AGUARDANDO APROVAÇÃO** | Projeção triplanar e bake de prova ficam para a 06B2 |
| 2026-12-10 | 06B1 · Combinação de padrões | 0.7.2 · `9f1beb609fea7750c4b5c60ed2d51037dcfaea29` | “beleza, vi funcionando. aprovo a 06B1 (0.7.2), pode seguir pra 06B2 com a projeção triplanar e o bake de prova.” | **APROVADA** | Execução da 06B2 autorizada |
| 2026-12-10 | 06B2 · Projeção triplanar e bake de prova | 0.7.3 · `aff6b6e5bb1fb66c5d9d11f096136711b3656bce` | Aguardando manifestação | **AGUARDANDO APROVAÇÃO** | Entrega final da etapa 06. A próxima etapa é 07 |
| 2026-12-10 | 06B2 · Fidelidade do bake | 0.7.3 | “eu gostaria que o bake fosse exatamente oque eu estou vendo” | **CORREÇÃO SOLICITADA** | Relato de faixas no Brick triplanar a 256 px. A revisão trata a fidelidade de Base Color |
| 2026-12-10 | 06B2 · Fidelidade do bake | 0.7.4 · `8575db2673d3e3d4c47bc25acc6a8ade68ad770a` | Aguardando manifestação | **AGUARDANDO APROVAÇÃO** | Revisão do bake de prova com padrão em 2048 px |
| 2026-12-10 | Planejamento · Importação e exportação PBR | `0b7c65f` | “beleza, alteracoes aprovadas. oque vem a seguir?” | **PLANEJAMENTO APROVADO** | Abrange as mudanças documentais das etapas 13, 14 e 16 |
| 2026-12-10 | 06B2 · Fidelidade do bake | 0.7.4 · `8575db2673d3e3d4c47bc25acc6a8ade68ad770a` | “A **06B2 (v0.7.4)**    aprovado. me de um resumo das proximas etapas alem da 07, pra eu me situar” | **APROVADA** | Encerra a etapa 06. O pedido seguinte foi um resumo do roadmap |
| 2026-12-10 | 07 · Pintura e borracha | 0.8.0 | “Pode iniciar a etapa 07 de pintura e borracha. Resuma antes o que será feito, execute só o TXT da etapa 07 e pare para aprovação da primeira entrega.” | **EXECUÇÃO AUTORIZADA** | Primeira entrega da etapa 07 conforme `prompts/07_pintura.txt` |
| 2026-12-10 | 07A · Paint Layers de Base Color | 0.8.0 · `a421daff986e920164863ea200553d19a3376536` | Aguardando manifestação | **AGUARDANDO APROVAÇÃO** | Paint Masks ficam para a próxima entrega |
| 2026-12-10 | 07A · Confirmações de pintura | 0.8.1 · `fbc5443e83a05fb86d95871d229e937f7007e7a9` | O usuário solicitou confirmações nos três botões. Aguardando validação da correção. | **AGUARDANDO APROVAÇÃO** | Revisão da etapa 07A |
| 2026-12-10 | 07A · Paint Layers de Base Color | 0.8.1 · `fbc5443e83a05fb86d95871d229e937f7007e7a9` | “Beleza, aprovo a 07A (v0.8.1). Pode seguir pra 07B com as máscaras pintáveis. pode ja executar apos resumir” | **APROVADA** | A mensagem também autoriza a 07B em prompts/07_pintura.txt |
| 2026-12-10 | 07B · Máscaras pintáveis | 0.9.0 · `4087181a97085bea4e330beb7bbd91409bb60008` | Aguardando manifestação | **AGUARDANDO APROVAÇÃO** | Próximos trabalhos aguardam nova instrução |

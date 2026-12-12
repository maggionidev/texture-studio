# Estado atual

- **Atualizado em 2026-12-12.** Migração documental V5 aprovada pelo usuário em 2026-12-12 com a manifestação “aprovado” nesta conversa. A preparação histórica é a etapa 01, já aprovada.
- **Autorização registrada.** Mensagem da solicitação de migração nesta conversa, de 2026-12-12: “Esta instrução autoriza exclusivamente a migração da estrutura de gerenciamento do projeto e a adaptação da documentação existente.” Identificador da mensagem indisponível.
- **Produto atual.** Versão 0.25.2, importação PBR com controles no painel e preservação da pilha na importação automática subsequente, aguardando aprovação da etapa 13. Última versão aprovada 0.24.0, etapa 12D, em 2026-12-12, commit `f0d856a`. Manifestação literal “paorovo” nesta conversa, interpretada como aprovação da entrega.
- **Git.** O commit `f1e25e195b8ec226a1a9045050b7efd51f546ab0` guarda o estado pré-migração, incluindo mudanças anteriores em `ui.py` e `verify_text.py`. Essas mudanças ficaram fora do ZIP aprovado da 0.22.4. A migração documental está no commit `80108fa`.
- **Progresso e pendências.** Etapas 01–12 aprovadas, incluindo 12A–12D. Etapa 13 aguardando aprovação. Bake unificado, atlas, exportação, distribuição e expansão de presets seguem no [roadmap](ROADMAP.md). Apply Mask e Mesclar camadas foram antecipadas e aprovadas. A retirada das otimizações da 17A foi aprovada na 0.22.2. A latência do Eevee permanece aberta.
- **Referências.** [Visão](PROJECT_VISION.md), [aprovações](APPROVALS.md), [arquitetura](ARCHITECTURE.md), [testes](../../logs/TEST_LOG.md) e [instalação](../../docs/INSTALLATION.md). Os ensaios da 0.22.4 são evidências históricas.
- **Organização de dist.** Artefatos de build e teste em `dist/artifacts/`, aprovados no commit de referência `6d95cf2`. Revisão anterior à organização: `80108fa`.
- **12C entregue em 2026-12-12.** Prompt `agent/prompts/12-ETAPA.txt`, limitado ao saldo da 12C. Autorização humana “certo, pode fazer” nesta conversa, em resposta ao resumo da etapa. Identificador da mensagem indisponível. Execução encerrada na entrega. Aprovação registrada em `aee594a`.

- **12D entregue em 2026-12-12.** Prompt `agent/prompts/12-ETAPA.txt`, limitado à coleção inicial. Autorização humana nesta conversa: “faca imediatamente, e esse nao precis de teste de regressao completo, so ate a parte dos assets”. Identificador da mensagem indisponível. Validação restrita aos assets. Execução encerrada na entrega. Aguardar autorização explícita para uma nova etapa.

- **13 entregue em 2026-12-12.** Prompt `agent/prompts/13-ETAPA.txt`. Autorização nesta conversa: “use os dois zip que eu mandei pra testar” e “devo poder importasr com um clique e automaticamente ter o material pra usar”. Identificador indisponível. Validados os ZIPs indicados, a detecção e o diálogo. Execução encerrada na entrega. Entrega anterior registrada em `dd598e3`.

- **Revisão da 13 entregue em 2026-12-12.** Prompt-base `agent/prompts/13-ETAPA.txt`. Autorização humana nesta conversa: “sim, quero incluir. o material mesmo importado precisa ser costumozavel”, em resposta à proposta de escala, projeção e força por canal no painel. Identificador da mensagem indisponível. Entrega anterior registrada em `e3f8578`.

- **Correção da 13 entregue em 2026-12-12.** Prompt-base `agent/prompts/13-ETAPA.txt`. Relato nesta conversa: “mas se eu importar outro pbr... ele exclui todas as camadas”. Identificador indisponível. Correção restrita à preservação da pilha na importação repetida. Aguardar aprovação da 0.25.2.

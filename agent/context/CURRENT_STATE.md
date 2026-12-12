# Estado atual

- **Atualizado em 2026-12-12.** Migração documental para V5 entregue e aguardando aprovação do usuário. A preparação histórica é a etapa 01, já aprovada.
- **Autorização registrada.** Mensagem da solicitação de migração nesta conversa, de 2026-12-12: “Esta instrução autoriza exclusivamente a migração da estrutura de gerenciamento do projeto e a adaptação da documentação existente.” Identificador da mensagem indisponível. Prompt de implementação autorizado: nenhum.
- **Produto atual.** Versão 0.22.4, etapa 12C parcial. Última entrega aprovada: abertura automática da biblioteca e exclusão de presets de material, commit `1450446`. A manifestação “aprove e nao avance” foi registrada no commit `fc31470`.
- **Git.** O commit `f1e25e195b8ec226a1a9045050b7efd51f546ab0` guarda o estado pré-migração, incluindo mudanças anteriores em `ui.py` e `verify_text.py`. Essas mudanças ficaram fora do ZIP aprovado da 0.22.4. Consulte o HEAD para identificar a revisão documental da migração.
- **Progresso e pendências.** Etapas 01–11 aprovadas. 12A e 12B aprovadas, 12C parcial e 12D pendente. Importação PBR, bake unificado, atlas, exportação, distribuição e expansão de presets seguem no [roadmap](ROADMAP.md). Apply Mask e Mesclar camadas foram antecipadas e aprovadas. A retirada das otimizações da 17A foi aprovada na 0.22.2. A latência do Eevee permanece aberta.
- **Referências.** [Visão](PROJECT_VISION.md), [aprovações](APPROVALS.md), [arquitetura](ARCHITECTURE.md), [testes](../../logs/TEST_LOG.md) e [instalação](../../docs/INSTALLATION.md). Os ensaios da 0.22.4 são evidências históricas.
- **Organização de dist.** Artefatos de build e teste em `dist/artifacts/`, aprovados no commit de referência `6d95cf2`. Revisão anterior à organização: `80108fa`.
- **Próxima ação permitida.** Aguardar aprovação da migração. Após registrar a aprovação, aguardar nova instrução explícita para a funcionalidade ou subetapa aplicável.

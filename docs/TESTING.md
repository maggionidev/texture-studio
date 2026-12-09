# Validação

## Etapa 01 de preparação

### Revisão manual

1. Na raiz, confira `addon/texture_studio/`, `scripts/`, `tests/unit/`, `tests/integration/`, `tests/scenes/`, `dist/`, `docs/` e `logs/`. Espere encontrar a estrutura e os documentos da preparação. A instalação faz parte de uma entrega posterior.
2. Rode `git status --short --branch` e `git log --oneline -3`. Espere encontrar a branch `main` limpa e o commit local da preparação identificado na entrega. Se o Git pedir a confirmação de propriedade, use `git -c safe.directory=C:/dev/blender-texture-studio <comando>` para este checkout.
3. Confira [o log de testes](../logs/TEST_LOG.md) e [a captura da viewport](../logs/screenshots/01_preparacao/viewport-mcp.png). Espere encontrar Blender 5.3.0, Python 3.13.13, Eevee, Cycles e uma cena vazia na imagem de referência. A captura registra o ambiente inicial.
4. Verifique [o roadmap](../ROADMAP.md) e [o log de aprovações](../logs/APPROVALS.md). Espere encontrar a etapa 01 aguardando aprovação e a 02 planejada.

### Matriz para as próximas entregas

| Ambiente | Cenários planejados | O que conferir |
| --- | --- | --- |
| Teste unitário | Ordenação e IDs de camadas, pesos, valores limite, migrações | Resultado numérico e identidade depois de editar e reordenar |
| Blender em segundo plano | Cubo, esfera, plano, cilindro, múltiplas peças; malhas com UVs distintas, ausentes ou sobrepostas; materiais únicos e compartilhados | Vínculo de materiais, topologia dos grupos, valores por canal e persistência ao reabrir |
| Blender interativo em cena de teste | Ativação e recarga, painel N, undo/redo, visualização Eevee e Cycles | Estado da interface, resultado visível e preservação de nós e dados externos |
| Distribuição | Instalação, atualização e desativação do ZIP. Exportação quando a etapa correspondente chegar | Extensão detectada, dados persistentes e mapas coerentes com o material de origem |

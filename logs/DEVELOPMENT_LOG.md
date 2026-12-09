# Registro de desenvolvimento

## 2026-12-09 · Etapa 01

- **Início.** `git status --short --branch` retornou ausência de repositório. Foram lidos `AGENTS.md`, `ROADMAP.md`, `prompts/01_preparacao.txt` e os modelos de documentação e logs. O pacote não trazia aprovações registradas.
- **Estrutura.** `git init --initial-branch=main`. Foram criados `.gitignore`, `README.md`, `CHANGELOG.md`, os documentos em `docs/`, os logs e a estrutura de código, scripts, testes e distribuição. As pastas vazias usam `.gitkeep` para aparecer no checkout.
- **Validação.** O MCP identificou a instalação e capturou a viewport. Uma instância Blender em segundo plano renderizou a cena de fábrica com Eevee e com Cycles configurado para CPU. Os procedimentos e resultados estão em [TEST_LOG.md](TEST_LOG.md).
- **Entrega.** A regra de liberação da etapa 02 foi explicitada em `AGENTS.md`. O roadmap e o log de aprovações registram **AGUARDANDO APROVAÇÃO**. Commit de preparação `e285aa3492bb3c1150032569e8031131f24279ae` em `main`.
- **Aprovação humana.** O usuário aprovou explicitamente a etapa 01 e solicitou a execução do prompt de fundação. A aprovação foi registrada em [APPROVALS.md](APPROVALS.md) e no [roadmap](../ROADMAP.md).

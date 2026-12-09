# Texture Studio

Projeto de extensão offline para texturização não destrutiva no Blender. A proposta é editar camadas e materiais PBR na barra lateral da Viewport 3D, usando Principled BSDF e grupos de nós nativos.

## Etapa 01 · Preparação

O repositório reúne a arquitetura proposta, os critérios de compatibilidade, o roteiro de testes e os registros de desenvolvimento. O ambiente de referência é Blender 5.3.0 no Windows, com Python 3.13.13 integrado. A primeira implementação instalável está planejada para a etapa 02. Os pacotes serão gerados em `dist/`.

- [Arquitetura](docs/ARCHITECTURE.md) e [ambiente de desenvolvimento](docs/DEVELOPMENT.md)
- [Roteiro de validação da etapa 01](docs/TESTING.md#etapa-01-de-preparação)
- [Limitações conhecidas](docs/KNOWN_ISSUES.md) e [registros de teste](logs/TEST_LOG.md)
- [Roadmap](ROADMAP.md) e [aprovações](logs/APPROVALS.md)

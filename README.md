# Texture Studio

Projeto de extensão offline para texturização não destrutiva no Blender. A proposta é editar camadas e materiais PBR na barra lateral da Viewport 3D, usando Principled BSDF e grupos de nós nativos.

## Etapa 05B · Modos de mesclagem, normal e bump

A versão 0.6.2 reduz o grafo que o Eevee percorre ao editar camadas e máscaras. Em materiais existentes, use **Optimize Preview** em **Texture Studio > Layers** para atualizar a pilha. O ambiente de referência é Blender 5.3.0 no Windows.

- [Instalação do ZIP](docs/INSTALLATION.md) e [uso da interface](docs/USER_GUIDE.md)
- [Arquitetura](docs/ARCHITECTURE.md) e [ambiente de desenvolvimento](docs/DEVELOPMENT.md)
- [Roteiro de validação da etapa 05B](docs/TESTING.md#etapa-05b-de-mesclagem-normal-e-bump)
- [Limitações conhecidas](docs/KNOWN_ISSUES.md) e [registros de teste](logs/TEST_LOG.md)
- [Roadmap](ROADMAP.md) e [aprovações](logs/APPROVALS.md)

Após a distribuição, a etapa 19 prevê ampliar a biblioteca com coleções de materiais PBR, efeitos de desgaste e padrões repetíveis. [Plano das coleções](prompts/19_colecoes_de_presets.txt)

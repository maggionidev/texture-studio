# Arquitetura proposta

## Fundação implementada

O manifesto em `addon/texture_studio/blender_manifest.toml` identifica a extensão. `__init__.py` controla o ciclo de registro e `ui.py` define os quatro painéis nativos em `VIEW_3D/UI`. As classes são removidas em ordem inversa. A recarga de desenvolvimento substitui as classes da interface e mantém o estado de ativação.

## Divisão de responsabilidades

| Caminho em `addon/texture_studio/` | Responsabilidade prevista |
| --- | --- |
| `core/`, `properties/`, `utils/` | Modelo de dados, ciclo de vida, versionamento e utilitários de bpy |
| `ui/`, `operators/` | Painéis Layers, Procedural, Library e Bake na barra N. Operadores validam contexto e delegam a edição |
| `materials/`, `layers/`, `masks/`, `procedural/` | Integração com material, composição de canais, máscaras e fontes procedurais |
| `painting/`, `tools/`, `decals/`, `text/` | Imagens editáveis, ferramentas de pintura e fontes projetadas |
| `library/`, `assets/`, `baking/` | Presets e recursos locais, consolidação e saída de mapas |

As etapas criam os módulos à medida que suas funcionalidades entram no escopo.

## Persistência e edição

- Persistir a pilha vinculada ao material no `.blend`, com versão de esquema e identificadores estáveis para camadas e grupos. Usar referências aos datablocks do Blender e definir migrações quando o esquema mudar.
- Registrar classes e propriedades de forma reversível, e conectar undo/redo às operações de edição compatíveis. Manter imagens pintadas salvas ou empacotadas com o projeto.
- Compor os canais com grupos de nós nativos e alimentar o Principled BSDF. Alterações de valores atualizam o grupo existente. Mudanças estruturais da pilha ficam restritas às conexões gerenciadas pelo Texture Studio.
- Preservar nós, conexões externas e materiais existentes. Operações que encontrem conflito com edição manual devem informar o usuário antes de substituir conexões. O material deve continuar renderizável com o addon desativado sempre que os recursos nativos permitirem.

## Canais e saída

Compor cores no espaço de trabalho linear, interpretando imagens de cor conforme seu perfil. Tratar mapas escalares, normal e altura como dados. Converter normal por um nó Normal Map e altura por Bump ou deslocamento conforme o destino. Usar UVs para mapas de superfície e documentar limites de cada fonte projetada. Validar o resultado dos mapas consolidados contra a composição original.

Referências Blender: [Principled BSDF](https://docs.blender.org/manual/nb/latest/render/shader_nodes/shader/principled.html), [gerenciamento de cor](https://docs.blender.org/manual/en/4.5/render/color_management.html) e [nós suportados no Eevee](https://docs.blender.org/manual/en/5.3/render/eevee/limitations/nodes_support.html).

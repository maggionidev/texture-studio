# Maggioni Texture Studio

Extensão offline para criar e editar materiais PBR por camadas no Blender. Ajuste a composição na Viewport 3D, pinte texturas e máscaras e gere mapas PBR quando o material estiver pronto. A pilha é editável e usa Principled BSDF e grupos de nós nativos do Blender.

**Versão 0.31.0 · Blender 5.3.0 · ambiente de referência no Windows**

[Manual ilustrado em português](docs/manual-maggioni-texture-studio-pt-br.pdf) · [Illustrated manual in English](docs/manual-maggioni-texture-studio-en.pdf)

![Prévia UV de Base Color no Editor de Imagem ao lado da Viewport 3D e do painel de camadas](logs/screenshots/workspace-lab/05-walnut-preview.png)

*Workspace Lab com a prévia UV da cor composta.*

## Instalação e primeiro material

1. Com o ZIP da extensão em mãos, abra **Edit → Preferences → Get Extensions** e escolha **Install from Disk** no menu do canto superior direito. Selecione o ZIP e ative **Maggioni Texture Studio**.

   Se a versão com ID `texture_studio` estiver instalada, desative-a antes de ativar o pacote com ID `maggioni_texture_studio`. O Blender lista os dois IDs como instalações distintas.
2. Na Viewport 3D, pressione **N** e abra a aba **Maggioni Texture Studio**. Em **Layers**, clique em **Open Workspace** para abrir o **Maggioni Texture Studio Lab**. Os painéis **Layers**, **Procedural**, **Library** e **Bake** também ficam disponíveis pela barra N nos workspaces convencionais.

**Posicionar texto.** Selecione uma Text Layer e clique em **Move Text** no painel Layers. Passe o mouse sobre a área visível da malha ativa para mover o texto. Com o cursor sobre a Viewport 3D em Object Mode, pressione **G** para mover o texto sobre a malha ou **R** e mova o mouse na horizontal para girar o texto no plano da projeção. Clique para confirmar ou pressione **Esc** para cancelar.
3. Selecione uma malha em **Object Mode**. Em **Layers**, clique em **Create PBR Material** para preparar o slot ativo. Adicione uma **Fill Layer** e selecione os canais que ela deve afetar.
4. Para pintar ou fazer bake, use uma malha com UVs. No Lab, o atalho **2D** abre a imagem editável da camada selecionada. **Base Color Preview**, no cabeçalho do Editor de Imagem, gera uma prévia UV da cor composta do material.

Para gerar o ZIP a partir deste repositório no Windows, execute na raiz do projeto. O pacote é gerado em `dist/`.

```powershell
python scripts/build.py --blender 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
```

[Guia de instalação e atualização](docs/INSTALLATION.md) · [Guia do usuário](docs/USER_GUIDE.md)

## Recursos

| Recurso | O que você pode fazer |
| --- | --- |
| Camadas e grupos | Organizar a pilha, reordenar camadas e ajustar opacidade, canais e modos de mesclagem. |
| Pintura e máscaras | Pintar em 3D ou 2D, combinar máscaras de imagem, pintura e procedurais, e exportar a máscara combinada da camada ativa em PNG de 8 ou 16 bits. |
| Biblioteca offline | Aplicar e organizar presets de materiais e máscaras, importar conjuntos de mapas PBR de ZIPs ou pastas e ajustar projeção, escala e força por canal. |
| Bake PBR | Consolidar a pilha ou a camada selecionada em mapas PBR com Cycles. Escolha a pasta de saída antes de iniciar. |

[Máscaras de efeito](docs/EFFECT_MASKS.md) · [Biblioteca](docs/LIBRARY.md) · [Importação PBR](docs/PBR_IMPORT.md) · [Bake PBR](docs/BAKE.md)

## Desenvolvimento

O código da extensão está em `addon/texture_studio/` e os testes em `tests/`. O projeto é distribuído sob a licença [GPL-3.0-or-later](LICENSE).

[Ambiente de desenvolvimento](docs/DEVELOPMENT.md) · [Arquitetura](agent/context/ARCHITECTURE.md) · [Roadmap](agent/context/ROADMAP.md) · [Limitações conhecidas](docs/KNOWN_ISSUES.md)

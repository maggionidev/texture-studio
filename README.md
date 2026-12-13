# Maggioni Texture Studio

Projeto de extensão offline para texturização não destrutiva no Blender. A proposta é editar camadas e materiais PBR na Viewport 3D, usando Principled BSDF e grupos de nós nativos.

[Manual ilustrado em português](docs/manual-maggioni-texture-studio-pt-br.pdf) · [Illustrated user manual in English](docs/manual-maggioni-texture-studio-en.pdf).

## Workspace Maggioni Texture Studio

Em **Object Mode**, abra **Layers → Masks** e use **Enable Eraser** no slot A ou B da máscara de imagem ou procedural. Escolha a resolução e passe **Eraser** para ocultar a contribuição do slot. Use **Restore** para recuperá-la. O recorte usa as UVs da malha e é salvo no .blend. O fluxo também está disponível pela barra **N**.

Em **Object Mode**, abra **Layers → Masks → Export Mask as PNG** para salvar apenas a máscara combinada da camada ativa. Escolha a resolução, a profundidade de 8 ou 16 bits e o destino. A exportação usa as UVs de renderização e aceita máscaras pintadas e procedurais. **Mask to Fill Layer** copia a máscara como cobertura editável de uma Fill Layer no topo. Para carregar uma imagem como Base Color de uma Fill Layer existente, clique com o botão direito na camada e escolha **Import Image**.

Para usar o Maggioni Texture Studio Lab, instale `dist/texture_studio-0.29.0.zip` no Blender 5.3.0. Na barra **N**, abra **Maggioni Texture Studio > Layers > Open Maggioni Texture Studio Lab**. A Viewport 3D traz **Layers**, **Fill**, **Paint Layer** e **Bake** no cabeçalho. Ao selecionar uma camada pintável, **2D** abre a textura no Editor de Imagem dedicado. Em **Object Mode**, use **Base Color Preview** no cabeçalho do Editor de Imagem para projetar a cor composta do material ativo nas UVs. Repita após editar as camadas. O botão **2D** continua usando a imagem editável da camada. Os presets ficam no Asset Browser inferior. O botão **Open Workspace** abre o layout clássico.

A versão 0.26.0 consolida a pilha de camadas ou uma camada selecionada em mapas PBR com Cycles. [Guia de bake](docs/BAKE.md) · [Guia de importação](docs/PBR_IMPORT.md).

A versão 0.25.1 adiciona **Scale**, projeção e força por canal às camadas importadas, no painel **Procedural**. Os materiais criados na 0.25.0 recebem os controles com **Enable Map Controls**. [Ajuste de materiais importados](docs/PBR_IMPORT.md#personalizar-a-camada-importada).

A versão 0.25.0 importa conjuntos de mapas PBR de ZIPs ou pastas locais. Em **Library**, escolha a importação automática ou revise os canais e o destino. [Guia de importação PBR](docs/PBR_IMPORT.md).

A versão 0.24.0 inclui uma coleção inicial offline de dez materiais procedurais e três máscaras de efeito na biblioteca. [Coleção inicial](docs/LIBRARY.md#coleção-inicial).

A versão 0.23.0 adiciona presets de camada e máscara à biblioteca local. O painel **Library** permite aplicar, categorizar, duplicar, excluir, importar e exportar presets no Workspace e na barra N. [Guia da biblioteca](docs/LIBRARY.md).

A versão 0.22.2 remove a pausa da prévia e devolve a validação da pilha à lógica da 0.21.2. A latência do Eevee no NEXO 07 continua registrada no [guia de testes](docs/TESTING.md#etapa-17--desempenho-e-estabilidade).

A versão 0.21.2 adiciona **Apply Merge** para finalizar uma mesclagem como uma única Fill Layer e habilita sua exclusão. A versão 0.21.1 seleciona camadas consecutivas com **Shift+clique**, oferece **Merge Layers** pelo botão direito e salva camadas mescladas como presets com originais restauráveis. [Guia de uso](docs/USER_GUIDE.md). A versão 0.20.0 adiciona **Apply Mask** e **Restore Mask** no Workspace e na barra N. A máscara combinada passa a controlar a cobertura com os ajustes preservados. [Guia de uso](docs/USER_GUIDE.md). Na versão 0.19.1, arrastar um preset da biblioteca inferior do Workspace adiciona uma Fill Layer editável pelo mesmo fluxo do botão. Se um arraste anterior deixou o slot com um preset vinculado, um novo arraste recupera a pilha quando o material original é identificado pelo registro do slot. A biblioteca local também salva Fill Layers como presets com prévia em esfera. [Guia da biblioteca](docs/LIBRARY.md). As sete máscaras de efeitos estão disponíveis nos slots A e B, com prévia e combinação no Workspace e na barra N. Os filtros por canal podem usar essas máscaras. [Guia das máscaras de efeitos](docs/EFFECT_MASKS.md). É possível ajustar cor e valores PBR, controlar a opacidade e usar as máscaras existentes em cada filtro. A projeção permanece limitada às superfícies voltadas para ela. As camadas antigas podem receber a correção pelo botão Fix Projection. Ajuste posição, inclinação, tamanho, profundidade e opacidade em Layers. O Workspace oferece Viewport 3D, inspetor de camadas e procedurais e Asset Browser local. Na barra N de **Layout**, use **Maggioni Texture Studio > Layers > Open Workspace**. As duas interfaces editam a mesma pilha. O ambiente de referência é Blender 5.3.0 no Windows.

As próximas entregas incluem a integração dos novos fluxos ao Workspace e a validação do acesso pela barra N.

- [Instalação do ZIP](docs/INSTALLATION.md) e [uso da interface](docs/USER_GUIDE.md)
- [Arquitetura](agent/context/ARCHITECTURE.md) e [ambiente de desenvolvimento](docs/DEVELOPMENT.md)
- [Roteiro de validação da etapa 06A](docs/TESTING.md#etapa-06a--texturas-procedurais)
- [Roteiro de validação da etapa 06B1](docs/TESTING.md#etapa-06b1--combinação-de-padrões)
- [Roteiro de validação da etapa 06B2](docs/TESTING.md#etapa-06b2--projeção-triplanar-e-bake-de-prova)
- [Roteiro de validação da etapa 07A](docs/TESTING.md#etapa-07a--pintura-e-borracha-de-base-color)
- [Roteiro de validação da etapa 07B](docs/TESTING.md#etapa-07b--máscaras-pintáveis)
- [Roteiro de validação da etapa 07C](docs/TESTING.md#etapa-07c--pintura-nos-canais-pbr)
- [Roteiro de validação da etapa 08A](docs/TESTING.md#etapa-08a--balde-seletivo-na-viewport)
- [Roteiro de validação da etapa 08B](docs/TESTING.md#etapa-08b--flood-fill-2d-por-tolerância)
- [Roteiro de validação do Workspace](docs/TESTING.md#workspace-texture-studio)
- [Limitações conhecidas](docs/KNOWN_ISSUES.md) e [registros de teste](logs/TEST_LOG.md)
- [Fluxo PBR e exportação planejada](docs/EXPORT_GUIDE.md#fluxo-pbr-planejado)
- [Roadmap](agent/context/ROADMAP.md) e [aprovações](agent/context/APPROVALS.md)

Após a distribuição, a etapa 19 prevê ampliar a biblioteca com coleções de materiais PBR, efeitos de desgaste e padrões repetíveis. [Plano das coleções](agent/prompts/19-ETAPA.txt)

Para retomar o desenvolvimento, consulte [as instruções](INSTRUCOES.txt) e [a política de contexto](agent/CONTEXT_POLICY.md).

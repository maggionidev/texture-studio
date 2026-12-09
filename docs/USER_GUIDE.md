# Guia do usuário

Após [instalar a extensão](INSTALLATION.md), selecione uma malha no **Object Mode**. Pressione **N** na Viewport 3D e abra **Texture Studio > Layers**. Se a malha tiver vários slots, selecione o slot desejado em **Material Properties**. Use **Create PBR Material** para criar o material Texture Studio no slot ativo.

| Canal | Controle |
| --- | --- |
| Base Color | Cor da superfície. Use Material Preview ou Rendered para ver o resultado. |
| Roughness | Controla a nitidez do reflexo. |
| Metallic | Controla a contribuição metálica. |
| Normal | Normal codificada em RGB no espaço tangente. Os componentes lineares R, G e B do valor neutro são 0,5, 0,5 e 1, respectivamente. Use uma malha com UVs para a orientação tangente. |
| Height | Entrada auxiliar de bump. Relevo exige variação espacial, como uma textura de altura. |
| AO | Multiplicador auxiliar de Base Color. 1 preserva a cor. |
| Emission | Cor emitida, com ajuste separado de intensidade. |
| Alpha | Opacidade. 1 é opaco e 0 é transparente. |

Use **Restore Previous Material** para recuperar a atribuição anterior ou **Ctrl+Z** para desfazer a criação ou restauração. As alterações nos canais são salvas no `.blend`. Os painéis Procedural, Library e Bake indicam os recursos previstos nas etapas seguintes.

## Fill Layers

1. No material gerenciado, escolha **Add Fill Layer**. Use **Base Material** para acessar os valores abaixo da pilha.
2. Edite o nome na lista. Selecione a camada e ajuste **Opacity**, marque os canais que ela deve afetar e preencha seus valores. Uma camada nova afeta Base Color por padrão.
3. Use o ícone de olho para mudar a visibilidade, as setas para reordenar e os ícones ao lado da lista para duplicar ou remover. As linhas superiores são compostas depois das inferiores e têm precedência a 100% de opacidade.

Uma camada de cor pode ficar acima de uma camada de rugosidade sem afetar o acabamento. As operações estruturais entram no Undo. Tanto a pilha quanto seus valores são salvos no `.blend`.

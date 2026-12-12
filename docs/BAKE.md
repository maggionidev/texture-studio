# Bake PBR

1. Em Object Mode, selecione a malha e o slot do material Texture Studio. Use um mapa UV marcado para renderização com as ilhas dentro do espaço 0–1. O bake usa as faces do slot ativo.
2. No Workspace Texture Studio ou em **N > Texture Studio > Bake**, clique em **Bake PBR Maps**. Selecione **Composed Stack** para a composição ou **Selected Layer** para os valores e a cobertura da camada ativa.
3. Escolha os mapas, a resolução (512–8192 px), a margem em pixels, os samples e o formato. PNG oferece 8 e 16 bits. Use OpenEXR em meia ou plena precisão para valores lineares fora de 0–1, como emissão HDR.
4. Escolha o prefixo e, para gravar os mapas no disco, uma pasta existente. Deixe a pasta vazia para guardar somente as imagens empacotadas no .blend. Se um nome já existir na pasta escolhida, use outro prefixo.
5. Após o bake, o painel mostra o material gerado. Selecione esse material pelo seletor de materiais para aplicá-lo a uma cópia da malha com as mesmas UVs e comparar com o original. Salve o .blend para manter o resultado empacotado.

Base Color é extraído sem iluminação. AO é a saída de oclusão do material e continua como mapa independente. Normal contém a normal em espaço tangente na convenção OpenGL e Height guarda o relevo separado. Emission inclui a intensidade. Em **Selected Layer**, Alpha registra a cobertura incluindo visibilidade, opacidade, máscara e a contribuição da imagem de pintura ou decalque, quando aplicável.

Grupos de camada, filtros e camadas mescladas utilizam **Composed Stack**, pois dependem de outras camadas. Use ilhas sem sobreposição para obter um resultado sem disputa entre faces. O bake é síncrono em Cycles CPU e pode demorar nas resoluções maiores.

[Documentação do bake no Blender 5.3](https://docs.blender.org/manual/en/5.3/render/cycles/baking.html).

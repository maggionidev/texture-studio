# Biblioteca local na etapa 12A

A biblioteca guarda uma **Fill Layer** como preset de material. Ela preserva os canais, a opacidade, os padrões procedurais e as máscaras da camada. Cada preset fica em um arquivo de biblioteca local do Blender, no diretório de dados do usuário da extensão, fora da pasta substituída em atualizações. O Asset Browser mostra a prévia nativa em esfera e permite pesquisa pelo nome. [Manual do Asset Browser para Blender 5.3](https://docs.blender.org/manual/en/5.3/editors/asset_browser.html)

## Salvar e aplicar

1. Em **Object Mode**, selecione um objeto com material Texture Studio e uma **Fill Layer**. Ajuste, por exemplo, **Base Color** e **Metallic**.
2. No inspetor do Workspace ou em **N > Texture Studio > Library**, clique em **Save Material Preset** e informe um nome. Aguarde a prévia aparecer no Asset Browser inferior. Salve um segundo preset para conferir que as duas miniaturas aparecem sem atualizar manualmente. Para abrir a biblioteca de novo no Workspace, clique em **Show Local Presets**.
3. Abra outro arquivo. Selecione uma malha com material Texture Studio e uma camada de cor diferente. Em **Library**, clique em **Apply Preset as Fill Layer**, pesquise o nome e confirme.
4. Confira a nova camada acima da pilha. Se o preset tiver máscara, a camada anterior deve continuar visível fora da cobertura. Altere a cor ou a máscara da nova camada e reaplique o preset. A segunda cópia deve recuperar os valores salvos.
5. Alterne entre **Layout** e o Workspace. Salve e reabra o arquivo para conferir a pilha e os valores.

O valor e a aparência finais dependem do material de destino quando a Fill Layer usa transparência, mistura ou máscara. A miniatura usa os valores base do material de origem abaixo da camada, sem compor o restante da pilha. Para aplicar nesta versão, use **Apply Preset as Fill Layer**. O arraste nativo de materiais do Blender altera a atribuição do material e deve ficar fora do teste da 12A.

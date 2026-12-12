# Importação PBR

## Material a partir de um ZIP ou pasta

Selecione uma malha com UVs em **Object Mode**. Em **Library**, no Workspace Texture Studio ou em **N > Texture Studio**, use **Import PBR ZIP** ou **Folder**. Escolha o ZIP ou confirme a pasta raiz no seletor. O importador busca as imagens também nas subpastas.

No Workspace, você pode soltar o ZIP sobre a viewport com a malha selecionada. Também pode soltar uma imagem da pasta para importar o conjunto daquela pasta. Para uma pasta inteira, use o seletor **Folder**. O manipulador de arraste do Blender identifica arquivos pela extensão. [API FileHandler do Blender 5.3](https://docs.blender.org/api/5.3/bpy.types.FileHandler.html)

Quando os mapas são identificados com segurança, o material é atribuído ao objeto automaticamente. A opção **Restore Previous Material** recupera a atribuição anterior. O importador abre somente as imagens escolhidas. Os arquivos de cena e metadados no ZIP ficam fora da importação. As imagens selecionadas são empacotadas para acompanhar o `.blend`.

## Como os mapas são identificados

O importador reconhece abreviações, separadores, diferenças entre maiúsculas e minúsculas e qualificadores como `2k`. Usa os nomes dos arquivos e, quando aplicável, os nomes das subpastas. Alguns exemplos:

| Nome ou trecho | Interpretação |
| --- | --- |
| `Color`, `BaseColor`, `Albedo`, `diff` | Base Color |
| `Roughness`, `rough`, `Glossiness` | Roughness. Glossiness é invertido. |
| `NormalGL`, `nor_gl`, `NormalDX` | Normal. Prefere OpenGL e inverte o verde quando usa DirectX. |
| `Displacement`, `disp`, `Height` | Altura ligada ao relevo |
| `Metalness`, `Metallic`, `AmbientOcclusion`, `AO` | Metalicidade e oclusão |
| `ARM`, `ORM` | Vermelho para AO, verde para Roughness, azul para Metallic. Mapas separados têm prioridade. |
| `Emission`, `Opacity`, `Alpha` | Emissão e opacidade |

## Rever canais, importar como camada ou criar máscara

Se houver mapas concorrentes ou sem identificação segura, o diálogo **Review PBR Maps** abre com os canais conhecidos preenchidos e os demais disponíveis para seleção manual. Escolha as imagens que correspondem a cada canal ou deixe vazios os que estiverem ausentes. Para revisar um conjunto reconhecido, use **Review ZIP Channels** ou **Review Folder**.

- **New Material** cria e atribui um material.
- **Fill Layer** acrescenta uma camada editável a um material Texture Studio. Canais ausentes continuam vindo das camadas abaixo.
- **Mask** usa a imagem escolhida com dados em escala de cinza em uma camada sem máscara. Use **Return to Material** para sair da prévia isolada.

O diálogo permite ajustar o espaço de cor, a inversão de glossiness, a conversão de Normal DirectX e os componentes de mapas combinados. Use **Save Local Preset** para guardar o resultado na biblioteca ou salve depois pelos controles de preset.

## Conferência rápida

- Importe **Concrete049**. Confira a cor, a rugosidade, o relevo, o AO e a preferência por `NormalGL` quando as duas variantes estiverem presentes.
- Importe **white_stucco_02** em um segundo objeto. Confira os arquivos da subpasta `textures` e o uso do canal azul do ARM, com AO e rugosidade vindos dos mapas separados.
- Renomeie duas imagens de teste para nomes genéricos e importe a pasta. O diálogo deve pedir a associação manual antes de alterar o objeto. Salve e reabra o `.blend` para conferir as imagens empacotadas.

# Exportação

O roadmap prevê bake unificado na etapa 14, consolidação e atlas na etapa 15 e perfis de exportação na etapa 16. Os perfis só serão documentados como disponíveis depois de validar mapas, espaços de cor e importação no destino. Unity URP, Unreal e glTF/GLB são os destinos a avaliar do modelo de documentação do projeto.

## Fluxo PBR planejado

1. Importe o conjunto por ZIP ou pasta e escolha criar um material, adicionar uma Fill Layer ou usar uma imagem como máscara. [Importação PBR](PBR_IMPORT.md)
2. Na etapa 14, escolha a camada selecionada ou a pilha composta como origem do bake. [Bake unificado](../agent/prompts/14-ETAPA.txt)
3. Na etapa 16, exporte os mapas selecionados em um ZIP PBR genérico. O teste de entrega cobre a reimportação desse arquivo como Fill Layer. [Perfis de exportação](../agent/prompts/16-ETAPA.txt)

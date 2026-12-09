# Registro de decisões

| Data | Etapa | Decisão | Alternativas e justificativa | Impacto |
| --- | --- | --- | --- | --- |
| 2026-12-09 | 01 | Usar o diretório atual como raiz Git | O diretório já se chama `blender-texture-studio` e contém o pacote de instruções. Um nível adicional duplicaria a raiz | Caminhos de código, teste e distribuição ficam diretamente sob `C:/dev/blender-texture-studio` |
| 2026-12-09 | 01 | Adotar Blender 5.3.0 para Windows como referência inicial, com formato de extensão | A instalação real oferece a API de instalação de extensões. Outras versões e plataformas exigem verificação própria | A matriz de compatibilidade cresce conforme evidência |
| 2026-12-09 | 01 | Separar UI, operadores, dados persistentes e composição nativa | Usar o motor e os datablocks do Blender mantém o fluxo offline e permite preservar os nós externos | Arquitetura detalhada em [ARCHITECTURE.md](../docs/ARCHITECTURE.md) |
| 2026-12-09 | 01 | Verificar render em processo Blender isolado com cena de fábrica | A sessão MCP ativa serve para detectar capacidades e fornece a captura inicial. Render em processo separado evita substituir a cena dessa sessão | Duas verificações de render independentes do addon |
| 2026-12-09 | 01 | Usar identidade de projeto no comando do commit | A identidade pessoal do Git não estava configurada. A identidade `Texture Studio <texture-studio@users.noreply.invalid>` fica restrita aos comandos desta entrega | Autoria local explícita sem alteração de configuração global |

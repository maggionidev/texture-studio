# Registro de decisões

| Data | Etapa | Decisão | Alternativas e justificativa | Impacto |
| --- | --- | --- | --- | --- |
| 2026-12-09 | 01 | Usar o diretório atual como raiz Git | O diretório já se chama `blender-texture-studio` e contém o pacote de instruções. Um nível adicional duplicaria a raiz | Caminhos de código, teste e distribuição ficam diretamente sob `C:/dev/blender-texture-studio` |
| 2026-12-09 | 01 | Adotar Blender 5.3.0 para Windows como referência inicial, com formato de extensão | A instalação real oferece a API de instalação de extensões. Outras versões e plataformas exigem verificação própria | A matriz de compatibilidade cresce conforme evidência |
| 2026-12-09 | 01 | Separar UI, operadores, dados persistentes e composição nativa | Usar o motor e os datablocks do Blender mantém o fluxo offline e permite preservar os nós externos | Arquitetura detalhada em [ARCHITECTURE.md](../docs/ARCHITECTURE.md) |
| 2026-12-09 | 01 | Verificar render em processo Blender isolado com cena de fábrica | A sessão MCP ativa serve para detectar capacidades e fornece a captura inicial. Render em processo separado evita substituir a cena dessa sessão | Duas verificações de render independentes do addon |
| 2026-12-09 | 01 | Usar identidade de projeto no comando do commit | A identidade pessoal do Git não estava configurada. A identidade `Texture Studio <texture-studio@users.noreply.invalid>` fica restrita aos comandos desta entrega | Autoria local explícita sem alteração de configuração global |
| 2026-12-09 | 02 | Publicar a fundação como 0.1.0, com versão mínima 5.3.0 e licença GPL-3.0-or-later | A versão mínima segue a instalação verificada. O texto da licença acompanha o pacote, a partir da cópia incluída no Blender | ZIP instalável offline e matriz inicial verificável |
| 2026-12-09 | 02 | Usar quatro painéis nativos e UI informativa | O escopo entrega a fundação e reserva operações a etapas próprias | Ordem e presença verificáveis na barra N |
| 2026-12-09 | 02 | Usar perfil, preferências, extensões e pasta temporária isolados nos testes | O MCP conecta à sessão do usuário. Um processo gráfico separado permite validar instalação e captura sem alterar essa cena | Arquivos de teste removidos ao encerrar o processo |
| 2026-12-09 | 03 | Usar vínculo de material por objeto no slot ativo | Alterar o vínculo de dados da malha afetaria objetos que a compartilham. Preservar a atribuição anterior permite restaurá-la | O primeiro slot de uma malha compartilhada exige cópia local |
| 2026-12-09 | 03 | Encapsular o Principled, o Normal Map e o Bump em um grupo nativo com IDs persistentes | Sockets nativos armazenam os valores no `.blend` e permitem alterações incrementais | O shader continua funcionando com a extensão desativada |
| 2026-12-09 | 03 | Usar AO como multiplicador da cor e Height como entrada de bump | Principled não tem entrada AO separada e bump preserva a geometria | O relevo visível depende de variação espacial na entrada Height |

# Registro de testes

## 2026-12-09 · Etapa 01

| Teste | Procedimento | Resultado observado | Estado |
| --- | --- | --- | --- |
| Conexão MCP | `get_addon_status` e `get_scene_info` | Blender 5.3.0, cena vazia em modo Object. Protocolo 17, servidor espera 19 | Passou com limitação |
| Python e API | `execute_blender_code` consultou `bpy.app`, motores registrados e RNA do operador de instalação | Python 3.13.13, build `02f0899d78e3`, Cycles incluído; Eevee, Workbench e Cycles registrados; `EXTENSIONS_OT_package_install_files` disponível | Passou |
| Captura de viewport | `look(mode="viewport", shading="solid", max_size=768)`; inspeção visual e verificação do PNG | Grade e cursor 3D, sem objetos visíveis. PNG de 768 × 429 em [viewport-mcp.png](screenshots/01_preparacao/viewport-mcp.png) | Passou com efeito na sessão |
| Preservação da sessão | Comparação de motor, quantidade de objetos, seleção e estado de salvamento antes e depois | Eevee, zero objetos e zero selecionados, sem `.blend` salvo. O indicador `bpy.data.is_dirty` passou de `False` para `True` | Limitação registrada em [BUG_LOG.md](BUG_LOG.md) |
| Render em instância separada | Blender 5.3.0 com `--background --factory-startup --python-exit-code 1 --python-expr`; cena de fábrica renderizada uma vez por motor | `RENDER_OK BLENDER_EEVEE` e `RENDER_OK CYCLES`, saída 0. Cada PNG tinha 32 × 32 e variação no canal vermelho acima de 0,05. Cycles em CPU, uma amostra, e Eevee com uma amostra. Saídas temporárias removidas | Passou |
| Estrutura e Git | Validar arquivos esperados, links locais, estados no roadmap, `git check-ignore`, `git diff --cached --check`, `git rev-parse HEAD` e `git status --short --branch` | Estrutura, links e cinco padrões de exclusão conferidos. A revisão detectou e corrigiu uma linha vazia final em `.gitignore`. Commit inicial `e285aa3` verificado em `main` limpa | Passou |
| Unitários, integração e regressão do addon | Aplicáveis a partir da implementação | A etapa 01 valida o ambiente e a estrutura. Os testes de funções, operadores, persistência e interface dependem do addon | Aguardando etapa correspondente |
| Interação e distribuição | Clique por coordenadas, aparência de materiais, instalação do ZIP e Cycles em GPU | Clique e aparência reservados a uma cena de teste dedicada, instalação depende do pacote e render Cycles desta etapa usou CPU | Não executado |

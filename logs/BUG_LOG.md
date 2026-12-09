# Registro de ocorrências

| ID | Data | Etapa | Reprodução | Causa | Correção ou contorno | Reteste | Estado |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PREP-01 | 2026-12-09 | 01 | Primeira sonda consultou `bl_idname` diretamente em subclasses de `RenderEngine` | `HydraRenderEngine` não expõe esse atributo | Consultar a lista de identificadores aceitos pela propriedade RNA | Eevee, Workbench e Cycles confirmados via Python. Eevee e Cycles renderizaram em processo separado | Corrigido na sonda |
| PREP-02 | 2026-12-09 | 01 | `get_addon_status` sinalizou divergência de protocolo | Complemento anuncia 17, servidor espera 19 | Usar as capacidades verificadas na conexão atual | Consulta de cena, Python e captura sólida responderam | Limitação do ambiente |
| PREP-03 | 2026-12-09 | 01 | Após a sonda e `look` em viewport, `bpy.data.is_dirty` passou a `True` | A operação exata que marcou a sessão não foi isolada | Preservar a sessão sem salvar ou recarregar. Usar instância de teste dedicada em novas capturas | Motor, objetos, seleção e ausência de arquivo salvo conferidos após a captura | Limitação observada |
| PREP-04 | 2026-12-09 | 01 | Após `git init`, o shell isolado falhou ao criar novos processos. Fora dele, o Git detectou proprietário diferente para `.git` | A falha de inicialização do shell não foi isolada. O Git identificou contas distintas dentro e fora do sandbox | Usar a execução autorizada com `git -c safe.directory=C:/dev/blender-texture-studio` | `git status` reconheceu a branch `main` | Contornado na preparação |

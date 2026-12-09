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

## 2026-12-09 · Etapa 02 · Blender 5.3.0 no Windows

| Teste | Procedimento | Resultado observado | Estado |
| --- | --- | --- | --- |
| Manifesto e empacotamento | `scripts/build.py` com o Blender local | Manifesto e ZIP aceitos pelo validador do Blender. Pacote 0.1.0 tem manifesto, código e licença, sem cache Python | Passou |
| Registro e recarga | `scripts/test.py` em segundo plano, `tests/unit/test_lifecycle.py` | Três testes passaram: ciclos repetidos, reversão após falha simulada e recarga preservando o estado de ativação | Passou |
| Instalação e regressão | ZIP instalado com `bpy.ops.extensions.package_install_files` em repositório local descartável com modo offline | Instalação e ativação confirmadas. Desativação, reativação e recarga preservaram objetos, seleção, motor, UVs, vínculos de materiais e nós da cena de teste com cubo, esfera, plano e cilindro | Passou |
| Vista gráfica | `scripts/test.py --screenshots logs/screenshots/02_fundacao`; atalho N simulado, aba selecionada pela API | Barra lateral abriu. Aba Texture Studio exibiu Layers, Procedural, Library e Bake, com textos legíveis e sem sobreposição. [Antes](screenshots/02_fundacao/01-before-install.png) e [depois da reativação](screenshots/02_fundacao/02-after-reactivation.png) | Passou |
| Sessão ativa via MCP | Inspeção sem instalar a extensão nessa sessão. Verificação de cabeçalhos dos PNGs nas evidências do projeto | Sessão ativa observada sem Texture Studio, com cena vazia, Eevee e o mesmo estado pendente já registrado na etapa 01 | Passou |
| Validação manual complementar | Fluxo por cliques de Preferências, recolher e expandir por clique, atualização pela interface | A instalação e o ciclo de ativação foram exercitados pela API. A versão 0.1.0 é o primeiro ZIP | Não executado |

## 2026-12-09 · Etapa 03 · Blender 5.3.0 no Windows

| Teste | Procedimento | Resultado observado | Estado |
| --- | --- | --- | --- |
| Build e instalação | `scripts/build.py`; instalar ZIP em perfil descartável e executar os três testes unitários da fundação | Fonte e ZIP aceitos. Registro, desregistro, recarga e recuperação de registro parcial passaram | Passou |
| Atualização | Instalar 0.1.0 e reinstalar com o ZIP 0.2.0 pelo operador nativo com substituição habilitada | Classes antigas removidas, classes novas registradas e criação de material disponível. `PBR_UPGRADE_0_1_TO_0_2_OK` | Passou |
| Atribuições e conflitos | Cubo, esfera, plano, cilindro e cópias com malha compartilhada; nós e slots de origem, saída Surface desconectada e parâmetros alterados pelo grupo | Material externo, outro slot, índices de face, malhas compartilhadas e nó externo preservados. A saída desconectada impediu acesso aos controles do grupo | Passou |
| Persistência e restauração | Salvar e reabrir em perfil separado com material e grupo renomeados; comparar valores e ligações; restaurar atribuições DATA, OBJECT e originalmente vazia | IDs e valores persistiram. Três restaurações corretas, incluindo recuperação de um material vinculado só ao objeto. `PBR_PERSISTENCE_AND_RESTORE_OK` | Passou |
| Render | Renderizar o plano com a extensão desativada e comparar o pixel central para emissão azul e Alpha 1/0 | Eevee e Cycles em CPU produziram cor e opacidade esperadas. `PBR_RENDER_OK` nos dois motores | Passou |
| Interface e aparência | Atalho N simulado; criação e ajuste por operadores e sockets; inspeção visual no Material Preview | Botão e rótulos legíveis. Cubo azul e esfera laranja visíveis. [Antes da criação](screenshots/03_materiais_pbr/02-after-reactivation.png) e [depois](screenshots/03_materiais_pbr/03-managed-materials.png) | Passou |
| Sessão ativa | Consultar pelo MCP sem instalar a extensão na sessão | Cena vazia com Eevee e mesmo estado pendente registrado na etapa 01. PNGs das evidências validados pelo cabeçalho | Passou |
| Testes complementares | Cliques dos controles e Undo/Redo interativo, mapas externos de normal e altura e render Cycles em GPU | Valores e ligações de Normal e Height foram verificados nos testes de grafo e de persistência. O teste gráfico usou os operadores por API | Não executado |

## 2026-12-09 · Etapa 04A · Blender 5.3.0 no Windows

| Teste | Procedimento | Resultado observado | Estado |
| --- | --- | --- | --- |
| Build e regressão | `scripts/build.py` e `scripts/test.py` em perfis descartáveis | Manifesto e ZIP validados, três testes unitários e integrações da fundação e PBR passaram | Passou |
| Atualização | Instalação da 0.2.0, criação de material e atualização para 0.3.0 antes da primeira camada | Cor e roughness do PBR anterior preservados nas entradas da pilha | Passou |
| Composição por canal | Três camadas com emissão vermelha, rugosidade e emissão verde parcial. Comparar pixels centrais após reordenar e ocultar | Eevee mostrou verde, vermelho e verde, respectivamente. Ajuste de opacidade conservou as referências de todas as ligações existentes | Passou |
| Edição e persistência | Renomear, duplicar, remover, alterar ordem e visibilidade, salvar e reabrir | IDs, ordem, nomes e visibilidade persistiram. Duplicata recebeu ID próprio. Ao remover a última camada, a base continuou ligada. Cycles CPU renderizou o resultado persistido com a extensão desativada | Passou |
| Preservação de ligações | Ligar um nó externo ao PBR antes da pilha e depois alterar uma ligação no interior da pilha | Operações que modificariam as ligações foram canceladas. Nós e conexões externas permaneceram | Passou |
| Undo/Redo e interface | Cena de teste na interface, atalho N simulado, duplicação por operador e chamada do Undo/Redo nativo | Undo removeu a duplicata e Redo a recuperou. Três camadas e efeito de cor visíveis em Material Preview. [Antes](screenshots/04a_fill_layers/03-managed-materials.png) e [depois](screenshots/04a_fill_layers/04-fill-layers.png) | Passou |
| Sessão ativa via MCP | Inspeção somente leitura da cena e das evidências | Um cubo em Eevee, sem interferência da instalação de teste. PNGs antes e depois reconhecidos pelo cabeçalho | Passou |
| Testes complementares | Cliques individuais no painel e nos seletores de cor; render em Cycles GPU | A verificação gráfica usou operações por API. Grupos e cópia entre materiais são escopo da 04B | Não executado |

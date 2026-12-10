# Texture Studio — regras permanentes

## Objetivo
Addon Blender simples, offline e não destrutivo, inspirado em ferramentas de pintura por camadas. Use bpy, Principled BSDF e nodes nativos encapsulados em Node Groups. O usuário não deve precisar abrir o Shader Editor. Ofereça o Workspace Texture Studio e mantenha os painéis da barra N nos Workspaces convencionais: Layers, Procedural, Library, Bake. As duas interfaces devem ler e editar os mesmos dados e usar os mesmos operadores. Priorize estabilidade, simplicidade, fidelidade, manutenção e desempenho.

## Estrutura
Raiz: `./blender-texture-studio/`. Código em `addon/texture_studio/` (manifesto e registro, core, layers, materials, procedural, masks, painting, tools, decals, text, library, baking, ui, operators, properties, utils, assets). Testes em `tests/` (unit, integration, scenes); scripts em `scripts/` (build.py, test.py, create_test_scene.py); distribuição em `dist/`; documentação em `docs/`; logs em `logs/`. Na raiz: README.md, AGENTS.md, ROADMAP.md, CHANGELOG.md, .gitignore. Crie módulos conforme a necessidade, sem placeholders apresentados como prontos.

## Aprovação obrigatória
Para iniciar a etapa 02, registre a aprovação explícita da etapa 01 e aguarde uma nova instrução do usuário solicitando a execução de `prompts/02_fundacao.txt`.

Execute exclusivamente o TXT da etapa solicitada. Leia estado do Git, roadmap, logs e aprovações no início. Não implemente a próxima etapa sem aprovação explícita da anterior E uma nova instrução do usuário. Se uma etapa for grande, subdivida em entregas pequenas e pare para aprovação de cada uma. Aprovação deve identificar etapa/versão ou ser inequívoca no contexto. Registre a aprovação real; nunca invente. Rejeição exige correção, reteste, novo commit e nova entrega. Ao terminar, pare em AGUARDANDO APROVAÇÃO. Não confunda testes do agente com aprovação humana.

## Ciclo de entrega
Defina critérios; implemente; teste unidade e integração; teste regressão; inspecione no Blender MCP quando possível; corrija; atualize docs, changelog, roadmap e logs; revise diff; commit local; gere ZIP instalável quando aplicável; entregue roteiro de teste manual, resultados esperados, limitações e hash. Não avance com falhas críticas. Registre testes não executados e motivo. Se bloqueado, pare e explique. Na preparação, ainda não se exige ZIP do addon.

## Git
Inicialize apenas se não existir repositório do projeto. Commits pequenos por funcionalidade ou correção, Conventional Commits em inglês. Não faça push, não reescreva histórico, não descarte mudanças do usuário. Ignore caches, backups, ambientes, credenciais e builds; versione documentação e logs. Registre a referência do commit de implementação em um commit posterior de registro se necessário (não tente inserir o próprio hash no mesmo commit). Tags semânticas somente após aprovação e validação. Não altere configurações globais do Git sem autorização.

## MCP e segurança
Detecte versão Blender, suporte Cycles/Eevee, execução Python, captura e interações disponíveis. Use MCP para registrar/recarregar, testar operadores, inspecionar nodes e imagens e validar aparência. Preserve cena, materiais e arquivos do usuário; prefira instância/arquivo de teste separado, sem substituir cena ativa não salva. Se MCP não permitir alguma ação, use Blender background quando viável e registre limitações. Não declare que observou resultados sem evidência. Não modifique arquivos fora do projeto sem necessidade/autorização, exceto instalação de teste autorizada.

## Engenharia
Código e identificadores em inglês, documentação em português BR. Compatibilidade baseada na versão instalada e documentação oficial. Separe UI, dados e lógica; IDs persistentes; registro/desregistro seguros; undo/redo quando aplicável; persistência .blend; imagens pintadas salvas ou empacotadas; materiais válidos sem addon quando possível. Preserve nodes externos, avise sobre conflitos de edição manual. Atualize parâmetros incrementalmente; evite reconstrução desnecessária. Trate espaços de cor, normal/height e canais escalares corretamente. Não dependa de serviços pagos. Teste com cubo, esfera, plano, cilindro, múltiplas peças, materiais e UVs. Valide resultados, não só ausência de exceções. Não desative testes para passar.

Em cada etapa que altere uma funcionalidade de interface, entregue o fluxo correspondente no Workspace Texture Studio na mesma versão. Mantenha o acesso pela barra N nos Workspaces convencionais. Use os mesmos operadores e dados nos dois pontos de acesso e reutilize os controles quando couber. Em arquivos que já tenham o Workspace salvo, preserve a disposição personalizada dos editores ao atualizar a extensão.

## Logs obrigatórios
Mantenha registros cronológicos em logs/DEVELOPMENT_LOG.md, TEST_LOG.md, DECISIONS.md, BUG_LOG.md e APPROVALS.md. Registre data, etapa, arquivos, ações, comandos relevantes, resultados, evidências, erros, correções, decisões e próximos passos. Não registre segredos nem invente testes. Atualize README, ROADMAP, CHANGELOG e docs pertinentes em cada entrega. Estados: planejada, em andamento, implementada, testada, bloqueada, aguardando aprovação, aprovada/rejeitada. Só marque aprovada após manifestação do usuário.

## Entrega ao usuário
Informe versão, caminho do ZIP, instalação/atualização, passos de teste manual, resultados esperados, testes realizados e não realizados, bugs/limitações, commit e estado. Aguarde aprovação. Após aprovação, registre-a e aguarde a próxima instrução.

## Validação visual e experiência do usuário

O Codex possui acesso ao Blender MCP, incluindo a capacidade de visualizar a tela do Blender.

Utilize essa capacidade para validar efetivamente cada funcionalidade implementada.

- Inspecione visualmente a interface após cada alteração.
- Verifique o posicionamento dos botões, sliders, ícones e painéis.
- Identifique problemas de alinhamento, espaçamento e organização.
- Verifique se a interface é intuitiva e consistente com o Blender.
- Teste os operadores e interações que o MCP permitir.
- Observe visualmente os resultados dos materiais e texturas.
- Compare os resultados esperados com os resultados obtidos.
- Capture imagens antes e depois de alterações relevantes.
- Utilize as capturas como evidências de validação.
- Salve evidências relevantes em `logs/screenshots/`, organizadas por funcionalidade.
- Corrija problemas visuais antes de entregar a funcionalidade para aprovação.
- Registre no log quaisquer interações que não puderam ser testadas.

Sempre que possível, teste a funcionalidade como um usuário real, utilizando a interface do addon, e não apenas executando diretamente suas funções Python.

Ao alterar os controles do Texture Studio, execute a regressão gráfica do Workspace com `scripts/test.py --screenshots <pasta>`. Verifique a sincronização nos dois sentidos com os painéis abertos, a troca para um Workspace convencional e a preservação do material ao reabrir o `.blend`.

A ausência de erros no código não significa que uma funcionalidade esteja funcionando corretamente.

A validação realizada pelo Codex não substitui a aprovação manual do usuário.

Preserve a cena original do usuário e utilize cenas de teste separadas.

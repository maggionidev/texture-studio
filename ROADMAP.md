# Roadmap

Cada etapa após a primeira começa mediante aprovação explícita da anterior e nova instrução do usuário.

O Workspace Texture Studio acompanha todas as etapas seguintes. Novos fluxos de interface entram na mesma entrega no Workspace e mantêm um ponto de acesso pela barra N. A validação confere a sincronização em tempo real dos controles compartilhados, a troca de Workspace e a persistência do material no `.blend`.

- [x] 01 — Preparação do projeto — aprovada em 2026-12-09

- [x] 02 — Fundação e interface — aprovada em 2026-12-09 (0.1.0)

- [x] 03 — Materiais PBR — aprovada em 2026-12-09 (0.2.0)

- [x] 04 — Sistema de camadas — aprovada em 2026-12-09 (0.4.0)
  - [x] 04A — Fill Layers e composição por canal — aprovada em 2026-12-09 (0.3.0)
  - [x] 04B — Grupos e cópia entre materiais — aprovada em 2026-12-09 (0.4.0)

- [x] 05 — Máscaras e mesclagem — aprovada em 2026-12-10 (0.6.2)
  - [x] 05A — Máscaras de imagem e ruído — aprovada em 2026-12-09 (0.5.0)
  - [x] 05B — Modos de mesclagem, normal e bump — aprovada em 2026-12-10 (0.6.2)

- [x] 06 — Texturas procedurais — aprovada em 2026-12-10 (0.7.4)
  - [x] 06A — Padrões individuais, controles e coordenadas UV, Object e Generated — aprovada em 2026-12-10 (0.7.0)
  - [x] 06B — Combinação de padrões e projeção triplanar no Procedural, com bake de prova — aprovada em 2026-12-10 (0.7.4)
    - [x] 06B1 — Combinação de padrões na mesma Fill Layer — aprovada em 2026-12-10 (0.7.2)
    - [x] 06B2 — Projeção triplanar e bake de prova — revisão de fidelidade aprovada em 2026-12-10 (0.7.4)

- [x] Workspace Texture Studio — layout dedicado para as funcionalidades da 0.7.0, aprovado em 2026-12-10 (0.7.1). Entrega autorizada à parte.

- [x] 07 — Pintura e borracha na viewport e nas ferramentas do Workspace — aprovada em 2026-12-10 (0.10.0)
  - [x] 07A — Paint Layers de Base Color, pincel e borracha em 3D e 2D — aprovada em 2026-12-10 (0.8.1)
  - [x] 07B — Paint Masks e controles preto/branco — aprovada em 2026-12-10 (0.9.0)
  - [x] 07C — Pintura nos demais canais PBR — aprovada em 2026-12-10 (0.10.0)

- [x] 08 — Balde seletivo — aprovada em 2026-12-11 (0.12.0)
  - [x] 08A — Preenchimentos por geometria e seleção — aprovada em 2026-12-10 (0.11.0)
  - [x] 08B — Flood Fill 2D por tolerância — aprovada em 2026-12-11 (0.12.0)

- [x] 09 — Decalques — aprovada em 2026-12-11 (0.14.0)
  - [x] 09A — Decal Layer de Base Color com projeção localizada — aprovada em 2026-12-11 (0.13.2), com revisão do recorte adiada
  - [x] 09B — Demais canais PBR, relevo e avaliação de gizmos — aprovada em 2026-12-11 (0.14.0)

- [x] 10 — Textos personalizados — aprovada em 2026-12-11 (0.15.0)

- [x] 11 — Filtros e efeitos — aprovada em 2026-12-11 (0.17.0)
  - [x] 11A — Filtros por camada e canal — aprovada em 2026-12-11 (0.16.0)
  - [x] 11B — Máscaras de desgaste, cavidades, altura, poeira, sujeira, ferrugem e arranhões — aprovada em 2026-12-11 (0.17.0)

- [ ] 12 — Biblioteca e presets integrados à área inferior do Workspace — 12B aprovada
  - [x] 12A — Preset local de material a partir de uma Fill Layer, prévia em esfera e aplicação pelos painéis — aprovada em 2026-12-11 (0.18.1).
  - [x] 12B — Aplicar o preset como Fill Layer por arraste sobre o objeto sob o cursor — correção v0.19.1 aprovada em 2026-12-11.
  - [ ] 12C — Presets de camada e máscara, categorias, duplicação, exclusão e importação/exportação.
    - [x] Abertura automática da biblioteca e exclusão de presets de material — v0.22.4, aprovada em 2026-12-12.
  - [ ] 12D — Coleção inicial de presets procedurais incluídos na extensão.

- [x] Ferramentas antecipadas da etapa 14, aprovadas em 2026-12-11
  - [x] Apply Mask — aprovada em 2026-12-11 (0.20.0)
  - [x] Mesclar camadas consecutivas — aprovada em 2026-12-11 (0.21.2)

- [ ] 13 — Importação PBR de pasta ou ZIP por arrastar e soltar, com criação de material, Fill Layer ou máscara a partir de um mapa — planejada

- [ ] 14 — Bake PBR de camada isolada ou pilha composta, mesclagem de camadas consecutivas em uma Fill Layer e aplicação de máscara à camada ativa, com controles no Workspace e na barra N — planejada

- [ ] 15 — Consolidação e atlas — planejada

- [ ] 16 — Exportação de camada isolada ou pilha composta em ZIP PBR reimportável e perfis para outros destinos — planejada

- [ ] 17 — Otimização e estabilidade — antecipada por solicitação do usuário ([prompt](prompts/17_estabilidade.txt))
  - [ ] 17A — Otimizações rejeitadas. A 0.22.2 remove a pausa e restaura a validação anterior. Remoção aprovada em 2026-12-12 (0.22.2). A latência do Eevee segue pendente.

- [ ] 18 — Empacotamento final — planejada

- [ ] 19 — Expansão incremental da biblioteca de presets após a distribuição — planejada ([prompt](prompts/19_colecoes_de_presets.txt))
  - [ ] 19A — Materiais PBR, com variações de concreto, ferrugem e madeira
  - [ ] 19B — Acabamentos e máscaras, com desgaste em bordas, lascas, riscos e sujeira
  - [ ] 19C — Padrões repetíveis, com grades, grelhas, faixas e formas geométricas

# Desenvolvimento

Na etapa 01, a referência é Blender 5.3.0 para Windows, build `02f0899d78e3`, com Python 3.13.13 integrado. As APIs devem ser validadas nessa instalação. Qualquer ampliação da matriz exige teste na versão e na plataforma de destino.

O código será mantido em `addon/texture_studio/`, com scripts de build e testes em `scripts/`. O ZIP será montado com as ferramentas de extensão do próprio Blender e gravado em `dist/`. [Guia oficial de extensões](https://docs.blender.org/manual/en/5.0/advanced/extensions/getting_started.html).

## Fluxo de trabalho

1. Confira `git status --short --branch`, o roadmap e os logs. Execute apenas o TXT autorizado.
2. Valide lógica isolada em `tests/unit/` e API do Blender em `tests/integration/`. Execute a integração com `blender --background --factory-startup --python-exit-code 1 --python <script>`.
3. Use o MCP para inspeção da interface e operadores em uma cena de teste separada. Confirme antes se a sessão conectada contém trabalho do usuário. Guarde capturas em `logs/screenshots/<funcionalidade>/`.
4. Atualize a documentação e os logs, revise o diff e faça commit local em inglês. Registre a aprovação humana antes de iniciar outra etapa e aguarde a nova instrução.

Na sessão de referência, o MCP anunciou inspeção de cenas e objetos, execução Python, captura de viewport, consulta da API e seleção por coordenadas. Foram exercitadas inspeção, execução Python e captura da viewport. A seleção por coordenadas e a interação pela interface ficam para validação em cena dedicada.

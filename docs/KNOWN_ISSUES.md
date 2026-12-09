# Limitações conhecidas

## Versão 0.4.0

- Grupos ficam no nível principal. Cada Fill Layer pode pertencer a um grupo.
- A cópia entre materiais exige sockets de ajuste sem ligações de entrada externas no ramo escolhido. Uma ligação manual é preservada na origem e a operação é cancelada antes de alterar o destino.
- Uma ligação externa numa entrada PBR ou uma edição das ligações da pilha pode impedir alterações estruturais pela aba Layers. A mensagem do painel indica o conflito.
- Quando uma cópia nativa de Material compartilha o mesmo datablock da pilha, a edição da pilha pela interface fica indisponível até que a pilha tenha usuário único. Vários objetos que usam o mesmo Material compartilham intencionalmente suas camadas.

## Versão 0.2.0

- A interface edita valores uniformes por material. Height precisa de uma fonte espacial para produzir relevo visível. Importação de mapas, procedurais, camadas e bake pertencem às etapas correspondentes.
- A primeira atribuição a uma malha sem slots e compartilhada cria uma cópia local para evitar alterações em outros objetos. Restaurar a atribuição preserva essa cópia e as edições de malha que ela possa conter.
- A restauração requer o mesmo material no slot original. Se os slots forem reordenados manualmente, a atribuição anterior continua no registro do objeto e o material de origem pode ser reassociado em Material Properties.

## Validação do ambiente

- O complemento MCP conectado anuncia protocolo 17 e o servidor espera 19. Inspeção de cena, Python e captura sólida de viewport responderam. Operadores de interface, seleção por coordenadas e captura com materiais ainda dependem de validação dedicada.
- Na sessão ativa, após a sonda e a captura da viewport, o Blender passou a sinalizar alterações pendentes. A cena observada continuou vazia, sem seleção e com Eevee, e nenhum `.blend` foi salvo. Use uma instância de teste para futuras capturas da interface.
- O alcance da validação de motores foi a cena de fábrica do Blender 5.3.0 no Windows, renderizada com Eevee e com Cycles configurado para CPU. Cycles em GPU e outras versões e plataformas permanecem fora da matriz verificada.

# Limitações conhecidas

- O complemento MCP conectado anuncia protocolo 17 e o servidor espera 19. Inspeção de cena, Python e captura sólida de viewport responderam. Operadores de interface, seleção por coordenadas e captura com materiais ainda dependem de validação dedicada.
- Na sessão ativa, após a sonda e a captura da viewport, o Blender passou a sinalizar alterações pendentes. A cena observada continuou vazia, sem seleção e com Eevee, e nenhum `.blend` foi salvo. Use uma instância de teste para futuras capturas da interface.
- O alcance da validação de motores foi a cena de fábrica do Blender 5.3.0 no Windows, renderizada com Eevee e com Cycles configurado para CPU. Cycles em GPU e outras versões e plataformas permanecem fora da matriz verificada.

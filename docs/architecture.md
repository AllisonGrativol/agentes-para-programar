# Arquitetura — Agentes para Programar

## Visão geral

Framework de fluxo estruturado para agentes de desenvolvimento: planejar, executar, testar e revisar.

## Componentes planejados

- Entrada e validação: planejamento, execução supervisionada, testes, revisão e registro de decisões.
- Núcleo: regras isoladas da interface, para facilitar testes.
- Saída: resultados legíveis para pessoas e, quando fizer sentido, formato estruturado para automação.
- Observabilidade: logs sem segredos e mensagens acionáveis.

## Princípios

- Começar pelo menor fluxo completo.
- Não coletar nem enviar dados sem necessidade explícita.
- Falhar de forma segura e explicar o limite encontrado.
- Manter exemplos reproduzíveis e testes junto do código.

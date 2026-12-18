# Agentes para Programar

![Agentes para Programar](assets/banner.svg)

<p align="center"><img src="assets/logo.svg" alt="Logotipo Agentes para Programar" width="120"></p>

Orquestrador local de agentes de programação **por regras**: você descreve a
tarefa e ele quebra em um plano com agentes nomeados por papel — Analista,
Implementador, Testador e Revisor —, gera o scaffold inicial do projeto e um
relatório Markdown com checklist.

> **Status:** MVP funcional testado em 2026-12-17 (10 testes automatizados passando).

## O que ele faz (e o que não faz)

- Plano em 4 fases (análise, implementação, testes, revisão), cada uma com
  agente responsável, objetivo e checklist marcável.
- Scaffold a partir de templates embutidos: `python`, `cli` ou `web`
  (detectado pela descrição ou forçado com `--tipo`).
- Relatório Markdown do plano, na tela ou salvo com `--relatorio`.
- Opcional: `--url-ia` pede um comentário a um servidor local de modelos
  compatível com API de chat estilo OpenAI. Se ele não responder, o relatório
  avisa e o plano por regras continua valendo.
- **Os agentes são papéis de um plano por regras, não modelos autônomos.**
  Sem `--url-ia`, funciona 100% por regras locais e diz isso na saída.
- **Nunca executa o código gerado** e não sobrescreve pasta existente sem
  `--sobrescrever` explícito.

## Instalação

Só precisa de Python 3.11+ (biblioteca padrão, sem dependências):

```bash
git clone https://github.com/AllisonGrativol/agentes-para-programar.git
cd agentes-para-programar
python3 src/main.py --help
```

## Uso

```bash
python3 src/main.py "criar uma CLI que soma números" --scaffold ./projetos --relatorio plano.md
```

Saída real:

```text
Relatório salvo em plano.md (100% por regras locais, sem modelo de IA).
Scaffold com 5 arquivos gerado (não executado).
```

Isso cria `projetos/criar-uma-cli-que-soma-numeros/` com `README.md`,
`.gitignore`, `src/main.py`, `src/__init__.py` e `tests/test_main.py`, e um
`plano.md` começando assim:

```markdown
# Plano: criar uma CLI que soma números

- Projeto sugerido: `criar-uma-cli-que-soma-numeros` (template cli)
- Origem do plano: regras locais (sem modelo de IA)

## 1. Análise — agente Analista
...
- [ ] Reescrever o objetivo com suas palavras: criar uma CLI que soma números
```

Outros exemplos:

```bash
python3 src/main.py "fazer um site pessoal"            # plano na tela, template web detectado
python3 src/main.py "biblioteca de datas" --tipo python --scaffold ./projetos
python3 src/main.py "criar uma CLI" --url-ia http://127.0.0.1:8080 --modelo meu-modelo
```

## Testes

```bash
python3 -m unittest discover -s tests -v
```

10 testes, sem rede externa: plano e agentes, detecção de tipo, scaffold em
pasta temporária, proteção contra sobrescrever, relatório Markdown e o
comentário opcional de IA contra um servidor falso local.

## Limites honestos

- O plano é um roteiro por regras: ele organiza o trabalho, não programa por você.
- Os templates são pontos de partida simples, com `TODO` onde a lógica real entra.
- O comentário de IA é opcional e depende do seu servidor local; sem ele, nada quebra.

## Estrutura

```text
.
├── assets/banner.svg
├── docs/architecture.md
├── src/main.py
├── tests/test_main.py
├── .gitignore
├── LICENSE
├── PROMPT-MUSE.md
└── README.md
```

## PROMPT PARA COLOCAR NO MUSE

Copie o texto abaixo e cole no Muse para ele instalar, implementar, testar e deixar esta ferramenta funcionando no seu computador:

```text
Muse, instale e deixe funcionando neste computador a ferramenta Agentes para Programar.

Repositório: https://github.com/AllisonGrativol/agentes-para-programar
O que ela é: Framework de fluxo estruturado para agentes de desenvolvimento: planejar, executar, testar e revisar.
Topics do projeto: python, agents, developer-tools, workflow, automation, educacao

Faça tudo, nesta ordem, sem pular etapa:

1. ANALISE O REPOSITÓRIO INTEIRO antes de programar: README.md, docs/architecture.md, descrição, topics e estrutura de pastas. Entenda qual é a ferramenta, para quem ela serve e qual é o menor funcionamento real e útil dela. Se algo estiver ambíguo, escolha a opção mais simples e segura e me diga o que escolheu.

2. IMPLEMENTE O CÓDIGO COMPLETO E FUNCIONAL dentro de src/, certinho e organizado: ponto de entrada claro (ex.: src/main.py ou CLI equivalente), código limpo e comentado em português onde ajudar, mensagens de erro claras, sem senha/token/dado pessoal no código, e requirements.txt ou pyproject.toml quando houver dependências (prefira biblioteca padrão e ferramentas gratuitas). Nada de código de mentira, função vazia ou "TODO" no caminho principal.

3. CRIE TESTES em tests/ cobrindo o caminho principal e os erros mais comuns, e RODE os testes até todos passarem. Se um teste falhar, corrija o código, não o teste só para passar.

4. INSTALE A FERRAMENTA NESTE COMPUTADOR: baixe/clone o repositório, instale as dependências, configure o que for preciso e deixe um comando ou atalho pronto para eu usar. Peça minha confirmação antes de instalar algo fora da pasta do projeto ou que peça permissão de administrador, e não apague meus arquivos.

5. DOCUMENTE INSTALAÇÃO E USO passo a passo no README, em português brasileiro simples, com exemplos reais de comando (entrada e saída esperada), para qualquer pessoa saber utilizar a ferramenta certinho sem precisar adivinhar nada. Atualize o README somente com o que foi realmente implementado e testado — nunca apresente como pronto algo que não funciona.

6. ORGANIZE AS IMAGENS: mantenha o banner em assets/banner.svg referenciado no topo do README e, quando fizer sentido, adicione diagrama ou imagem de exemplo em assets/ explicando o fluxo da ferramenta. Deixe a estrutura profissional: README, PROMPT-MUSE.md, docs/architecture.md, LICENSE, .gitignore, src/, tests/ e assets/.

RESPONSABILIDADE: respeite direitos autorais, privacidade, consentimento das pessoas e os termos de uso dos serviços envolvidos. Não implemente nada para burlar proteções, coletar dados de terceiros sem consentimento ou usar a ferramenta de forma abusiva.

7. VERIFIQUE EXECUTANDO DE VERDADE: rode a ferramenta com um exemplo real, mostre a saída, rode os testes de novo e só considere pronto quando funcionar. No final, me entregue um resumo curto: o que a ferramenta faz, onde ficou instalada, o comando para usar, o que foi testado e passou, e como desinstalar se eu quiser.

Meta: sair de repositório só organizado para ferramenta nota 10 — funcionando, testada, documentada e bonita.

AUTONOMIA TOTAL (prompt único): este é um super prompt de ponta a ponta — eu mando uma vez só e você faz tudo lá dentro, sem eu precisar mandar vários comandos depois. Não pare no meio, não faça perguntas desnecessárias e decida sozinho todos os detalhes razoáveis (estrutura, nomes de arquivos, biblioteca gratuita, formato de saída). Só pare e me pergunte se houver bloqueio real de permissão/segurança ou uma decisão que só eu posso tomar. Se uma etapa falhar, tente outra forma segura antes de desistir, e continue até a ferramenta estar funcionando e testada.
```

## Licença

MIT. Consulte `LICENSE`.

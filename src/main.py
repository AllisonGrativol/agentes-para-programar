#!/usr/bin/env python3
"""Orquestrador local de agentes de programação, por regras.

Recebe uma tarefa, quebra em plano de passos com agentes nomeados por
papel (análise, implementação, testes, revisão), pode gerar um scaffold
de projeto a partir de templates embutidos e escreve checklist +
relatório Markdown do plano.

Honestidade: por padrão funciona 100% por regras locais — nenhum modelo
de IA é chamado e nenhum código gerado é executado. Se a pessoa apontar
--url-ia para um servidor local de modelos compatível com API de chat
estilo OpenAI, o plano ganha um comentário extra desse servidor; se ele
não responder, o relatório diz isso e o plano por regras continua válido.
Somente biblioteca padrão do Python 3.
"""
import argparse
import json
import re
import socket
import sys
import unicodedata
import urllib.error
import urllib.request
from pathlib import Path

AGENTES = [
    ("Analista", "análise", "Entender a tarefa, listar requisitos, entradas/saídas e riscos."),
    ("Implementador", "implementação", "Escrever o menor código que resolve, em passos pequenos."),
    ("Testador", "testes", "Criar e rodar testes do caminho principal e dos erros comuns."),
    ("Revisor", "revisão", "Reler o código, conferir limites, segurança e documentação."),
]

TEMPLATES = ("python", "cli", "web")


class ErroAgentes(Exception):
    pass


def slug(texto):
    normalizado = unicodedata.normalize("NFKD", texto.lower())
    ascii_ = "".join(c for c in normalizado if not unicodedata.combining(c))
    limpo = re.sub(r"[^a-z0-9]+", "-", ascii_).strip("-")
    return limpo[:50] or "projeto"


def detectar_tipo(tarefa, tipo=None):
    if tipo:
        if tipo not in TEMPLATES:
            raise ErroAgentes(f"Tipo inválido: {tipo!r}. Use um de: {', '.join(TEMPLATES)}.")
        return tipo
    t = tarefa.lower()
    if any(p in t for p in ("site", "web", "página", "pagina", "html", "landing")):
        return "web"
    if any(p in t for p in ("cli", "terminal", "linha de comando", "comando")):
        return "cli"
    return "python"


def gerar_plano(tarefa, tipo=None):
    """Plano por regras: 4 fases, cada uma com agente, objetivo e checklist."""
    tarefa = tarefa.strip()
    if not tarefa:
        raise ErroAgentes("Descreva a tarefa: ela não pode ser vazia.")
    tipo = detectar_tipo(tarefa, tipo)
    nome = slug(tarefa)
    detalhes = {
        "análise": [f"Reescrever o objetivo com suas palavras: {tarefa}",
                    "Listar entradas, saídas esperadas e o que fica fora do escopo",
                    "Anotar riscos e dúvidas antes de codar"],
        "implementação": [f"Criar a estrutura inicial do projeto '{nome}' (template {tipo})",
                          "Implementar o caminho principal, o menor que funciona",
                          "Tratar erros com mensagens claras em português"],
        "testes": ["Testar o caminho principal com um exemplo real",
                   "Testar pelo menos um erro comum (entrada inválida, arquivo faltando)",
                   "Rodar a suíte inteira até passar"],
        "revisão": ["Reler o código procurando segredos, dados pessoais e atalhos perigosos",
                    "Conferir README: instalação, uso com exemplo real e limites honestos",
                    "Registrar o que ficou pendente como próximo passo"],
    }
    passos = []
    for i, (agente, fase, objetivo) in enumerate(AGENTES, 1):
        passos.append({"numero": i, "agente": agente, "fase": fase,
                       "objetivo": objetivo, "checklist": detalhes[fase]})
    return {"tarefa": tarefa, "nome": nome, "tipo": tipo, "passos": passos,
            "origem": "regras locais (sem modelo de IA)"}


def arquivos_template(plano):
    nome, tarefa, tipo = plano["nome"], plano["tarefa"], plano["tipo"]
    readme = f"# {nome}\n\n{tarefa}\n\n> Scaffold gerado por regras locais. Implemente, teste e atualize este README com o uso real.\n"
    arquivos = {"README.md": readme, ".gitignore": "__pycache__/\n*.py[cod]\n.venv/\n.env\n"}
    if tipo == "web":
        arquivos["index.html"] = (
            "<!DOCTYPE html>\n<html lang=\"pt-BR\">\n<head>\n<meta charset=\"utf-8\">\n"
            f"<title>{nome}</title>\n<link rel=\"stylesheet\" href=\"style.css\">\n</head>\n<body>\n"
            f"<h1>{nome}</h1>\n<p>{tarefa}</p>\n<script src=\"script.js\"></script>\n</body>\n</html>\n")
        arquivos["style.css"] = "body { font-family: sans-serif; margin: 2rem; }\n"
        arquivos["script.js"] = "// Ponto de entrada do comportamento da página.\nconsole.log('olá');\n"
    else:
        arquivos["src/main.py"] = (
            '#!/usr/bin/env python3\n"""Ponto de entrada.\n\n'
            f"Tarefa: {tarefa}\n\"\"\"\nimport argparse\n\n\n"
            "def main():\n"
            f"    parser = argparse.ArgumentParser(description={tarefa!r})\n"
            "    parser.parse_args()\n"
            "    print('TODO: implementar o caminho principal')\n"
            "    return 0\n\n\n"
            "if __name__ == '__main__':\n    raise SystemExit(main())\n")
        arquivos["tests/test_main.py"] = (
            "import unittest\n\n\nclass TestInicial(unittest.TestCase):\n"
            "    def test_exemplo(self):\n"
            "        # Troque por um teste do comportamento real.\n"
            "        self.assertTrue(True)\n\n\n"
            "if __name__ == '__main__':\n    unittest.main()\n")
        if tipo == "cli":
            arquivos["src/__init__.py"] = ""
    return arquivos


def gerar_scaffold(plano, destino, sobrescrever=False):
    """Escreve os arquivos do template. Não executa nada do que gera."""
    raiz = Path(destino) / plano["nome"]
    if raiz.exists() and any(raiz.iterdir()) and not sobrescrever:
        raise ErroAgentes(f"A pasta {raiz} já existe e não está vazia. "
                          "Use --sobrescrever se quiser gravar por cima.")
    criados = []
    for relativo, conteudo in arquivos_template(plano).items():
        caminho = raiz / relativo
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text(conteudo, encoding="utf-8")
        criados.append(str(caminho))
    return criados


def consultar_ia_local(url, modelo, plano, timeout=30):
    """Comentário opcional de um servidor local de modelos. Retorna texto ou levanta ErroAgentes."""
    url = url.strip().rstrip("/")
    if not re.match(r"^https?://", url):
        raise ErroAgentes(f"URL de IA inválida: {url!r}. Use algo como http://127.0.0.1:8080")
    pedido = ("Comente em até 5 linhas, em português, este plano de programação e aponte "
              f"um risco: tarefa={plano['tarefa']!r}, fases="
              + ", ".join(p["fase"] for p in plano["passos"]))
    corpo = json.dumps({"model": modelo, "stream": False,
                        "messages": [{"role": "user", "content": pedido}]}).encode("utf-8")
    req = urllib.request.Request(url + "/v1/chat/completions", data=corpo,
                                 headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dados = json.loads(resp.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        raise ErroAgentes(f"servidor local de IA respondeu HTTP {e.code}")
    except (socket.timeout, TimeoutError):
        raise ErroAgentes(f"tempo esgotado ({timeout}s) esperando o servidor local de IA")
    except urllib.error.URLError as e:
        raise ErroAgentes(f"não consegui conectar no servidor local de IA ({e.reason})")
    except json.JSONDecodeError:
        raise ErroAgentes("servidor local de IA respondeu algo que não é JSON")
    try:
        return dados["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError, TypeError, AttributeError):
        raise ErroAgentes("resposta inesperada do servidor local de IA")


def gerar_relatorio(plano, arquivos=None, comentario_ia=None, aviso_ia=None):
    linhas = [f"# Plano: {plano['tarefa']}", "",
              f"- Projeto sugerido: `{plano['nome']}` (template {plano['tipo']})",
              f"- Origem do plano: {plano['origem']}", ""]
    for passo in plano["passos"]:
        linhas += [f"## {passo['numero']}. {passo['fase'].capitalize()} — agente {passo['agente']}",
                   "", passo["objetivo"], ""]
        linhas += [f"- [ ] {item}" for item in passo["checklist"]]
        linhas.append("")
    if arquivos:
        linhas += ["## Scaffold gerado (não executado)", ""]
        linhas += [f"- `{a}`" for a in arquivos] + [""]
    if comentario_ia:
        linhas += ["## Comentário do servidor local de IA", "", comentario_ia, ""]
    if aviso_ia:
        linhas += ["## Servidor local de IA", "",
                   f"Não foi usado: {aviso_ia}. O plano acima é 100% por regras locais.", ""]
    linhas += ["## Limites honestos", "",
               "- Os agentes são papéis de um plano por regras, não modelos autônomos.",
               "- Nenhum código gerado é executado por esta ferramenta.",
               "- Revise cada passo antes de aplicar em um projeto real.", ""]
    return "\n".join(linhas)


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="agentes-para-programar",
        description="Orquestrador local de agentes de programação por regras: quebra a tarefa "
                    "em plano (análise, implementação, testes, revisão), gera scaffold e "
                    "relatório Markdown. Sem --url-ia, funciona 100% por regras, sem modelo de IA.")
    parser.add_argument("tarefa", help="descrição da tarefa, ex.: 'criar uma CLI que soma números'")
    parser.add_argument("--tipo", choices=TEMPLATES,
                        help="template do scaffold (padrão: detectado pela descrição)")
    parser.add_argument("--scaffold", metavar="PASTA",
                        help="gera a estrutura do projeto dentro desta pasta (não executa o código gerado)")
    parser.add_argument("--sobrescrever", action="store_true",
                        help="permite gravar o scaffold em pasta já existente e não vazia")
    parser.add_argument("--relatorio", metavar="ARQUIVO",
                        help="salva o relatório Markdown neste arquivo (padrão: mostra na tela)")
    parser.add_argument("--url-ia", metavar="URL",
                        help="opcional: servidor local de modelos compatível com API de chat "
                             "estilo OpenAI, ex.: http://127.0.0.1:8080")
    parser.add_argument("--modelo", default="modelo-local",
                        help="nome do modelo pedido ao servidor local (padrão: modelo-local)")
    parser.add_argument("--timeout", type=float, default=30,
                        help="segundos de espera pelo servidor local de IA (padrão: 30)")
    args = parser.parse_args(argv)
    try:
        plano = gerar_plano(args.tarefa, args.tipo)
        arquivos = gerar_scaffold(plano, args.scaffold, args.sobrescrever) if args.scaffold else None
        comentario = aviso = None
        if args.url_ia:
            try:
                comentario = consultar_ia_local(args.url_ia, args.modelo, plano, timeout=args.timeout)
            except ErroAgentes as e:
                aviso = str(e)
        relatorio = gerar_relatorio(plano, arquivos, comentario, aviso)
        if args.relatorio:
            Path(args.relatorio).write_text(relatorio, encoding="utf-8")
            print(f"Relatório salvo em {args.relatorio} "
                  f"({'com comentário da IA local' if comentario else '100% por regras locais, sem modelo de IA'}).")
            if arquivos:
                print(f"Scaffold com {len(arquivos)} arquivos gerado (não executado).")
        else:
            print(relatorio)
        return 0
    except ErroAgentes as e:
        print(f"Erro: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

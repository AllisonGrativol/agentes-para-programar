import json
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import main  # noqa: E402


class ServidorFalso(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        tamanho = int(self.headers.get("Content-Length", 0))
        self.rfile.read(tamanho)
        corpo = json.dumps({"choices": [{"message": {"content": "Comentário de teste da IA local."}}]}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)


class TestAgentes(unittest.TestCase):
    def test_plano_tem_quatro_fases_com_agentes(self):
        plano = main.gerar_plano("criar uma CLI que soma números")
        self.assertEqual([p["fase"] for p in plano["passos"]],
                         ["análise", "implementação", "testes", "revisão"])
        self.assertEqual([p["agente"] for p in plano["passos"]],
                         ["Analista", "Implementador", "Testador", "Revisor"])
        self.assertTrue(all(p["checklist"] for p in plano["passos"]))
        self.assertIn("sem modelo de IA", plano["origem"])

    def test_detecta_tipo_pela_descricao(self):
        self.assertEqual(main.gerar_plano("fazer um site pessoal")["tipo"], "web")
        self.assertEqual(main.gerar_plano("ferramenta de terminal")["tipo"], "cli")
        self.assertEqual(main.gerar_plano("biblioteca de datas")["tipo"], "python")
        self.assertEqual(main.gerar_plano("qualquer", "web")["tipo"], "web")

    def test_tarefa_vazia_e_tipo_invalido(self):
        with self.assertRaises(main.ErroAgentes):
            main.gerar_plano("   ")
        with self.assertRaises(main.ErroAgentes):
            main.gerar_plano("algo", "mobile")

    def test_slug_remove_acentos(self):
        self.assertEqual(main.slug("Criar uma CLI de Organização!"), "criar-uma-cli-de-organizacao")

    def test_scaffold_python_em_tempdir(self):
        plano = main.gerar_plano("criar uma CLI que soma números")
        with tempfile.TemporaryDirectory() as tmp:
            criados = main.gerar_scaffold(plano, tmp)
            raiz = Path(tmp) / plano["nome"]
            self.assertTrue((raiz / "src" / "main.py").exists())
            self.assertTrue((raiz / "tests" / "test_main.py").exists())
            self.assertTrue((raiz / "README.md").exists())
            self.assertEqual(len(criados), len(main.arquivos_template(plano)))

    def test_scaffold_web_e_nao_sobrescreve_sem_confirmacao(self):
        plano = main.gerar_plano("fazer um site pessoal")
        with tempfile.TemporaryDirectory() as tmp:
            main.gerar_scaffold(plano, tmp)
            self.assertTrue((Path(tmp) / plano["nome"] / "index.html").exists())
            with self.assertRaises(main.ErroAgentes):
                main.gerar_scaffold(plano, tmp)  # já existe: exige --sobrescrever
            main.gerar_scaffold(plano, tmp, sobrescrever=True)

    def test_relatorio_markdown_com_checklist_e_limites(self):
        plano = main.gerar_plano("criar uma CLI que soma números")
        rel = main.gerar_relatorio(plano)
        self.assertIn("# Plano: criar uma CLI que soma números", rel)
        self.assertIn("- [ ]", rel)
        self.assertIn("agente Analista", rel)
        self.assertIn("Limites honestos", rel)
        self.assertIn("100% por regras", main.gerar_relatorio(plano, aviso_ia="sem servidor"))

    def test_ia_local_opcional_com_servidor_falso(self):
        servidor = ThreadingHTTPServer(("127.0.0.1", 0), ServidorFalso)
        threading.Thread(target=servidor.serve_forever, daemon=True).start()
        try:
            url = f"http://127.0.0.1:{servidor.server_address[1]}"
            plano = main.gerar_plano("criar uma CLI")
            self.assertIn("Comentário de teste", main.consultar_ia_local(url, "m", plano))
        finally:
            servidor.shutdown()

    def test_ia_local_fora_do_ar_vira_aviso(self):
        plano = main.gerar_plano("criar uma CLI")
        with self.assertRaises(main.ErroAgentes):
            main.consultar_ia_local("http://127.0.0.1:1", "m", plano, timeout=2)

    def test_cli_gera_relatorio_e_scaffold(self):
        with tempfile.TemporaryDirectory() as tmp:
            rel = str(Path(tmp) / "plano.md")
            codigo = main.main(["criar uma CLI que soma números",
                                "--scaffold", tmp, "--relatorio", rel])
            self.assertEqual(codigo, 0)
            self.assertIn("Checklist" if False else "- [ ]", Path(rel).read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()

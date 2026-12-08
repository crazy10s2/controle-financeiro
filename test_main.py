
import unittest
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO
import json
import tempfile
from pathlib import Path
import math

import main


class TestControleFinanceiro(unittest.TestCase):

    def setUp(self):
        main.movimentacoes = []

    def test_adicionar_receita(self):
        with patch("builtins.input", side_effect=["Salário", "2500"]):
            with patch("main.salvar_movimentacoes"):
                main.adicionar_receita()

        self.assertEqual(len(main.movimentacoes), 1)
        self.assertEqual(main.movimentacoes[0]["descricao"], "Salário")
        self.assertEqual(main.movimentacoes[0]["valor"], 2500)
        self.assertEqual(main.movimentacoes[0]["tipo"], "receita")

    def test_adicionar_despesa(self):
        with patch("builtins.input", side_effect=["Internet", "100"]):
            with patch("main.salvar_movimentacoes"):
                main.adicionar_despesa()

        self.assertEqual(len(main.movimentacoes), 1)
        self.assertEqual(main.movimentacoes[0]["descricao"], "Internet")
        self.assertEqual(main.movimentacoes[0]["valor"], 100)
        self.assertEqual(main.movimentacoes[0]["tipo"], "despesa")

    def test_recusar_descricao_vazia(self):
        with patch("builtins.input", return_value=""):
            with patch("main.salvar_movimentacoes") as mock_salvar:
                main.adicionar_receita()

        self.assertEqual(main.movimentacoes, [])
        mock_salvar.assert_not_called()

    def test_recusar_valor_invalido(self):
        with patch("builtins.input", side_effect=["Salário", "abc"]):
            with patch("main.salvar_movimentacoes") as mock_salvar:
                main.adicionar_receita()

        self.assertEqual(main.movimentacoes, [])
        mock_salvar.assert_not_called()

    def test_recusar_valor_zero(self):
        with patch("builtins.input", side_effect=["Salário", "0"]):
            with patch("main.salvar_movimentacoes") as mock_salvar:
                main.adicionar_receita()

        self.assertEqual(main.movimentacoes, [])
        mock_salvar.assert_not_called()

    def test_recusar_valor_negativo(self):
        with patch("builtins.input", side_effect=["Internet", "-100"]):
            with patch("main.salvar_movimentacoes") as mock_salvar:
                main.adicionar_despesa()

        self.assertEqual(main.movimentacoes, [])
        mock_salvar.assert_not_called()

    def test_listar_movimentacoes(self):
        main.movimentacoes = [
            {
                "descricao": "Salário",
                "valor": 2500,
                "tipo": "receita"
            },
            {
                "descricao": "Internet",
                "valor": 100,
                "tipo": "despesa"
            }
        ]

        saida = StringIO()

        with redirect_stdout(saida):
            main.listar_movimentacoes()

        resultado = saida.getvalue()

        self.assertIn("Salário", resultado)
        self.assertIn("Internet", resultado)
        self.assertIn("Receita", resultado)
        self.assertIn("Despesa", resultado)

    def test_consultar_saldo(self):
        main.movimentacoes = [
            {
                "descricao": "Salário",
                "valor": 2500,
                "tipo": "receita"
            },
            {
                "descricao": "Internet",
                "valor": 100,
                "tipo": "despesa"
            }
        ]

        saida = StringIO()

        with redirect_stdout(saida):
            main.consultar_saldo()

        resultado = saida.getvalue()

        self.assertIn("2500.00", resultado)
        self.assertIn("100.00", resultado)
        self.assertIn("2400.00", resultado)

    @patch("main.salvar_movimentacoes", side_effect=OSError)
    @patch("builtins.input", side_effect=["Teste de erro", "100"])
    def test_receita_nao_e_adicionada_quando_salvamento_falha(
        self, mock_input, mock_salvar
    ):
        main.adicionar_receita()

        self.assertEqual(main.movimentacoes, [])

    @patch("main.salvar_movimentacoes", side_effect=OSError)
    @patch("builtins.input", side_effect=["Teste de erro", "100"])
    def test_despesa_nao_e_adicionada_quando_salvamento_falha(
        self, mock_input, mock_salvar
    ):
        main.adicionar_despesa()

        self.assertEqual(main.movimentacoes, [])

    def test_carregar_movimentacoes_validas(self):
        with tempfile.TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "movimentacoes.json"

            dados = [
                {
                    "descricao": "Salário",
                    "valor": 2500,
                    "tipo": "receita"
                }
            ]

            with open(arquivo, "w", encoding="utf-8") as f:
                json.dump(dados, f)

            with patch.object(main, "ARQUIVO", arquivo):
                main.carregar_movimentacoes()

            self.assertEqual(main.movimentacoes, dados)

    def test_carregar_arquivo_inexistente(self):
        with tempfile.TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "movimentacoes.json"

            main.movimentacoes = [{"descricao": "Antiga"}]

            with patch.object(main, "ARQUIVO", arquivo):
                main.carregar_movimentacoes()

            self.assertEqual(main.movimentacoes, [])
            self.assertTrue(arquivo.exists())

            with open(arquivo, "r", encoding="utf-8") as f:
                self.assertEqual(json.load(f), [])

    def test_carregar_arquivo_corrompido(self):
        with tempfile.TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "movimentacoes.json"
            arquivo.write_text("{json inválido", encoding="utf-8")

            saida = StringIO()

            with patch.object(main, "ARQUIVO", arquivo):
                with redirect_stdout(saida):
                    main.carregar_movimentacoes()

            self.assertEqual(main.movimentacoes, [])
            self.assertIn("corrompido", saida.getvalue())

    def test_carregar_formato_invalido(self):
        with tempfile.TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "movimentacoes.json"
            arquivo.write_text('{"descricao": "Salário"}', encoding="utf-8")

            saida = StringIO()

            with patch.object(main, "ARQUIVO", arquivo):
                with redirect_stdout(saida):
                    main.carregar_movimentacoes()

            self.assertEqual(main.movimentacoes, [])
            self.assertIn("formato inválido", saida.getvalue())

    def test_erro_ao_ler_arquivo(self):
        with tempfile.TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "movimentacoes.json"
            arquivo.write_text("[]", encoding="utf-8")

            saida = StringIO()

            with patch.object(main, "ARQUIVO", arquivo):
                with patch("builtins.open", side_effect=OSError):
                    with redirect_stdout(saida):
                        main.carregar_movimentacoes()

            self.assertEqual(main.movimentacoes, [])
            self.assertIn("não foi possível ler", saida.getvalue())

    def test_ignorar_movimentacao_que_nao_e_dicionario(self):
        with tempfile.TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "movimentacoes.json"

            with open(arquivo, "w", encoding="utf-8") as f:
                json.dump(["movimentação inválida"], f)

            with patch.object(main, "ARQUIVO", arquivo):
                main.carregar_movimentacoes()

            self.assertEqual(main.movimentacoes, [])

    def test_ignorar_descricao_vazia(self):
        with tempfile.TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "movimentacoes.json"

            dados = [
                {"descricao": "   ", "valor": 100, "tipo": "receita"}
            ]

            with open(arquivo, "w", encoding="utf-8") as f:
                json.dump(dados, f)

            with patch.object(main, "ARQUIVO", arquivo):
                main.carregar_movimentacoes()

            self.assertEqual(main.movimentacoes, [])

    def test_ignorar_valor_em_texto(self):
        with tempfile.TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "movimentacoes.json"

            dados = [
                {"descricao": "Salário", "valor": "2500", "tipo": "receita"}
            ]

            with open(arquivo, "w", encoding="utf-8") as f:
                json.dump(dados, f)

            with patch.object(main, "ARQUIVO", arquivo):
                main.carregar_movimentacoes()

            self.assertEqual(main.movimentacoes, [])

    def test_ignorar_valor_negativo_ou_infinito(self):
        with tempfile.TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "movimentacoes.json"

            dados = [
                {"descricao": "Negativo", "valor": -100, "tipo": "despesa"},
                {"descricao": "Infinito", "valor": math.inf, "tipo": "receita"}
            ]

            with open(arquivo, "w", encoding="utf-8") as f:
                json.dump(dados, f)

            with patch.object(main, "ARQUIVO", arquivo):
                main.carregar_movimentacoes()

            self.assertEqual(main.movimentacoes, [])

    def test_ignorar_tipo_de_movimentacao_invalido(self):
        with tempfile.TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "movimentacoes.json"

            dados = [
                {"descricao": "Teste", "valor": 100, "tipo": "transferência"}
            ]

            with open(arquivo, "w", encoding="utf-8") as f:
                json.dump(dados, f)

            with patch.object(main, "ARQUIVO", arquivo):
                main.carregar_movimentacoes()

            self.assertEqual(main.movimentacoes, [])

    def test_salvar_movimentacoes_com_sucesso(self):
        with tempfile.TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "movimentacoes.json"

            main.movimentacoes = [
                {"descricao": "Salário", "valor": 2500, "tipo": "receita"}
            ]

            with patch.object(main, "ARQUIVO", arquivo):
                main.salvar_movimentacoes()

            with open(arquivo, "r", encoding="utf-8") as f:
                dados_salvos = json.load(f)

            self.assertEqual(dados_salvos, main.movimentacoes)
            self.assertFalse(arquivo.with_name("movimentacoes.tmp").exists())

    def test_arquivo_original_permanece_se_gravacao_falhar(self):
        with tempfile.TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "movimentacoes.json"
            dados_antigos = [
                {"descricao": "Salário", "valor": 2500, "tipo": "receita"}
            ]

            with open(arquivo, "w", encoding="utf-8") as f:
                json.dump(dados_antigos, f)

            main.movimentacoes = [
                {"descricao": "Internet", "valor": 100, "tipo": "despesa"}
            ]

            with patch.object(main, "ARQUIVO", arquivo):
                with patch("main.json.dump", side_effect=OSError):
                    with self.assertRaises(OSError):
                        main.salvar_movimentacoes()

            with open(arquivo, "r", encoding="utf-8") as f:
                dados_atuais = json.load(f)

            self.assertEqual(dados_atuais, dados_antigos)
            self.assertFalse(arquivo.with_name("movimentacoes.tmp").exists())

    def test_arquivo_temporario_removido_se_substituicao_falhar(self):
        with tempfile.TemporaryDirectory() as pasta:
            arquivo = Path(pasta) / "movimentacoes.json"
            dados_antigos = [
                {"descricao": "Salário", "valor": 2500, "tipo": "receita"}
            ]

            with open(arquivo, "w", encoding="utf-8") as f:
                json.dump(dados_antigos, f)

            main.movimentacoes = [
                {"descricao": "Internet", "valor": 100, "tipo": "despesa"}
            ]

            with patch.object(main, "ARQUIVO", arquivo):
                with patch.object(Path, "replace", side_effect=OSError):
                    with self.assertRaises(OSError):
                        main.salvar_movimentacoes()

            with open(arquivo, "r", encoding="utf-8") as f:
                dados_atuais = json.load(f)

            self.assertEqual(dados_atuais, dados_antigos)
            self.assertFalse(arquivo.with_name("movimentacoes.tmp").exists())


if __name__ == "__main__":
    unittest.main()

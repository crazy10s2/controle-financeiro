
import json
import math
from pathlib import Path

ARQUIVO = Path(__file__).with_name("movimentacoes.json")
movimentacoes = []


def salvar_movimentacoes():
    arquivo_temporario = ARQUIVO.with_name("movimentacoes.tmp")

    try:
        with open(arquivo_temporario, "w", encoding="utf-8") as arquivo:
            json.dump(
                movimentacoes,
                arquivo,
                indent=4,
                ensure_ascii=False
            )

        arquivo_temporario.replace(ARQUIVO)

    except OSError:
        try:
            if arquivo_temporario.exists():
                arquivo_temporario.unlink()
        except OSError:
            pass

        raise


def carregar_movimentacoes():
    global movimentacoes

    if not ARQUIVO.exists():
        movimentacoes = []

        try:
            salvar_movimentacoes()
        except OSError:
            print("Aviso: não foi possível criar o arquivo de movimentações.")

        return

    try:
        with open(ARQUIVO, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)

        if not isinstance(dados, list):
            print("Aviso: o arquivo possui um formato inválido.")
            movimentacoes = []
            return

        movimentacoes_validas = []

        for item in dados:
            if not isinstance(item, dict):
                continue

            descricao = item.get("descricao")
            valor = item.get("valor")
            tipo = item.get("tipo")

            if not isinstance(descricao, str) or descricao.strip() == "":
                continue

            if isinstance(valor, bool) or not isinstance(valor, (int, float)):
                continue

            if not math.isfinite(valor) or valor <= 0:
                continue

            if tipo not in ("receita", "despesa"):
                continue

            movimentacoes_validas.append({
                "descricao": descricao.strip(),
                "valor": valor,
                "tipo": tipo
            })

        if len(movimentacoes_validas) != len(dados):
            print("Aviso: algumas movimentações inválidas foram ignoradas.")

        movimentacoes = movimentacoes_validas

    except json.JSONDecodeError:
        print("Aviso: o arquivo de movimentações está corrompido.")
        movimentacoes = []

    except OSError:
        print("Aviso: não foi possível ler o arquivo de movimentações.")
        movimentacoes = []


def adicionar_receita():
    descricao = input("Digite a descrição da receita: ").strip()

    if descricao == "":
        print("A descrição não pode ficar vazia.")
        return

    try:
        valor = float(input("Digite o valor da receita: ").replace(",", "."))

        if valor <= 0 or not math.isfinite(valor):
            print("O valor deve ser maior que zero.")
            return

    except ValueError:
        print("Digite um valor válido.")
        return

    movimentacao = {
        "descricao": descricao,
        "valor": valor,
        "tipo": "receita"
    }

    movimentacoes.append(movimentacao)

    try:
        salvar_movimentacoes()
        print("Receita adicionada com sucesso!")

    except OSError:
        movimentacoes.pop()
        print("Erro: não foi possível salvar a receita.")


def adicionar_despesa():
    descricao = input("Digite a descrição da despesa: ").strip()

    if descricao == "":
        print("A descrição não pode ficar vazia.")
        return

    try:
        valor = float(input("Digite o valor da despesa: ").replace(",", "."))

        if valor <= 0 or not math.isfinite(valor):
            print("O valor deve ser maior que zero.")
            return

    except ValueError:
        print("Digite um valor válido.")
        return

    movimentacao = {
        "descricao": descricao,
        "valor": valor,
        "tipo": "despesa"
    }

    movimentacoes.append(movimentacao)

    try:
        salvar_movimentacoes()
        print("Despesa adicionada com sucesso!")

    except OSError:
        movimentacoes.pop()
        print("Erro: não foi possível salvar a despesa.")


def listar_movimentacoes():
    if len(movimentacoes) == 0:
        print("Nenhuma movimentação cadastrada.")
        return

    print("\n===== MOVIMENTAÇÕES =====")

    for indice, movimentacao in enumerate(movimentacoes, start=1):
        descricao = movimentacao["descricao"]
        valor = movimentacao["valor"]
        tipo = movimentacao["tipo"]

        if tipo == "receita":
            tipo_exibicao = "Receita"
        else:
            tipo_exibicao = "Despesa"

        print(f"{indice} - {descricao} | R$ {valor:.2f} | {tipo_exibicao}")


def consultar_saldo():
    total_receitas = 0
    total_despesas = 0

    for movimentacao in movimentacoes:
        if movimentacao["tipo"] == "receita":
            total_receitas += movimentacao["valor"]
        else:
            total_despesas += movimentacao["valor"]

    saldo = total_receitas - total_despesas

    print("\n===== RESUMO FINANCEIRO =====")
    print(f"Total de receitas: R$ {total_receitas:.2f}")
    print(f"Total de despesas: R$ {total_despesas:.2f}")
    print(f"Saldo atual: R$ {saldo:.2f}")


def menu():
    while True:
        print("\n===== CONTROLE FINANCEIRO =====")
        print("1 - Adicionar receita")
        print("2 - Adicionar despesa")
        print("3 - Listar movimentações")
        print("4 - Consultar saldo")
        print("5 - Sair")

        opcao = input("Escolha uma opção: ")

        if opcao == "1":
            adicionar_receita()

        elif opcao == "2":
            adicionar_despesa()

        elif opcao == "3":
            listar_movimentacoes()

        elif opcao == "4":
            consultar_saldo()

        elif opcao == "5":
            print("Saindo do programa...")
            break

        else:
            print("Opção inválida!")


if __name__ == "__main__":
    carregar_movimentacoes()
    menu()

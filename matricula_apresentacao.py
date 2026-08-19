"""Sistema de matrícula — versão monolítica.

Exercício: separe este arquivo em três camadas (apresentação, negócio,
persistência) sem alterar o comportamento. Nada aqui está errado do ponto de
vista funcional: o problema é que tudo mora no mesmo lugar.

Rodar:  python matricula_monolito.py
"""


from matricula_negocio import matricular, cancelar_expiradas, listar_matriculas
from matricula_persistencia import criar_tabelas, semear

def listar(aluno_id):
    linhas = listar_matriculas(aluno_id)
    if not linhas:
        return "Nenhuma matricula encontrada"
    saida = ["Matriculas do aluno %d:" % aluno_id]
    for codigo, nome_turma, expira_em, paga in linhas:
        situacao = "paga" if paga else "aguardando pagamento ate " + expira_em[:16].replace("T", " ")
        saida.append("  - %s (%s) — %s" % (codigo, nome_turma, situacao))
    return "\n".join(saida)


def menu():
    criar_tabelas()
    semear()
    while True:
        print("\n1) Matricular  2) Listar  3) Cancelar expiradas  4) Sair")
        opcao = input("> ").strip()
        if opcao == "1":
            entrada_usuario = input("id do aluno, codigo da turma: ")
            partes = [p.strip() for p in entrada_usuario.split(",")]
            if len(partes) != 2:
                print("Formato invalido. Use: <id do aluno>, <codigo da turma>")
            elif not partes[0].isdigit():
                print("O id do aluno precisa ser um numero")
            else:
                aluno_id = int(partes[0])
                turma = partes[1].upper()
                print(matricular(aluno_id, turma))
        elif opcao == "2":
            print(listar(int(input("id do aluno: "))))
        elif opcao == "3":
            print(cancelar_expiradas())
        elif opcao == "4":
            break
        else:
            print("Opcao invalida")


if __name__ == "__main__":
    menu()

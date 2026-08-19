# Apresentação
from Camadas.persistencia.semear_table import semear
from Camadas.persistencia.criar_table import criar_tabelas
from Camadas.persistencia.cancelar import cancelar_expiradas

from Camadas.negocio.matricula import matricular
from Camadas.apresentacao.listar import listar

def menu():
    criar_tabelas()
    semear()
    while True:
        print("\n1) Matricular  2) Listar  3) Cancelar expiradas  4) Sair")
        opcao = input("> ").strip()
        if opcao == "1":
            print(matricular(input("id do aluno, codigo da turma: ")))
        elif opcao == "2":
            print(listar(int(input("id do aluno: "))))
        elif opcao == "3":
            print(cancelar_expiradas())
        elif opcao == "4":
            break
        else:
            print("Opcao invalida")

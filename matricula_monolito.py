"""Sistema de matrícula — versão monolítica.

Exercício: separe este arquivo em três camadas (apresentação, negócio,
persistência) sem alterar o comportamento. Nada aqui está errado do ponto de
vista funcional: o problema é que tudo mora no mesmo lugar.

Rodar:  python matricula_monolito.py
"""
from apresentacao.apresentacao import menu

if __name__ == "__main__":
    menu()
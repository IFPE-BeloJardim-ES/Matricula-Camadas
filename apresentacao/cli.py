from negocio import servico


def _formatar_matricular(resultado):
    status = resultado["status"]
    if status == "confirmada":
        return "Matricula de %s em %s confirmada. Pague ate %s" % (
            resultado["nome"],
            resultado["nome_turma"],
            resultado["expira_em"].strftime("%d/%m/%Y as %H:%M"),
        )

    motivo = resultado["motivo"]
    if motivo == "aluno_nao_encontrado":
        return "Aluno %d nao encontrado" % resultado["aluno_id"]
    if motivo == "faltas":
        return "%s tem %d faltas e nao pode se matricular" % (resultado["nome"], resultado["faltas"])
    if motivo == "turma_nao_encontrada":
        return "Turma %s nao existe" % resultado["turma"]
    if motivo == "sem_vagas":
        return "Sem vagas em %s" % resultado["nome_turma"]
    if motivo == "ja_matriculado":
        return "%s ja esta matriculado em %s" % (resultado["nome"], resultado["nome_turma"])
    return "Erro desconhecido"


def matricular(entrada_usuario):
    """Recebe o texto digitado no formulário, valida o formato e delega a regra."""
    partes = [p.strip() for p in entrada_usuario.split(",")]
    if len(partes) != 2:
        return "Formato invalido. Use: <id do aluno>, <codigo da turma>"
    if not partes[0].isdigit():
        return "O id do aluno precisa ser um numero"
    aluno_id = int(partes[0])
    turma = partes[1].upper()

    resultado = servico.matricular(aluno_id, turma)
    return _formatar_matricular(resultado)


def cancelar_expiradas():
    quantidade = servico.cancelar_expiradas()
    return "%d matricula(s) expirada(s) cancelada(s)" % quantidade


def listar(aluno_id):
    matriculas = servico.listar(aluno_id)
    if not matriculas:
        return "Nenhuma matricula encontrada"
    saida = ["Matriculas do aluno %d:" % aluno_id]
    for m in matriculas:
        if m["paga"]:
            situacao = "paga"
        else:
            situacao = "aguardando pagamento ate " + m["expira_em"][:16].replace("T", " ")
        saida.append("  - %s (%s) — %s" % (m["codigo"], m["nome_turma"], situacao))
    return "\n".join(saida)


def menu():
    servico.inicializar()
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
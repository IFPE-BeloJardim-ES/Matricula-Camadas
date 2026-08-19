import business.matricula_service as service

def matricular_cli(entrada_usuario):
    partes = [p.strip() for p in entrada_usuario.split(",")]
    if len(partes) != 2:
        return "Formato invalido. Use: <id do aluno>, <codigo da turma>"
    if not partes[0].isdigit():
        return "O id do aluno precisa ser um numero"
    
    aluno_id = int(partes[0])
    turma_codigo = partes[1].upper()

    sucesso, resultado = service.realizar_matricula(aluno_id, turma_codigo)

    if not sucesso:
        return resultado 
    
    expira_str = resultado["expira_em"].strftime("%d/%m/%Y as %H:%M")
    return "Matricula de %s em %s confirmada. Pague ate %s" % (
        resultado["nome"],
        resultado["nome_turma"],
        expira_str,
    )

def listar_cli(aluno_id):
    linhas = service.obter_dados_listar(aluno_id)
    if not linhas:
        return "Nenhuma matricula encontrada"
    
    saida = ["Matriculas do aluno %d:" % aluno_id]
    for codigo, nome_turma, expira_em, paga in linhas:
        situacao = "paga" if paga else "aguardando pagamento ate " + expira_em[:16].replace("T", " ")
        saida.append("  - %s (%s) — %s" % (codigo, nome_turma, situacao))
    return "\n".join(saida)

def cancelar_expiradas_cli():
    qtd = service.processar_cancelamento_expiradas()
    return "%d matricula(s) expirada(s) cancelada(s)" % qtd

def menu():
    service.inicializar_sistema()
    while True:
        print("\n1) Matricular  2) Listar  3) Cancelar expiradas  4) Sair")
        opcao = input("> ").strip()
        if opcao == "1":
            print(matricular_cli(input("id do aluno, codigo da turma: ")))
        elif opcao == "2":
            print(listar_cli(int(input("id do aluno: "))))
        elif opcao == "3":
            print(cancelar_expiradas_cli())
        elif opcao == "4":
            break
        else:
            print("Opcao invalida")

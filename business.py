import persistence

def matricular(entrada_usuario): #Negócio importando de Persistência
    """Recebe o texto digitado no formulário, valida, aplica as regras e grava."""
    partes = [p.strip() for p in entrada_usuario.split(",")]
    if len(partes) != 2:
        return "Formato invalido. Use: <id do aluno>, <codigo da turma>"
    if not partes[0].isdigit():
        return "O id do aluno precisa ser um numero"
    aluno_id = int(partes[0])
    turma = partes[1].upper()
    persistence.info_aluno(aluno_id, turma)

def listar(aluno_id): #Negócio
    linhas = persistence.consultar_matriculas(aluno_id)
    if not linhas:
        return "Nenhuma matricula encontrada"
    saida = ["Matriculas do aluno %d:" % aluno_id]
    for codigo, nome_turma, expira_em, paga in linhas:
        situacao = "paga" if paga else "aguardando pagamento ate " + expira_em[:16].replace("T", " ")
        saida.append("  - %s (%s) — %s" % (codigo, nome_turma, situacao))
    return "\n".join(saida)


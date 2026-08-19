from datetime import datetime, timedelta

import persistencia

LIMITE_FALTAS = 3
HORAS_PARA_PAGAR = 48


def matricular(entrada_usuario):
    """Recebe o texto digitado no formulário, valida, aplica as regras e grava."""
    partes = [p.strip() for p in entrada_usuario.split(",")]
    if len(partes) != 2:
        return "Formato invalido. Use: <id do aluno>, <codigo da turma>"
    if not partes[0].isdigit():
        return "O id do aluno precisa ser um numero"
    aluno_id = int(partes[0])
    turma = partes[1].upper()

    resultado_aluno = persistencia.consulta_falta_aluno(aluno_id)
    if isinstance(resultado_aluno, str):
        return resultado_aluno
    nome, faltas = resultado_aluno
    if faltas >= LIMITE_FALTAS:
        return "%s tem %d faltas e nao pode se matricular" % (nome, faltas)

    resultado_turma = persistencia.consulta_vagas(turma)
    if isinstance(resultado_turma, str):
        return resultado_turma
    nome_turma, vagas = resultado_turma

    if vagas <= 0:
        return "Sem vagas em %s" % nome_turma

    ja_matriculado = persistencia.consultar_matricula(aluno_id, turma)
    if ja_matriculado:
        return "%s ja esta matriculado em %s" % (nome, nome_turma)

    agora = datetime.now()
    expira = agora + timedelta(hours=HORAS_PARA_PAGAR)
    persistencia.inserir_matricula(aluno_id, turma, agora.isoformat(), expira.isoformat())

    return "Matricula de %s em %s confirmada. Pague ate %s" % (
        nome,
        nome_turma,
        expira.strftime("%d/%m/%Y as %H:%M"),
    )


def mensagem_expiradas():
    expiradas = persistencia.cancelar_expiradas()
    return "%d matricula(s) expirada(s) cancelada(s)" % len(expiradas)


def listar(aluno_id):
    linhas = persistencia.consulta_aluno_e_turma(aluno_id)

    if not linhas:
        return "Nenhuma matricula encontrada"
    saida = ["Matriculas do aluno %d:" % aluno_id]
    for codigo, nome_turma, expira_em, paga in linhas:
        situacao = "paga" if paga else "aguardando pagamento ate " + expira_em[:16].replace("T", " ")
        saida.append("  - %s (%s) — %s" % (codigo, nome_turma, situacao))
    return "\n".join(saida)

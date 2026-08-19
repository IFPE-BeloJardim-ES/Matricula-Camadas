from matricula_persistencia import (
    buscar_aluno, buscar_turma, checar_ja_matriculado,
    salvar_matricula, atualizar_vagas, buscar_matriculas_expiradas,
    deletar_matricula, buscar_matriculas_por_aluno
)
from datetime import datetime, timedelta
LIMITE_FALTAS = 3
HORAS_PARA_PAGAR = 48

def matricular(aluno_id: int, turma: str):
    """Aplica as regras de negócio para matrícula."""
    linha_aluno = buscar_aluno(aluno_id)
    if linha_aluno is None:
        return "Aluno %d nao encontrado" % aluno_id
    nome, faltas = linha_aluno

    if faltas >= LIMITE_FALTAS:
        return "%s tem %d faltas e nao pode se matricular" % (nome, faltas)

    linha_turma = buscar_turma(turma)
    if linha_turma is None:
        return "Turma %s nao existe" % turma
    nome_turma, vagas = linha_turma

    if vagas <= 0:
        return "Sem vagas em %s" % nome_turma

    ja_matriculado = checar_ja_matriculado(aluno_id, turma)
    if ja_matriculado:
        return "%s ja esta matriculado em %s" % (nome, nome_turma)

    agora = datetime.now()
    expira = agora + timedelta(hours=HORAS_PARA_PAGAR)
    
    salvar_matricula(aluno_id, turma, agora.isoformat(), expira.isoformat())
    atualizar_vagas(turma, -1)

    return "Matricula de %s em %s confirmada. Pague ate %s" % (
        nome,
        nome_turma,
        expira.strftime("%d/%m/%Y as %H:%M"),
    )

def cancelar_expiradas():
    agora = datetime.now().isoformat()
    expiradas = buscar_matriculas_expiradas(agora)
    
    for matricula_id, turma in expiradas:
        deletar_matricula(matricula_id)
        atualizar_vagas(turma, 1)
        
    return "%d matricula(s) expirada(s) cancelada(s)" % len(expiradas)

def listar_matriculas(aluno_id: int):
    linhas = buscar_matriculas_por_aluno(aluno_id)
    return linhas
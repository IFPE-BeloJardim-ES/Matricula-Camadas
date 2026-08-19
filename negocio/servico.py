from datetime import datetime, timedelta

from persistencia import repositorio

LIMITE_FALTAS = 3
HORAS_PARA_PAGAR = 48


def inicializar():
    """Prepara o banco para uso (criação de tabelas + carga inicial)."""
    repositorio.criar_tabelas()
    repositorio.semear()


def matricular(aluno_id, turma):
    """Recebe (aluno_id: int, turma: str) já validados quanto ao formato e
    aplica as regras de negócio. Devolve um dict descrevendo o resultado."""

    linha_aluno = repositorio.buscar_aluno(aluno_id)
    if linha_aluno is None:
        return {"status": "erro", "motivo": "aluno_nao_encontrado", "aluno_id": aluno_id}
    nome, faltas = linha_aluno

    if faltas >= LIMITE_FALTAS:
        return {"status": "erro", "motivo": "faltas", "nome": nome, "faltas": faltas}

    linha_turma = repositorio.buscar_turma(turma)
    if linha_turma is None:
        return {"status": "erro", "motivo": "turma_nao_encontrada", "turma": turma}
    nome_turma, vagas = linha_turma

    if vagas <= 0:
        return {"status": "erro", "motivo": "sem_vagas", "nome_turma": nome_turma}

    if repositorio.existe_matricula(aluno_id, turma):
        return {"status": "erro", "motivo": "ja_matriculado", "nome": nome, "nome_turma": nome_turma}

    agora = datetime.now()
    expira = agora + timedelta(hours=HORAS_PARA_PAGAR)
    repositorio.inserir_matricula(aluno_id, turma, agora.isoformat(), expira.isoformat())

    return {
        "status": "confirmada",
        "nome": nome,
        "nome_turma": nome_turma,
        "expira_em": expira,
    }


def cancelar_expiradas():
    """Cancela matrículas não pagas e vencidas. Devolve a quantidade cancelada."""
    agora = datetime.now().isoformat()
    expiradas = repositorio.listar_expiradas(agora)
    for matricula_id, turma in expiradas:
        repositorio.remover_matricula(matricula_id, turma)
    return len(expiradas)


def listar(aluno_id):
    """Devolve a lista de matrículas do aluno como dicts."""
    linhas = repositorio.listar_matriculas_do_aluno(aluno_id)
    return [
        {"codigo": codigo, "nome_turma": nome_turma, "expira_em": expira_em, "paga": bool(paga)}
        for codigo, nome_turma, expira_em, paga in linhas
    ]
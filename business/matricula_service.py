from datetime import datetime, timedelta
import persistence.sqlite_repository as repo

LIMITE_FALTAS = 3
HORAS_PARA_PAGAR = 48

def inicializar_sistema():
    repo.criar_tabelas()
    repo.semear()

def realizar_matricula(aluno_id, turma_codigo):
    aluno = repo.buscar_aluno(aluno_id)
    if aluno is None:
        return False, "Aluno %d nao encontrado" % aluno_id
    nome, faltas = aluno

    if faltas >= LIMITE_FALTAS:
        return False, "%s tem %d faltas e nao pode se matricular" % (nome, faltas)

    turma = repo.buscar_turma(turma_codigo)
    if turma is None:
        return False, "Turma %s nao existe" % turma_codigo
    nome_turma, vagas = turma

    if vagas <= 0:
        return False, "Sem vagas em %s" % nome_turma

    if repo.matricula_existe(aluno_id, turma_codigo):
        return False, "%s ja esta matriculado em %s" % (nome, nome_turma)

    agora = datetime.now()
    expira = agora + timedelta(hours=HORAS_PARA_PAGAR)
    
    repo.salvar_matricula(aluno_id, turma_codigo, agora.isoformat(), expira.isoformat())

    return True, {
        "nome": nome,
        "nome_turma": nome_turma,
        "expira_em": expira
    }

def processar_cancelamento_expiradas():
    agora_iso = datetime.now().isoformat()
    expiradas = repo.buscar_matriculas_expiradas_nao_pagas(agora_iso)
    if expiradas:
        repo.cancelar_matriculas(expiradas)
    return len(expiradas)

def obter_dados_listar(aluno_id):
    return repo.buscar_matriculas_por_aluno(aluno_id)

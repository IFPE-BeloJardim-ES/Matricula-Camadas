from datetime import datetime, timedelta
# pyrefly: ignore [missing-import]
import persistencia.persistencia as persistencia

LIMITE_FALTAS = 3
HORAS_PARA_PAGAR = 48

#Negócio

def inicializar():
    persistencia.criar_tabelas()
    persistencia.semear()

def matricular(entrada_usuario):
    """Recebe o texto digitado no formulário, valida, aplica as regras e grava."""
    partes = [p.strip() for p in entrada_usuario.split(",")]
    if len(partes) != 2:
        return "Formato invalido. Use: <id do aluno>, <codigo da turma>"
    if not partes[0].isdigit():
        return "O id do aluno precisa ser um numero"
    aluno_id = int(partes[0])
    turma = partes[1].upper()

    linha_aluno = persistencia.buscar_aluno(aluno_id)
    if linha_aluno is None:
        return "Aluno %d nao encontrado" % aluno_id
    nome, faltas = linha_aluno

    if faltas >= LIMITE_FALTAS:
        return "%s tem %d faltas e nao pode se matricular" % (nome, faltas)

    linha_turma = persistencia.buscar_turma(turma)
    if linha_turma is None:
        return "Turma %s nao existe" % turma
    nome_turma, vagas = linha_turma

    if vagas <= 0:
        return "Sem vagas em %s" % nome_turma

    ja_matriculado = persistencia.matricula_existe(aluno_id, turma)
    if ja_matriculado:
        return "%s ja esta matriculado em %s" % (nome, nome_turma)

    agora = datetime.now()
    expira = agora + timedelta(hours=HORAS_PARA_PAGAR)
    
    persistencia.salvar_matricula(aluno_id, turma, agora.isoformat(), expira.isoformat())

    return "Matricula de %s em %s confirmada. Pague ate %s" % (
        nome,
        nome_turma,
        expira.strftime("%d/%m/%Y as %H:%M"),
    )

def cancelar_expiradas():
    agora = datetime.now().isoformat()
    expiradas = persistencia.buscar_expiradas(agora)
    for matricula_id, turma in expiradas:
        persistencia.cancelar_matricula(matricula_id, turma)
    return "%d matricula(s) expirada(s) cancelada(s)" % len(expiradas)

def listar(aluno_id):
    linhas = persistencia.buscar_matriculas_aluno(aluno_id)
    if not linhas:
        return "Nenhuma matricula encontrada"
    saida = ["Matriculas do aluno %d:" % aluno_id]
    for codigo, nome_turma, expira_em, paga in linhas:
        situacao = "paga" if paga else "aguardando pagamento ate " + expira_em[:16].replace("T", " ")
        saida.append("  - %s (%s) — %s" % (codigo, nome_turma, situacao))
    return "\n".join(saida)
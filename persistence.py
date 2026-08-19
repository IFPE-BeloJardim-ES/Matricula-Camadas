import sqlite3
from datetime import datetime, timedelta

BANCO = "escola.db"
LIMITE_FALTAS = 3
HORAS_PARA_PAGAR = 48


def criar_tabelas(): #Persistência
    conn = sqlite3.connect(BANCO)
    conn.execute("CREATE TABLE IF NOT EXISTS aluno (id INTEGER PRIMARY KEY, nome TEXT, faltas INTEGER)")
    conn.execute("CREATE TABLE IF NOT EXISTS turma (codigo TEXT PRIMARY KEY, nome TEXT, vagas INTEGER)")
    conn.execute(
        "CREATE TABLE IF NOT EXISTS matricula ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, aluno_id INTEGER, turma TEXT, "
        "criada_em TEXT, expira_em TEXT, paga INTEGER DEFAULT 0)"
    )
    conn.commit()
    conn.close()


def semear(): #Persistência
    conn = sqlite3.connect(BANCO)
    conn.execute("INSERT OR REPLACE INTO aluno VALUES (42, 'Ana Ribeiro', 1)")
    conn.execute("INSERT OR REPLACE INTO aluno VALUES (43, 'Bruno Lima', 4)")
    conn.execute("INSERT OR REPLACE INTO turma VALUES ('ES2', 'Engenharia de Software II', 2)")
    conn.execute("INSERT OR REPLACE INTO turma VALUES ('AS1', 'Arquitetura de Software', 0)")
    conn.commit()
    conn.close()

def info_aluno(aluno_id, turma): #Persistência 
    conn = sqlite3.connect(BANCO)
    #Consulta aluno e verifica se existe
    linha_aluno = conn.execute("SELECT nome, faltas FROM aluno WHERE id = ?", (aluno_id,)).fetchone()
    if linha_aluno is None:
        conn.close()
        return "Aluno %d nao encontrado" % aluno_id
    nome, faltas = linha_aluno
    #Consulta faltas e verifica se está dentro do limite
    if faltas >= LIMITE_FALTAS:
        conn.close()
        return "%s tem %d faltas e nao pode se matricular" % (nome, faltas)
    #Consulta a turma e verifica se existe
    linha_turma = conn.execute("SELECT nome, vagas FROM turma WHERE codigo = ?", (turma,)).fetchone()
    if linha_turma is None:
        conn.close()
        return "Turma %s nao existe" % turma
    nome_turma, vagas = linha_turma

    #Verifica se há vagas na turma
    if vagas <= 0:
        conn.close()
        return "Sem vagas em %s" % nome_turma

    ja_matriculado = conn.execute(
        "SELECT 1 FROM matricula WHERE aluno_id = ? AND turma = ?", (aluno_id, turma)
    ).fetchone()

    #Verifica se o aluno já está matriculado
    if ja_matriculado:
        conn.close()
        return "%s ja esta matriculado em %s" % (nome, nome_turma)

    agora = datetime.now()
    expira = agora + timedelta(hours=HORAS_PARA_PAGAR)
    conn.execute(
        "INSERT INTO matricula (aluno_id, turma, criada_em, expira_em) VALUES (?, ?, ?, ?)",
        (aluno_id, turma, agora.isoformat(), expira.isoformat()),
    )
    conn.execute("UPDATE turma SET vagas = vagas - 1 WHERE codigo = ?", (turma,))
    conn.commit()
    conn.close()
    #Retorna mensagem de confirmação com prazo para pagamento
    return "Matricula de %s em %s confirmada. Pague ate %s" % (
        nome,
        nome_turma,
        expira.strftime("%d/%m/%Y as %H:%M"),
    )


def cancelar_expiradas(): #Persistência
    conn = sqlite3.connect(BANCO)
    agora = datetime.now().isoformat()
    expiradas = conn.execute(
        "SELECT id, turma FROM matricula WHERE paga = 0 AND expira_em < ?", (agora,)
    ).fetchall()
    for matricula_id, turma in expiradas:
        conn.execute("DELETE FROM matricula WHERE id = ?", (matricula_id,))
        conn.execute("UPDATE turma SET vagas = vagas + 1 WHERE codigo = ?", (turma,))
    conn.commit()
    conn.close()
    return "%d matricula(s) expirada(s) cancelada(s)" % len(expiradas)


def consultar_matriculas(aluno_id): #Persistência
    conn = sqlite3.connect(BANCO)
    linhas = conn.execute(
        "SELECT m.turma, t.nome, m.expira_em, m.paga "
        "FROM matricula m JOIN turma t ON t.codigo = m.turma WHERE m.aluno_id = ?",
        (aluno_id,),
    ).fetchall()
    conn.close()
    return linhas
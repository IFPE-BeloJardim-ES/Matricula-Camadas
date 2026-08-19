import sqlite3

BANCO = "escola.db"

def criar_tabelas():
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

def semear():
    conn = sqlite3.connect(BANCO)
    conn.execute("INSERT OR REPLACE INTO aluno VALUES (42, 'Ana Ribeiro', 1)")
    conn.execute("INSERT OR REPLACE INTO aluno VALUES (43, 'Bruno Lima', 4)")
    conn.execute("INSERT OR REPLACE INTO turma VALUES ('ES2', 'Engenharia de Software II', 2)")
    conn.execute("INSERT OR REPLACE INTO turma VALUES ('AS1', 'Arquitetura de Software', 0)")
    conn.commit()
    conn.close()

def buscar_aluno(aluno_id):
    conn = sqlite3.connect(BANCO)
    aluno = conn.execute("SELECT nome, faltas FROM aluno WHERE id = ?", (aluno_id,)).fetchone()
    conn.close()
    return aluno

def buscar_turma(codigo):
    conn = sqlite3.connect(BANCO)
    turma = conn.execute("SELECT nome, vagas FROM turma WHERE codigo = ?", (codigo,)).fetchone()
    conn.close()
    return turma

def matricula_existe(aluno_id, codigo_turma):
    conn = sqlite3.connect(BANCO)
    existe = conn.execute(
        "SELECT 1 FROM matricula WHERE aluno_id = ? AND turma = ?", (aluno_id, codigo_turma)
    ).fetchone()
    conn.close()
    return bool(existe)

def salvar_matricula(aluno_id, turma, criada_em, expira_em):
    conn = sqlite3.connect(BANCO)
    conn.execute(
        "INSERT INTO matricula (aluno_id, turma, criada_em, expira_em) VALUES (?, ?, ?, ?)",
        (aluno_id, turma, criada_em, expira_em),
    )
    conn.execute("UPDATE turma SET vagas = vagas - 1 WHERE codigo = ?", (turma,))
    conn.commit()
    conn.close()

def buscar_matriculas_expiradas_nao_pagas(agora_iso):
    conn = sqlite3.connect(BANCO)
    expiradas = conn.execute(
        "SELECT id, turma FROM matricula WHERE paga = 0 AND expira_em < ?", (agora_iso,)
    ).fetchall()
    conn.close()
    return expiradas

def cancelar_matriculas(expiradas):
    conn = sqlite3.connect(BANCO)
    for matricula_id, turma in expiradas:
        conn.execute("DELETE FROM matricula WHERE id = ?", (matricula_id,))
        conn.execute("UPDATE turma SET vagas = vagas + 1 WHERE codigo = ?", (turma,))
    conn.commit()
    conn.close()

def buscar_matriculas_por_aluno(aluno_id):
    conn = sqlite3.connect(BANCO)
    linhas = conn.execute(
        "SELECT m.turma, t.nome, m.expira_em, m.paga "
        "FROM matricula m JOIN turma t ON t.codigo = m.turma WHERE m.aluno_id = ?",
        (aluno_id,),
    ).fetchall()
    conn.close()
    return linhas

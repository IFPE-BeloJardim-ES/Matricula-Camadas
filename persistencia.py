import sqlite3
from datetime import datetime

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
    conn.execute("INSERT OR REPLACE INTO aluno VALUES (44, 'Carla Souza', 0)")
    conn.execute("INSERT OR REPLACE INTO aluno VALUES (45, 'Diego Faria', 0)")
    conn.execute("INSERT OR REPLACE INTO aluno VALUES (46, 'Eva Torres', 2)")
    conn.execute("INSERT OR REPLACE INTO turma VALUES ('ES2', 'Engenharia de Software II', 5)")
    conn.execute("INSERT OR REPLACE INTO turma VALUES ('AS1', 'Arquitetura de Software', 3)")
    conn.execute("INSERT OR REPLACE INTO turma VALUES ('BD1', 'Banco de Dados I', 4)")
    conn.commit()
    conn.close()


def consulta_falta_aluno(aluno_id):
    conn = sqlite3.connect(BANCO)
    linha_aluno = conn.execute("SELECT nome, faltas FROM aluno WHERE id = ?", (aluno_id,)).fetchone()
    conn.close()

    if linha_aluno is None:
        return "Aluno %d nao encontrado" % aluno_id

    return linha_aluno


def consulta_vagas(turma):
    conn = sqlite3.connect(BANCO)
    linha_turma = conn.execute("SELECT nome, vagas FROM turma WHERE codigo = ?", (turma,)).fetchone()
    conn.close()
    if linha_turma is None:
        return "Turma %s nao existe" % turma
    return linha_turma


def consultar_matricula(aluno_id, turma):
    conn = sqlite3.connect(BANCO)
    resultado = conn.execute(
        "SELECT 1 FROM matricula WHERE aluno_id = ? AND turma = ?", (aluno_id, turma)
    ).fetchone()
    conn.close()
    return resultado


def inserir_matricula(aluno_id, turma, criada_em, expira_em):
    conn = sqlite3.connect(BANCO)
    conn.execute(
        "INSERT INTO matricula (aluno_id, turma, criada_em, expira_em) VALUES (?, ?, ?, ?)",
        (aluno_id, turma, criada_em, expira_em),
    )
    conn.execute("UPDATE turma SET vagas = vagas - 1 WHERE codigo = ?", (turma,))
    conn.commit()
    conn.close()


def cancelar_expiradas():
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

    return expiradas


def consulta_aluno_e_turma(aluno_id):
    conn = sqlite3.connect(BANCO)
    linhas = conn.execute(
        "SELECT m.turma, t.nome, m.expira_em, m.paga "
        "FROM matricula m JOIN turma t ON t.codigo = m.turma WHERE m.aluno_id = ?",
        (aluno_id,),
    ).fetchall()
    conn.close()
    return linhas

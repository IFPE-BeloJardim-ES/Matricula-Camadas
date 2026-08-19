import sqlite3
from datetime import datetime, timedelta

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
    linha = conn.execute("SELECT nome, faltas FROM aluno WHERE id = ?", (aluno_id,)).fetchone()
    conn.close()
    return linha

def buscar_turma(codigo):
    conn = sqlite3.connect(BANCO)
    linha = conn.execute("SELECT nome, vagas FROM turma WHERE codigo = ?", (codigo,)).fetchone()
    conn.close()
    return linha

def checar_ja_matriculado(aluno_id, turma):
    conn = sqlite3.connect(BANCO)
    linha = conn.execute("SELECT 1 FROM matricula WHERE aluno_id = ? AND turma = ?", (aluno_id, turma)).fetchone()
    conn.close()
    return linha is not None

def salvar_matricula(aluno_id, turma, criada_em, expira_em):
    conn = sqlite3.connect(BANCO)
    conn.execute(
        "INSERT INTO matricula (aluno_id, turma, criada_em, expira_em) VALUES (?, ?, ?, ?)",
        (aluno_id, turma, criada_em, expira_em),
    )
    conn.commit()
    conn.close()

def atualizar_vagas(codigo, diferenca):
    conn = sqlite3.connect(BANCO)
    conn.execute("UPDATE turma SET vagas = vagas + ? WHERE codigo = ?", (diferenca, codigo))
    conn.commit()
    conn.close()

def buscar_matriculas_expiradas(agora):
    conn = sqlite3.connect(BANCO)
    linhas = conn.execute(
        "SELECT id, turma FROM matricula WHERE paga = 0 AND expira_em < ?", (agora,)
    ).fetchall()
    conn.close()
    return linhas

def deletar_matricula(matricula_id):
    conn = sqlite3.connect(BANCO)
    conn.execute("DELETE FROM matricula WHERE id = ?", (matricula_id,))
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


# Sistema de Matrícula — versão monolítica

Exercício da aula *Estilos Arquiteturais II: Arquitetura em Camadas*.

Um arquivo só, funcionando. Nada aqui está errado do ponto de vista funcional:
interface de terminal, regras de negócio e acesso ao banco convivem no mesmo
módulo, e é isso que vocês vão resolver.

## Como rodar

Requer apenas Python 3.8+ (o `sqlite3` já vem na biblioteca padrão).

```
python matricula_monolito.py
```

O programa cria `escola.db` na pasta atual e semeia dois alunos e duas turmas:

| Aluno | id | Faltas |
|---|---|---|
| Ana Ribeiro | 42 | 1 |
| Bruno Lima | 43 | 4 |

| Turma | Código | Vagas |
|---|---|---|
| Engenharia de Software II | ES2 | 2 |
| Arquitetura de Software | AS1 | 0 |

Apague `escola.db` para voltar ao estado inicial.

### Roteiro de teste

Rode esta sequência antes de começar e anote as respostas do programa. Ao
terminar a refatoração, rode de novo: as respostas devem ser as mesmas.

1. `1` → `42, ES2`
2. `1` → `42, ES2` (de novo)
3. `1` → `43, ES2`
4. `1` → `42, AS1`
5. `2` → `42`
6. `3`

## A atividade

Separem o código em três camadas — apresentação, negócio e persistência — **sem
alterar o comportamento observável do programa**.

Antes de mover qualquer linha, leiam o arquivo inteiro e marquem, para cada
função, quais responsabilidades ela acumula.

### Entregas

#### 1. Árvore de arquivos

```
Matricula-Camadas/
├── apresentacao.py      # camada de apresentação (menu/terminal)
├── negocio.py           # camada de negócio (regras)
├── persistencia.py      # camada de persistência (banco de dados)
├── matricula_monolito.py
└── escola.db            # gerado ao rodar
```

#### 2. Tabela de imports permitidos

| Módulo | Pode importar | Nunca importa |
|---|---|---|
| `apresentacao` | `negocio`, `persistencia` | — |
| `negocio` | `persistencia` | `apresentacao` |
| `persistencia` | — | `negocio`, `apresentacao` |

#### 3. Decisões que geraram discussão

- **`cancelar_expiradas` ficou na persistência**, pois ela acessa o banco diretamente para deletar e repor vagas; a lógica de "quais expiram" é determinada por uma query SQL, não por uma regra de negócio computada em Python.
- **`mensagem_expiradas` ficou no negócio**, pois formata o resultado de `cancelar_expiradas` em uma mensagem para o usuário — é ela quem decide o que comunicar, não onde gravar.
- **As funções internas de `matricular`** (`consulta_falta_aluno`, `consulta_vagas`, `consultar_matricula`) foram promovidas a funções de módulo em `persistencia.py`, pois faziam acesso ao banco de dados — responsabilidade exclusiva dessa camada.

#### 4. Camadas fechadas ou abertas?

As camadas ficaram **fechadas**: cada módulo só importa a camada imediatamente abaixo (`apresentacao → negocio → persistencia`), sem pular níveis. Isso garante que uma mudança em `persistencia` não force alterações em `apresentacao`, e que o banco possa ser trocado sem tocar nas regras de negócio.

---

### Perguntas para responder na apresentação

**Onde ficou a validação do formato do texto digitado? Por quê ali?**
Em `negocio.py`, dentro de `matricular()`. A validação é uma regra de negócio: define o que é uma entrada válida para o sistema, não como exibir a tela nem como gravar no banco. A camada de apresentação apenas repassa o texto bruto.

**A camada de negócio devolve texto pronto para exibir ou dados? O que isso custa?**
Escolhi devolver **texto pronto** (strings com a mensagem já formatada). Isso simplifica a apresentação — ela só faz `print()` — mas acopla o negócio ao idioma e ao formato da saída. Se o sistema virasse uma API, essas strings teriam de ser substituídas por objetos com código de status e dados separados.

**Se amanhã o sistema virasse uma API web, quantos arquivos precisariam mudar?**
Apenas **1**: `apresentacao.py` seria substituído por um arquivo com rotas. `negocio.py` e `persistencia.py` ficariam intactos — desde que o negócio passasse a retornar dados em vez de strings prontas.

---

### Desafio extra

Se terminarem antes: troquem a persistência por um dicionário em memória **sem
alterar uma linha da camada de negócio**.

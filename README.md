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

1. Árvore de pastas e arquivos:

   ```
   main.py
   apresentacao/
       __init__.py
       cli.py
   negocio/
       __init__.py
       servico.py
   persistencia/
       __init__.py
       repositorio.py
   test_integracao.py
   ```

2. Tabela de imports permitidos — ver abaixo.

3. Decisões que geraram discussão:

   `negocio.servico` devolve dict, não string pronta, para que a mesma regra sirva qualquer front (terminal, API) sem carregar formatação de texto.

   A validação de formato do texto digitado (`"42, ES2"`) ficou na apresentação porque é regra de interface de terminal, não regra de matrícula.

   A inicialização do banco (`criar_tabelas`/`semear`) foi exposta como `negocio.servico.inicializar()` em vez de a apresentação chamar `persistencia` direto, para manter a regra "apresentação nunca importa persistência" sem exceções.

   `persistencia.repositorio` foi quebrado em uma função por operação (`buscar_aluno`, `buscar_turma`, `existe_matricula`, `inserir_matricula`, `listar_expiradas`, `remover_matricula`, `listar_matriculas_do_aluno`) para que `negocio` nunca precise escrever SQL.

4. Camadas fechadas (strict layering): `apresentacao` só fala com `negocio`, `negocio` só fala com `persistencia` — nenhuma pula a que está imediatamente abaixo. Justificativa: projeto pequeno, sem exigência de performance que compensasse abrir uma exceção, e camada fechada facilita testar/trocar cada camada isoladamente (ver desafio extra).

### Tabela de imports

| Módulo | Pode importar | Nunca importa |
|---|---|---|
| `apresentacao` | `negocio` | `persistencia`, `sqlite3` |
| `negocio` | `persistencia` | `apresentacao` |
| `persistencia` | `sqlite3`, `datetime` | `negocio`, `apresentacao` |
| `main` | `apresentacao`, `negocio`, `persistencia` (ponto de composição, não é camada) | — |

### Perguntas para responder na apresentação

- Onde ficou a validação do formato do texto digitado? Por quê ali?

  Em `apresentacao/cli.py`, na função `matricular(entrada_usuario)` (`split(",")`, contagem de partes, `isdigit()`). Fica ali porque é validação de formato de entrada — característica da interface de terminal — e não uma regra do domínio "matrícula"; a camada de negócio já recebe `aluno_id` como `int` e `turma` como `str`.

- A camada de negócio devolve texto pronto para exibir ou dados? Qual das duas
  opções o grupo escolheu, e o que isso custa?

  Dados. `negocio.servico.matricular`, `cancelar_expiradas` e `listar` devolvem dict / int / lista de dicts; quem monta a frase final é `apresentacao.cli._formatar_matricular`. Custo: uma função extra de tradução na apresentação e a necessidade de manter estável o vocabulário de chaves (`status`, `motivo`, `nome`, ...) como contrato entre as camadas. Ganho: `negocio` fica reutilizável por qualquer front sem strings em português fixas nele.

- Se amanhã o sistema virasse uma API web, quantos arquivos precisariam mudar?

  Só `apresentacao/cli.py` (trocado por, por exemplo, `apresentacao/api.py` com Flask/FastAPI chamando as mesmas funções de `negocio.servico`). `negocio/servico.py` e `persistencia/repositorio.py` continuam exatamente iguais.

### Desafio extra

Se terminarem antes: troquem a persistência por um dicionário em memória **sem
alterar uma linha da camada de negócio**.

## Colaboradores

- David Soares
- João Lucas Soares
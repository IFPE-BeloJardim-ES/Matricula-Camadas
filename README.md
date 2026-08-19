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

1. **Árvore de pastas e arquivos:**
   - `matricula_apresentacao.py` (Apresentação)
   - `matricula_negocio.py` (Negócio)
   - `matricula_persistencia.py` (Persistência)

2. **Tabela de imports permitidos:** preenchida abaixo.

3. **Justificativa de decisão:** Decidimos que a validação estrutural do texto (como `.split(",")` e `.isdigit()`) seria movida totalmente para a camada de apresentação, para que a camada de negócio recebesse apenas argumentos tipados (`int`, `str`), mantendo-a isolada de detalhes da interface de terminal.

4. **Camadas fechadas ou abertas:** Fechadas. A apresentação só se comunica com a camada de negócio para a execução do sistema (e isoladamente chama a criação de tabelas da persistência apenas na inicialização), e o negócio só fala com a persistência, garantindo que o banco não vaze para a interface.

### Tabela de imports

| Módulo | Pode importar | Nunca importa |
|---|---|---|
| `matricula_apresentacao.py` | `matricula_negocio.py`, `matricula_persistencia.py` (apenas p/ seed) | `sqlite3` |
| `matricula_negocio.py` | `matricula_persistencia.py` | `matricula_apresentacao.py`, `sqlite3` |
| `matricula_persistencia.py` | `sqlite3`, `datetime` | `matricula_negocio.py`, `matricula_apresentacao.py` |

### Perguntas para responder na apresentação

- **Onde ficou a validação do formato do texto digitado? Por quê ali?**

Na camada de apresentação, porque tratar a string bruta (`split`, checar se é dígito) e alertar sobre o formato é puramente detalhe de interface/UI. O negócio já deve receber dados tipados limpos.

- **A camada de negócio devolve texto pronto para exibir ou dados? Qual das duas opções o grupo escolheu, e o que isso custa?**

O negócio devolve texto pronto na hora de criar a matrícula, mas devolve os dados puros (lista de tuplas) na hora de listar. Devolver texto pronto custa flexibilidade: se no futuro precisarmos internacionalizar a mensagem ou enviá-la num JSON de API, a camada de negócio precisará ser alterada ou forçará a nova interface a fazer um parse de string.

- **Se amanhã o sistema virasse uma API web, quantos arquivos precisariam mudar?**

Apenas 1 arquivo. O `matricula_apresentacao.py` seria descartado ou substituído pelas rotas de um framework Web (como FastAPI ou Flask), e os arquivos de Negócio e Persistência seriam reaproveitados sem alterar uma única linha.

### Desafio extra

Se terminarem antes: troquem a persistência por um dicionário em memória **sem
alterar uma linha da camada de negócio**.

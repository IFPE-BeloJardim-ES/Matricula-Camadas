# Sistema de Matrícula — arquitetura em camadas

Exercício da aula de Arquitetura de Software II.

O objetivo deste projeto é separar as responsabilidades do sistema em três camadas:

- apresentação: interação com o usuário
- negócio: regras e validações
- persistência: acesso ao banco de dados

A versão inicial era monolítica, com tudo em um único arquivo. A refatoração busca preserva o comportamento observável do programa, mantendo a mesma funcionalidade, mas organizando melhor o código.

## Como rodar

Requer Python 3.8+ e a biblioteca padrão `sqlite3`.

```bash
python matricula_monolito.py
```

Ao executar, o programa cria o arquivo `escola.db` na pasta atual e semeia dados iniciais de alunos e turmas.

## Estrutura do projeto

```text
Matricula-Camadas/
├── Camadas/
│   ├── apresentacao/
│   │   ├── listar.py
│   │   └── menu.py
│   ├── negocio/
│   │   └── matricula.py
│   └── persistencia/
│       ├── cancelar.py
│       ├── criar_table.py
│       └── semear_table.py
├── matricula_monolito.py
├── README.md
├── test_integracao.py
├── escola.db
└── __pycache__/
```

## Responsabilidade de cada camada

### Camada de apresentação
Arquivos:
- `Camadas/apresentacao/menu.py`
- `Camadas/apresentacao/listar.py`

Responsabilidade:
- receber entrada do usuário
- mostrar mensagens na tela
- chamar as operações de negócio

### Camada de negócio
Arquivo:
- `Camadas/negocio/matricula.py`

Responsabilidade:
- validar dados enviados pelo usuário
- aplicar regras da matrícula
- decidir se a operação pode ser concluída

### Camada de persistência
Arquivos:
- `Camadas/persistencia/criar_table.py`
- `Camadas/persistencia/semear_table.py`
- `Camadas/persistencia/cancelar.py`

Responsabilidade:
- criar tabelas
- gravar e consultar dados no SQLite
- manter o banco em estado consistente

## Tabela de imports

| Módulo | Pode importar | Nunca importa |
|---|---|---|
| `apresentacao` | `negocio`, `persistencia` | `apresentacao` |
| `negocio` | `persistencia` | `apresentacao` |
| `persistencia` | `sqlite3` e estruturas internas do banco | `apresentacao`, `negocio` |

Observação: o ideal da arquitetura em camadas é que:
- apresentação dependa da negócio
- negócio dependa da persistência
- persistência não dependa de camadas superiores

## Decisões discutidas no grupo

- Colocamos a validação de matrícula na camada de negócio porque essa regra pertence ao domínio do sistema e não à interface.
- Separamos o banco em persistência para concentrar toda a lógica de acesso ao SQLite em um único lugar.
- A apresentação ficou responsável somente por interagir com o usuário, sem decidir regras de negócio.
- Mantivemos mensagens de retorno prontas para exibir para simplificar a camada de interface, mesmo sabendo que isso acopla um pouco a apresentação.

## Camadas fechadas ou abertas?

As camadas ficaram, em geral, mais fechadas do que abertas. Isso porque a regra de negócio e a persistência não dependem diretamente da interface de terminal. A ideia foi proteger o núcleo do sistema de mudanças externas.

Mesmo assim, há ainda um pequeno acoplamento: a camada de apresentação acessa a persistência em alguns pontos. Isso deixa a arquitetura um pouco menos fechada do que o ideal, mas ainda mantém a organização em camadas.

## Perguntas para apresentação

### 1) Onde ficou a validação do formato do texto digitado? Por quê ali?

A validação ficou na função `matricular()` dentro de `Camadas/negocio/matricula.py`.

Ela está ali porque o formato da entrada é uma regra de negócio: antes de gravar qualquer coisa no banco, o sistema precisa confirmar que os dados informados são válidos.

### 2) A camada de negócio devolve texto pronto para exibir ou dados? Qual opção o grupo escolheu, e o que isso custa?

O grupo escolheu devolver texto pronto para exibir. A função `matricular()` retorna mensagens como:

- `Formato invalido. Use: <id do aluno>, <codigo da turma>`
- `Matricula de Ana Ribeiro em ES2 confirmada.`

Isso deixa a camada de apresentação simples, mas custa um pouco de acoplamento: a regra de negócio precisa saber como a mensagem será exibida ao usuário.

### 3) Se amanhã o sistema virasse uma API web, quantos arquivos precisariam mudar?

Em teoria, poucos arquivos. O núcleo do sistema — regras de negócio e persistência — poderia continuar praticamente igual. O que mudaria seria principalmente a camada de apresentação, que passaria a receber e responder via HTTP em vez de terminal.

Ou seja, a maior mudança seria na interface de entrada e saída, e não na lógica do domínio.
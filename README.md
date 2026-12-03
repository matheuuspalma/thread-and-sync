# Prática 1 — Multitarefas

Trabalho da disciplina **Programação de Aplicações de Alto Desempenho**.

O programa compara a execução **sequencial** e **concorrente** de tarefas que
simulam operações de entrada/saída (E/S). Cada tarefa apenas espera um tempo
com `time.sleep()`, que libera o GIL e permite que as outras threads avancem.

## Tarefas

| Tarefa | Duração simulada |
|---|---:|
| Sensor | 1,0 s |
| Banco de dados | 2,0 s |
| Relatório | 1,5 s |
| Backup (opcional, exercício) | 1,2 s |

## Como executar

Requisito: **Python 3.10+** (testado com Python 3.14.2). Só usa a biblioteca
padrão — não há dependências para instalar.

```bash
# Três tarefas do roteiro
python pratica1_multitarefas.py

# Exercício: acrescenta a quarta tarefa (Backup, 1,2 s)
python pratica1_multitarefas.py --extra
```

No Windows, se os acentos aparecerem trocados no terminal:

```powershell
$env:PYTHONIOENCODING="utf-8"
```

## Resultados

Saída real em `resultados/pratica1_base.txt`:

| Modo | Tempo total | Ganho | Redução |
|---|---:|---:|---:|
| Sequencial | 4,50 s | — | — |
| Concorrente | 2,00 s | 2,25× | 55,5% |

Com a quarta tarefa (`resultados/pratica1_extra.txt`):

| Modo | Tempo total | Ganho |
|---|---:|---:|
| Sequencial | 5,70 s | — |
| Concorrente | 2,00 s | 2,85× |

O tempo sequencial é a **soma** das durações. No modo concorrente, as esperas se
sobrepõem e o total fica próximo da **maior tarefa** (2,0 s).

## O que o código demonstra

- Criação de threads com `Thread(target=..., args=...)`.
- `start()` inicia a thread e retorna imediatamente.
- `join()` espera a conclusão antes de ler os resultados.
- Memória compartilhada: cada thread grava em uma posição diferente da lista
  `resultados`; como os índices são exclusivos, não há condição de corrida e
  não é necessário `Lock` nesta prática.

## Perguntas do roteiro

**Por que o modo concorrente não soma os 4,5 s?**
Porque as três esperas acontecem ao mesmo tempo. O tempo total é limitado pela
tarefa mais longa.

**Por que a quarta tarefa não aumenta o tempo concorrente?**
Porque ela dura 1,2 s e cabe dentro da janela de 2,0 s já aberta pela tarefa
mais longa. No modo sequencial, ela acrescenta 1,2 s ao total.

**Qual é o papel de `start()` e `join()`?**
`start()` coloca a thread para executar; `join()` bloqueia a thread chamadora
até a thread alvo terminar, garantindo que os resultados estejam prontos.

**Por que não foi usado `Lock`?**
Porque não há escrita concorrente no mesmo dado: cada thread escreve em um
índice diferente da lista.

## Estrutura

```
pratica1_multitarefas.py   # programa principal
resultados/                # saídas reais das execuções
  pratica1_base.txt
  pratica1_extra.txt
README.md
LICENSE
```

## Licença

Este projeto está licenciado sob a **GNU General Public License v3.0**.
Consulte o arquivo [LICENSE](LICENSE).

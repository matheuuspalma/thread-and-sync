"""
Prática 1 — Multitarefas
Disciplina: Programação de Aplicações de Alto Desempenho
Tema: Threads e sincronização

Objetivo
--------
Comparar a execução sequencial e a execução concorrente de tarefas que
simulam operações de entrada/saída (E/S). Cada tarefa apenas "espera" um
tempo com time.sleep(), que libera o GIL e permite que as outras threads
avancem — por isso o tempo total concorrente se aproxima da tarefa mais
longa, e não da soma das durações.

Uso
---
    python pratica1_multitarefas.py
    python pratica1_multitarefas.py --extra

A opção --extra acrescenta a quarta tarefa pedida no exercício do slide 4.

Observação
----------
Cada thread grava em uma posição diferente da lista "resultados".
Como os índices são exclusivos, não há condição de corrida nessa escrita;
não é necessário Lock nesta prática.
"""

from __future__ import annotations

import argparse
import sys
import threading
from time import perf_counter, sleep

# Tarefas do roteiro: (nome, duração simulada em segundos)
TAREFAS = [
    ("Sensor", 1.0),
    ("Banco de dados", 2.0),
    ("Relatório", 1.5),
]

# Quarta tarefa sugerida no exercício do slide 4
TAREFA_EXTRA = ("Backup", 1.2)


def executar_tarefa(
    indice: int,
    nome: str,
    duracao: float,
    resultados: list[dict | None],
) -> None:
    """Simula uma tarefa de E/S e registra o resultado na posição ``indice``."""
    inicio = perf_counter()
    sleep(duracao)  # simula a espera de E/S (disco, rede, banco etc.)
    fim = perf_counter()

    resultados[indice] = {
        "nome": nome,
        "previsto": duracao,
        "real": fim - inicio,
        "thread": threading.current_thread().name,
    }


def executar_sequencial(tarefas: list[tuple[str, float]]) -> tuple[list[dict | None], float]:
    """Executa uma tarefa depois da outra, na própria thread principal."""
    resultados: list[dict | None] = [None] * len(tarefas)

    inicio = perf_counter()
    for i, (nome, duracao) in enumerate(tarefas):
        executar_tarefa(i, nome, duracao, resultados)
    total = perf_counter() - inicio

    return resultados, total


def executar_concorrente(tarefas: list[tuple[str, float]]) -> tuple[list[dict | None], float]:
    """Cria uma thread por tarefa, inicia todas e aguarda todas com join()."""
    resultados: list[dict | None] = [None] * len(tarefas)
    threads: list[threading.Thread] = []

    # 1) Criação: cada Thread recebe a função e os argumentos.
    for i, (nome, duracao) in enumerate(tarefas):
        t = threading.Thread(
            target=executar_tarefa,
            args=(i, nome, duracao, resultados),
            name=f"T{i + 1}",
        )
        threads.append(t)

    # 2) Execução: start() coloca cada thread para rodar.
    inicio = perf_counter()
    for t in threads:
        t.start()

    # 3) Sincronização: join() espera a conclusão de cada thread.
    for t in threads:
        t.join()
    total = perf_counter() - inicio

    return resultados, total


def imprimir_resultados(
    titulo: str,
    resultados: list[dict | None],
    total: float,
) -> None:
    print(f"\n--- {titulo} ---")
    for r in resultados:
        assert r is not None
        print(
            f"  [{r['thread']:>10}] {r['nome']:<15} "
            f"previsto: {r['previsto']:4.2f} s | "
            f"real: {r['real']:4.2f} s"
        )
    print(f"  Tempo total: {total:.2f} s")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Prática 1 — comparação entre execução sequencial e concorrente."
    )
    parser.add_argument(
        "--extra",
        action="store_true",
        help="acrescenta a quarta tarefa (Backup, 1,2 s) do exercício.",
    )
    args = parser.parse_args()

    tarefas = list(TAREFAS)
    if args.extra:
        tarefas.append(TAREFA_EXTRA)

    print("=" * 62)
    print("PRÁTICA 1 — MULTITAREFAS")
    print("=" * 62)
    print("Tarefas (simulação de E/S):")
    for nome, duracao in tarefas:
        print(f"  - {nome:<15} {duracao:4.2f} s")
    print(f"  Soma das durações: {sum(d for _, d in tarefas):.2f} s")
    print(f"  Maior tarefa.....: {max(d for _, d in tarefas):.2f} s")

    res_seq, total_seq = executar_sequencial(tarefas)
    res_conc, total_conc = executar_concorrente(tarefas)

    imprimir_resultados("MODO SEQUENCIAL", res_seq, total_seq)
    imprimir_resultados("MODO CONCORRENTE", res_conc, total_conc)

    ganho = total_seq / total_conc if total_conc > 0 else 0.0
    reducao = (1 - total_conc / total_seq) * 100 if total_seq > 0 else 0.0

    print("\n" + "=" * 62)
    print("RESUMO")
    print("=" * 62)
    print(f"  Sequencial .....: {total_seq:5.2f} s")
    print(f"  Concorrente ....: {total_conc:5.2f} s")
    print(f"  Ganho ..........: {ganho:5.2f}x")
    print(f"  Redução de tempo: {reducao:5.1f}%")
    print(
        "\n  As esperas se sobrepuseram: o modo concorrente ficou próximo\n"
        "  da tarefa mais longa, não da soma das durações."
    )
    print(
        "\n  start(): inicia a thread.\n"
        "  join() : bloqueia quem chamou até a thread terminar."
    )

    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())

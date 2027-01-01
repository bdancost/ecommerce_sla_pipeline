import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt

DB_PATH = Path("data/warehouse.db")
OUT_DIR = Path("docs/charts")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def plot_sla_por_transportadora(conn: sqlite3.Connection) -> None:
    rows = conn.execute(
        "SELECT carrier, pct_no_prazo FROM mart_kpi_sla_por_transportadora ORDER BY pct_no_prazo ASC"
    ).fetchall()
    carriers = [r[0] for r in rows]
    pcts = [r[1] for r in rows]

    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.barh(carriers, pcts, color="#2563eb")
    ax.set_xlim(0, 105)
    ax.set_xlabel("% de pedidos entregues no prazo")
    ax.set_title("SLA por Transportadora")
    ax.bar_label(bars, fmt="%.1f%%", padding=4)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "sla_por_transportadora.png", dpi=150)
    plt.close(fig)


def plot_sla_por_uf(conn: sqlite3.Connection) -> None:
    rows = conn.execute(
        "SELECT uf, pct_no_prazo FROM mart_kpi_sla_por_uf ORDER BY pct_no_prazo ASC"
    ).fetchall()
    ufs = [r[0] for r in rows]
    pcts = [r[1] for r in rows]

    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.bar(ufs, pcts, color="#0f766e")
    ax.set_ylim(0, 110)
    ax.set_ylabel("% no prazo")
    ax.set_title("SLA por Estado (UF)")
    ax.bar_label(bars, fmt="%.1f%%", padding=3, fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "sla_por_uf.png", dpi=150)
    plt.close(fig)


def plot_receita_atrasada(conn: sqlite3.Connection) -> None:
    rows = conn.execute(
        """
        SELECT category, receita_total, receita_atrasada
        FROM mart_kpi_receita_impactada_atraso
        ORDER BY receita_atrasada DESC
        """
    ).fetchall()
    categories = [r[0] for r in rows]
    receita_total = [r[1] for r in rows]
    receita_atrasada = [r[2] for r in rows]

    x = range(len(categories))
    width = 0.38

    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    ax.bar([i - width / 2 for i in x], receita_total, width=width, label="Receita Total", color="#64748b")
    ax.bar([i + width / 2 for i in x], receita_atrasada, width=width, label="Receita Atrasada", color="#dc2626")
    ax.set_xticks(list(x))
    ax.set_xticklabels(categories)
    ax.set_ylabel("R$")
    ax.set_title("Receita Total vs. Receita Entregue em Atraso por Categoria")
    ax.legend()
    fig.tight_layout()
    fig.savefig(OUT_DIR / "receita_impactada_atraso.png", dpi=150)
    plt.close(fig)


def main() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        plot_sla_por_transportadora(conn)
        plot_sla_por_uf(conn)
        plot_receita_atrasada(conn)
    print(f"Gráficos salvos em {OUT_DIR}/")


if __name__ == "__main__":
    main()
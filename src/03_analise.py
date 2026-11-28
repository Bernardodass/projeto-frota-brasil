"""Roda as consultas da pasta sql/, salva os resultados em CSV e gera os gráficos."""
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

RAIZ = Path(__file__).resolve().parent.parent
SQL = RAIZ / "sql"
RESULTADOS = RAIZ / "resultados"
GRAFICOS = RAIZ / "graficos"

COR = "#2563eb"
COR_DESTAQUE = "#dc2626"
CINZA = "#9ca3af"
CORES_REGIAO = {"Norte": "#059669", "Nordeste": "#d97706", "Centro-Oeste": "#7c3aed",
                "Sudeste": "#2563eb", "Sul": "#db2777"}
FONTE = "Fonte: Senatran / Ministério dos Transportes, frota de outubro de 2026."

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False,
    "axes.spines.right": False, "axes.titleweight": "bold", "axes.titlesize": 13,
    "figure.dpi": 110, "savefig.bbox": "tight",
})


def consulta(con, nome):
    df = con.sql((SQL / f"{nome}.sql").read_text(encoding="utf-8")).df()
    df.to_csv(RESULTADOS / f"{nome}.csv", index=False, encoding="utf-8")
    return df


def rodape(fig):
    fig.text(0.01, -0.02, FONTE, fontsize=8, color="#6b7280")


def main() -> None:
    RESULTADOS.mkdir(exist_ok=True)
    GRAFICOS.mkdir(exist_ok=True)
    con = duckdb.connect(str(RAIZ / "frota.duckdb"), read_only=True)

    # 1) Crescimento em 12 meses por UF, colorido pela região
    cresc = consulta(con, "01_crescimento_por_uf").sort_values("cresc_total_pct")
    fig, ax = plt.subplots(figsize=(8, 7.5))
    ax.barh(cresc["uf"], cresc["cresc_total_pct"], color=cresc["regiao"].map(CORES_REGIAO))
    for y, v in enumerate(cresc["cresc_total_pct"]):
        ax.text(v + 0.08, y, f"{v:.1f}%".replace(".", ","), va="center", fontsize=8)
    ax.set_title("Crescimento da frota em 12 meses (out/2025 → out/2026)")
    ax.set_xlabel("Crescimento (%)")
    for reg, cor in CORES_REGIAO.items():
        ax.bar(0, 0, color=cor, label=reg)
    ax.legend(frameon=False, loc="lower right")
    rodape(fig)
    fig.savefig(GRAFICOS / "01_crescimento_por_uf.png")
    plt.close(fig)

    # 2) % da frota com 10 anos ou mais, por UF
    idade = consulta(con, "02_idade_por_uf").sort_values("pct_10_mais")
    fig, ax = plt.subplots(figsize=(8, 7.5))
    cores = [COR_DESTAQUE if uf == "SP" else COR for uf in idade["uf"]]
    ax.barh(idade["uf"], idade["pct_10_mais"], color=cores)
    for y, (v, m) in enumerate(zip(idade["pct_10_mais"], idade["idade_media"])):
        ax.text(v + 0.5, y, f"{v:.0f}%  (média {m:.1f} anos)".replace(".", ","), va="center", fontsize=8)
    ax.set_xlim(0, 100)
    ax.set_title("Parte da frota com 10 anos ou mais, por UF")
    ax.set_xlabel("% dos veículos")
    rodape(fig)
    fig.savefig(GRAFICOS / "02_frota_10_anos_por_uf.png")
    plt.close(fig)

    # 3) Faixas de idade no Brasil
    faixas = consulta(con, "03_faixas_de_idade_brasil")
    fig, ax = plt.subplots(figsize=(8, 4.2))
    cores = [CINZA, CINZA, COR, COR, COR]
    barras = ax.bar(faixas["faixa"], faixas["veiculos"] / 1e6, color=cores)
    for b, pct in zip(barras, faixas["pct"]):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.6, f"{pct:.1f}%".replace(".", ","),
                ha="center", fontsize=10, fontweight="bold")
    ax.set_ylabel("Milhões de veículos")
    ax.set_title("Idade da frota brasileira: 7 em cada 10 veículos têm 10 anos ou mais")
    rodape(fig)
    fig.savefig(GRAFICOS / "03_faixas_de_idade_brasil.png")
    plt.close(fig)

    # 4) Municípios grandes com a frota mais velha
    mun = consulta(con, "04_municipios_frota_mais_velha").head(15).iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 6.5))
    rotulos = (mun["municipio"].str.title()
               .str.replace(r"(Dos|Das|Do|Da|De)", lambda m: m.group(0).lower(), regex=True)
               .str.replace("D'Oeste", "d'Oeste") + " (" + mun["uf"] + ")")
    ax.barh(rotulos, mun["pct_10_mais"], color=COR)
    for y, (v, q) in enumerate(zip(mun["pct_10_mais"], mun["veiculos_10_mais"])):
        ax.text(v + 0.3, y, f"{v:.1f}%  ·  {q / 1000:.0f} mil veículos".replace(".", ","), va="center", fontsize=8)
    ax.set_xlim(70, 90)
    ax.set_title("Municípios com 100 mil+ veículos e frota mais velha")
    ax.set_xlabel("% da frota com 10 anos ou mais")
    rodape(fig)
    fig.savefig(GRAFICOS / "04_municipios_frota_mais_velha.png")
    plt.close(fig)

    # 5) Elétricos e híbridos por UF
    comb = consulta(con, "05_combustivel_por_uf").sort_values("eletrificados_pct")
    fig, ax = plt.subplots(figsize=(8, 7.5))
    ax.barh(comb["uf"], comb["eletrificados_pct"], color=COR)
    for y, (v, q) in enumerate(zip(comb["eletrificados_pct"], comb["eletrificados"])):
        ax.text(v + 0.03, y, f"{v:.2f}%  ({q / 1000:.1f} mil)".replace(".", ","), va="center", fontsize=8)
    ax.set_title("Elétricos e híbridos: participação na frota por UF")
    ax.set_xlabel("% dos veículos")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.1f}%".replace(".", ",")))
    rodape(fig)
    fig.savefig(GRAFICOS / "05_eletrificados_por_uf.png")
    plt.close(fig)

    consulta(con, "06_maiores_municipios_sp")
    con.close()
    print("Resultados em resultados/ e gráficos em graficos/")


if __name__ == "__main__":
    main()

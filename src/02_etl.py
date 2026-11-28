"""Limpa as planilhas da Senatran e grava tabelas prontas em Parquet e num banco DuckDB.

Saídas:
  dados/frota_uf_tipo.parquet          UF x tipo de veículo, out/2025 e out/2026
  dados/frota_municipio_tipo.parquet   município x tipo de veículo, out/2026
  dados/frota_ano_fabricacao.parquet   UF x município x ano de fabricação, out/2026
  dados/frota_combustivel.parquet      UF x município x combustível, out/2026
  dados/qualidade.csv                  registros descartados ou suspeitos
  frota.duckdb                         as mesmas tabelas, para rodar os SQL da pasta sql/
"""
from pathlib import Path
import unicodedata

import duckdb
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
BRUTOS = RAIZ / "dados_brutos"
SAIDA = RAIZ / "dados"
ANO_REF = 2026

UFS = {
    "ACRE": "AC", "ALAGOAS": "AL", "AMAPA": "AP", "AMAZONAS": "AM", "BAHIA": "BA",
    "CEARA": "CE", "DISTRITO FEDERAL": "DF", "ESPIRITO SANTO": "ES", "GOIAS": "GO",
    "MARANHAO": "MA", "MATO GROSSO": "MT", "MATO GROSSO DO SUL": "MS", "MINAS GERAIS": "MG",
    "PARA": "PA", "PARAIBA": "PB", "PARANA": "PR", "PERNAMBUCO": "PE", "PIAUI": "PI",
    "RIO DE JANEIRO": "RJ", "RIO GRANDE DO NORTE": "RN", "RIO GRANDE DO SUL": "RS",
    "RONDONIA": "RO", "RORAIMA": "RR", "SANTA CATARINA": "SC", "SAO PAULO": "SP",
    "SERGIPE": "SE", "TOCANTINS": "TO",
}
REGIAO = {
    "Norte": "AC AP AM PA RO RR TO", "Nordeste": "AL BA CE MA PB PE PI RN SE",
    "Centro-Oeste": "DF GO MT MS", "Sudeste": "ES MG RJ SP", "Sul": "PR RS SC",
}
UF_REGIAO = {uf: reg for reg, ufs in REGIAO.items() for uf in ufs.split()}


def normaliza(txt: str) -> str:
    """Tira acento, espaços nas pontas e põe em maiúsculas: 'Amapá ' -> 'AMAPA'."""
    sem_acento = unicodedata.normalize("NFKD", str(txt)).encode("ascii", "ignore").decode()
    return " ".join(sem_acento.upper().split())


def coluna_tipo(nome: str) -> str:
    return normaliza(nome).lower().replace(" ", "_").replace("-", "_")


def le_uf_tipo(arquivo: str, mes: str) -> pd.DataFrame:
    df = pd.read_excel(BRUTOS / arquivo, header=2)
    df = df.rename(columns={df.columns[0]: "local"})
    df["uf"] = df["local"].map(normaliza).map(UFS)
    df = df[df["uf"].notna()].drop(columns="local")  # fica só com as 27 UFs (sai Brasil e regiões)
    longo = df.melt(id_vars="uf", var_name="tipo", value_name="qtd")
    longo = longo[longo["tipo"] != "TOTAL"]
    longo["tipo"] = longo["tipo"].map(coluna_tipo)
    longo["mes_ref"] = mes
    longo["qtd"] = pd.to_numeric(longo["qtd"], errors="coerce").fillna(0).astype("int64")
    return longo


def main() -> None:
    SAIDA.mkdir(exist_ok=True)
    problemas = []

    # 1) UF x tipo, dois meses
    uf_tipo = pd.concat([
        le_uf_tipo("uf_tipo_2025_10.xlsx", "2025-10"),
        le_uf_tipo("uf_tipo_2026_10.xlsx", "2026-10"),
    ])
    uf_tipo["regiao"] = uf_tipo["uf"].map(UF_REGIAO)
    assert uf_tipo.groupby("mes_ref")["uf"].nunique().eq(27).all(), "faltou UF"

    # 2) município x tipo (a planilha repete o cabeçalho na linha 4 e tem uma fórmula na linha 2)
    mun = pd.read_excel(BRUTOS / "municipio_tipo_2026_10.xlsx", header=2, skiprows=[3])
    mun.columns = [coluna_tipo(c) for c in mun.columns]
    mun = mun.rename(columns={"municipio": "municipio"})
    mun["municipio"] = mun["municipio"].map(normaliza)
    mun_longo = mun.drop(columns="total").melt(id_vars=["uf", "municipio"], var_name="tipo", value_name="qtd")
    mun_longo["qtd"] = pd.to_numeric(mun_longo["qtd"], errors="coerce").fillna(0).astype("int64")

    # 3) ano de fabricação (682 mil linhas)
    fab = pd.read_excel(BRUTOS / "municipio_ano_fab_2026_10.xlsx", dtype=str)
    fab.columns = ["uf_nome", "municipio", "ano_modelo", "ano_fabricacao", "qtd"]
    fab["qtd"] = fab["qtd"].astype("int64")
    fab["uf"] = fab["uf_nome"].map(normaliza).map(UFS)
    fab["municipio"] = fab["municipio"].map(normaliza)
    fab["ano_fabricacao"] = pd.to_numeric(fab["ano_fabricacao"], errors="coerce")
    fab["ano_modelo"] = pd.to_numeric(fab["ano_modelo"], errors="coerce")

    sem_uf = fab["uf"].isna()
    problemas.append(("ano_fab", "UF não identificada / sem informação", int(fab.loc[sem_uf, "qtd"].sum())))
    sem_ano = ~sem_uf & fab["ano_fabricacao"].isna()
    problemas.append(("ano_fab", "ano de fabricação sem informação", int(fab.loc[sem_ano, "qtd"].sum())))
    modelo_impossivel = fab["ano_modelo"] > ANO_REF + 1
    problemas.append(("ano_fab", f"ano-modelo depois de {ANO_REF + 1} (ex.: 2995)", int(fab.loc[modelo_impossivel, "qtd"].sum())))
    fab_ok = fab[~sem_uf & ~sem_ano].copy()
    fab_ok["ano_fabricacao"] = fab_ok["ano_fabricacao"].astype("int64")
    fab_ok["idade"] = ANO_REF - fab_ok["ano_fabricacao"]
    fab_ok = fab_ok[["uf", "municipio", "ano_fabricacao", "idade", "qtd"]]

    # 4) combustível
    comb = pd.read_excel(BRUTOS / "municipio_combustivel_2026_10.xlsx", dtype=str)
    comb.columns = ["uf_nome", "municipio", "combustivel", "qtd"]
    comb["qtd"] = comb["qtd"].astype("int64")
    comb["uf"] = comb["uf_nome"].map(normaliza).map(UFS)
    problemas.append(("combustivel", "UF não identificada / sem informação", int(comb.loc[comb["uf"].isna(), "qtd"].sum())))
    comb = comb[comb["uf"].notna()]
    comb["municipio"] = comb["municipio"].map(normaliza)
    comb["grupo"] = comb["combustivel"].map(grupo_combustivel)
    comb = comb[["uf", "municipio", "combustivel", "grupo", "qtd"]]

    # Conferência entre arquivos do mesmo mês: os totais não batem, e isso vai para o relatório
    total_uf_tipo = int(uf_tipo.loc[uf_tipo["mes_ref"] == "2026-10", "qtd"].sum())
    total_mun = int(mun_longo["qtd"].sum())
    total_fab = int(fab["qtd"].sum())
    total_comb_bruto = int(pd.read_excel(BRUTOS / "municipio_combustivel_2026_10.xlsx", usecols=[3]).iloc[:, 0].sum())
    problemas += [
        ("conferencia", "total do arquivo UF x tipo (só veículos com placa)", total_uf_tipo),
        ("conferencia", "total do arquivo município x tipo", total_mun),
        ("conferencia", "total do arquivo ano de fabricação", total_fab),
        ("conferencia", "total do arquivo combustível", total_comb_bruto),
    ]
    pd.DataFrame(problemas, columns=["origem", "verificacao", "veiculos"]).to_csv(
        SAIDA / "qualidade.csv", index=False, encoding="utf-8")

    tabelas = {
        "frota_uf_tipo": uf_tipo,
        "frota_municipio_tipo": mun_longo,
        "frota_ano_fabricacao": fab_ok,
        "frota_combustivel": comb,
    }
    con = duckdb.connect(str(RAIZ / "frota.duckdb"))
    for nome, df in tabelas.items():
        df.to_parquet(SAIDA / f"{nome}.parquet", index=False)
        con.execute(f"CREATE OR REPLACE TABLE {nome} AS SELECT * FROM df")
        print(f"{nome}: {len(df):,} linhas, {int(df['qtd'].sum()):,} veículos")
    con.close()


def grupo_combustivel(c: str) -> str:
    c = normaliza(c)
    if "HIBRIDO" in c or ("ELETRICO" in c and ("GASOL" in c or "ALCOOL" in c or "ETANOL" in c or "DIESEL" in c)):
        return "Híbrido"
    if "ELETRICO" in c:
        return "Elétrico"
    if c == "ALCOOL/GASOLINA" or c == "GASOLINA/ALCOOL" or "FLEX" in c:
        return "Flex"
    if "DIESEL" in c:
        return "Diesel"
    if "GAS NATURAL" in c or "GAS METANO" in c or "GAS/NATURAL" in c:
        return "GNV"
    if c.startswith("GASOLINA"):
        return "Gasolina"
    if c.startswith("ALCOOL"):
        return "Álcool"
    return "Outros / sem informação"


if __name__ == "__main__":
    main()

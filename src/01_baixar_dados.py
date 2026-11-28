"""Baixa as planilhas oficiais de frota da Senatran (Ministério dos Transportes)."""
from pathlib import Path
import urllib.request

BASE = "https://www.gov.br/transportes/pt-br/assuntos/transito/conteudo-Senatran/"
ARQUIVOS = {
    # outubro/2026
    "uf_tipo_2026_10.xlsx": "frota-de-veiculos-2026-2/frota_por_uf_e_tipo_de_veiculo_outubro_2026.xlsx",
    "municipio_tipo_2026_10.xlsx": "frota-de-veiculos-2026-2/frota_por_municipio_e_tipo_outubro_2026.xlsx",
    "municipio_ano_fab_2026_10.xlsx": "frota-de-veiculos-2026-2/f_frota_por_uf_municipio_ano_fab_mod_outubro_2026.xlsx",
    "municipio_combustivel_2026_10.xlsx": "frota-de-veiculos-2026-2/d_frota_por_uf_municipio_combustivel_outubro_2026.xlsx",
    # outubro/2025, para comparar 12 meses
    "uf_tipo_2025_10.xlsx": "FrotaporUFeTipodeveiculoOUTUBRO2025.xlsx",
}

def main() -> None:
    destino = Path(__file__).resolve().parent.parent / "dados_brutos"
    destino.mkdir(exist_ok=True)
    for nome, caminho in ARQUIVOS.items():
        alvo = destino / nome
        if alvo.exists():
            print(f"já existe: {nome}")
            continue
        req = urllib.request.Request(BASE + caminho + "/@@download/file", headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=300) as r:
            alvo.write_bytes(r.read())
        print(f"baixado: {nome} ({alvo.stat().st_size:,} bytes)")

if __name__ == "__main__":
    main()

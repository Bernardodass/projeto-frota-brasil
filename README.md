# Frota de veículos do Brasil: onde está a demanda por peças de reposição

Análise da frota registrada no Brasil em **outubro de 2026**, com os dados abertos da Senatran (Ministério dos Transportes): 133 milhões de veículos, 5.570 municípios e 682 mil linhas só na base de ano de fabricação.

A pergunta que guiou o projeto vem do meu trabalho como analista de dados numa importadora de peças automotivas: **onde estão os veículos que mais precisam de manutenção, e como a frota está mudando?** Depois dos 10 anos o veículo costuma sair da garantia e da rede de concessionárias, e a manutenção passa a usar peças do mercado de reposição.

**Ferramentas:** Python (pandas), SQL (DuckDB), Parquet e matplotlib.

## Principais resultados

**1. 7 em cada 10 veículos têm 10 anos ou mais, e 34% têm 20 anos ou mais.**

![Idade da frota](graficos/03_faixas_de_idade_brasil.png)

**2. A frota mais velha está no Sul e no Sudeste.** No RS, 78,7% dos veículos têm 10 anos ou mais (idade média de 20,6 anos). SP vem logo atrás, com 74,3% e 36 milhões de veículos, a maior frota do país em números absolutos. No Norte, a frota é bem mais nova (AP, PA e MA com média abaixo de 13 anos).

![Frota com 10 anos ou mais por UF](graficos/02_frota_10_anos_por_uf.png)

**3. Quem mais cresce é o Norte e o Nordeste, puxados pelas motos.** Em 12 meses, a frota cresceu 8,2% no Amapá e 7,5% no Pará, contra 3,1% em SP e 2,5% no RS. Nos estados que mais crescem, as motos crescem mais rápido que os carros. No Maranhão, no Pará e no Piauí, as motos já são mais da metade da frota.

![Crescimento por UF](graficos/01_crescimento_por_uf.png)

**4. Municípios grandes com frota muito velha.** Entre as cidades com mais de 100 mil veículos, Nova Friburgo (RJ), Campos dos Goytacazes (RJ) e cidades da Grande Porto Alegre e da Grande SP (Mauá, Itaquaquecetuba, Carapicuíba, Suzano) têm de 78% a 83% da frota com 10 anos ou mais.

![Municípios com frota mais velha](graficos/04_municipios_frota_mais_velha.png)

**5. Elétricos e híbridos ainda são cerca de 1% da frota.** O DF lidera, com 3,85%. SP tem o maior número absoluto, com 384 mil veículos eletrificados.

![Eletrificados por UF](graficos/05_eletrificados_por_uf.png)

**O que isso sugere para quem vende peças de reposição:** a base de clientes está concentrada no Sul e no Sudeste, onde a frota é grande e velha. O crescimento está no Norte e no Nordeste, mas ali a frota é nova e com muitas motos, ou seja, a demanda por peças de carro deve vir depois e a de peças de moto já existe.

## Qualidade dos dados

Antes de analisar, conferi os totais entre os arquivos do mesmo mês (`dados/qualidade.csv`):

| Verificação | Veículos |
|---|---:|
| Total do arquivo UF x tipo (só veículos com placa) | 133.826.988 |
| Total do arquivo ano de fabricação | 136.419.999 |
| Registros sem UF identificada ("Sem Informação", "Não Identificado") | 2.755.382 |
| Registros sem ano de fabricação | 565.132 |
| Ano-modelo impossível (ex.: 2995) | 5 |

Os arquivos por ano e por combustível têm cerca de 2,6 milhões de veículos a mais que o arquivo por tipo. A diferença é quase toda de registros sem UF. Tirando esses registros, os totais ficam a menos de 0,2% um do outro. Esses registros e os sem ano foram tirados das análises de idade.

**Limitação:** a base da Senatran é a frota **registrada**, não a que circula. Veículos que saíram de circulação sem baixa continuam contando, o que puxa a idade média para cima. Por isso a comparação entre UFs e municípios é mais confiável do que os números absolutos de idade.

## Como rodar

```bash
python -m venv .venv
.venv/Scripts/activate        # no Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt

python src/01_baixar_dados.py  # baixa as 5 planilhas da Senatran (cerca de 20 MB)
python src/02_etl.py           # limpa, padroniza e grava Parquet + frota.duckdb
python src/03_analise.py       # roda os SQL, salva os CSVs e os gráficos
```

Os dados limpos (`dados/*.parquet`) já estão no repositório. Para só explorar com SQL:

```python
import duckdb
duckdb.sql("SELECT uf, SUM(qtd) FROM 'dados/frota_ano_fabricacao.parquet' GROUP BY uf").show()
```

## Estrutura

```
src/01_baixar_dados.py   download das planilhas oficiais
src/02_etl.py            limpeza: cabeçalhos, nomes de UF, anos inválidos, formato longo
sql/                     uma consulta por pergunta (CTEs, window functions, FILTER, pivot)
dados/                   tabelas limpas em Parquet + relatório de qualidade
resultados/              saída de cada consulta em CSV
graficos/                gráficos usados neste README
```

## Fonte

Senatran, Ministério dos Transportes. [Frota de Veículos 2026](https://www.gov.br/transportes/pt-br/assuntos/transito/conteudo-Senatran/frota-de-veiculos-2026) e [Frota de Veículos 2025](https://www.gov.br/transportes/pt-br/assuntos/transito/conteudo-Senatran/frota-de-veiculos-2025).

---
Bernardo Dassan · [LinkedIn](https://linkedin.com/in/bernardodass) · [GitHub](https://github.com/Bernardodass)

# SAH 2.2 (Melhorias V2.2) – Deploy no Streamlit Cloud

Pasta para publicar o **Sistema de Análise (Melhorias V2.2)** no [Streamlit Cloud](https://share.streamlit.io).

## Arquivos

| Arquivo | Descrição |
|--------|------------|
| `melhorias_v2_2_streamlit.py` | App principal (defina como **Main file path** no Cloud) |
| `sistema_analise_completa.py` | Análise de precipitação, solar e Hurst |
| `modulo_deteccao_falhas.py` | Detecção de falhas em séries meteorológicas |

## Deploy

1. Crie um repositório no GitHub e envie o **conteúdo** desta pasta (arquivos na raiz do repo).
2. No [share.streamlit.io](https://share.streamlit.io): **New app** → repositório → **Main file path:** `melhorias_v2_2_streamlit.py`.
3. Use Python 3.9 ou superior.

## Observação

O `sistema_analise_completa.py` usa caminhos locais configuráveis. No Cloud, use **upload de arquivos** pela interface ou variáveis de ambiente para apontar para dados (quando disponível no app).

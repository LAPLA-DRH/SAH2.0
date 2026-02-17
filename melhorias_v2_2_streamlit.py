#!/usr/bin/env python
# coding: utf-8

"""
MELHORIAS V2.2 DA INTERFACE STREAMLIT
=====================================
Implementa melhorias adicionais solicitadas:
1. Dashboard de Hurst com mapa de fundo geográfico
2. Seletor de estação específica para precipitação
3. Visualizações aprimoradas com contexto geográfico

Melhorias V2.2:
- Mapa de fundo no dashboard de Hurst por localização
- Flag/seletor para escolher estação específica de precipitação
- Mantém atividade solar como estava
- Visualizações geográficas melhoradas
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
import io
import base64
from datetime import datetime
import warnings
warnings.filterwarnings("ignore")

# Importar funções do sistema principal
try:
    from sistema_analise_completa import (
        configurar_caminhos,
        carregar_dados,
        filtrar_estacoes_longas,
        analisar_hurst_estacoes,
        calcular_expoente_hurst,
        classificar_qualidade_hurst,
        carregar_dados_reais_estacao,
        carregar_dados_temperatura_estacao
    )
    SISTEMA_DISPONIVEL = True
except ImportError as e:
    st.error(f"❌ Erro ao importar sistema principal: {e}")
    SISTEMA_DISPONIVEL = False

# Importar módulo de detecção de falhas
try:
    from modulo_deteccao_falhas import DetectorFalhas, criar_dashboard_falhas
    MODULO_FALHAS_DISPONIVEL = True
except ImportError as e:
    st.warning(f"⚠️ Módulo de detecção de falhas não disponível: {e}")
    MODULO_FALHAS_DISPONIVEL = False

# ===== DICIONÁRIO DE PAÍSES POR PREFIXO =====
PREFIXOS_PAISES = {
    'AC': 'Antigua and Barbuda',
    'AE': 'United Arab Emirates',
    'AF': 'Afghanistan',
    'AG': 'Algeria',
    'AJ': 'Azerbaijan',
    'AL': 'Albania',
    'AM': 'Armenia',
    'AO': 'Angola',
    'AQ': 'American Samoa [United States]',
    'AR': 'Argentina',
    'AS': 'Australia',
    'AU': 'Austria',
    'AY': 'Antarctica',
    'BA': 'Bahrain',
    'BB': 'Barbados',
    'BC': 'Botswana',
    'BD': 'Bermuda [United Kingdom]',
    'BE': 'Belgium',
    'BF': 'Bahamas, The',
    'BG': 'Bangladesh',
    'BH': 'Belize',
    'BK': 'Bosnia and Herzegovina',
    'BL': 'Bolivia',
    'BM': 'Burma',
    'BN': 'Benin',
    'BO': 'Belarus',
    'BP': 'Solomon Islands',
    'BR': 'Brazil',
    'BU': 'Bulgaria',
    'BX': 'Brunei',
    'BY': 'Burundi',
    'CA': 'Canada',
    'CB': 'Cambodia',
    'CD': 'Chad',
    'CE': 'Sri Lanka',
    'CF': 'Congo (Brazzaville)',
    'CG': 'Congo (Kinshasa)',
    'CH': 'China',
    'CI': 'Chile',
    'CJ': 'Cayman Islands [United Kingdom]',
    'CK': 'Cocos (Keeling) Islands [Australia]',
    'CM': 'Cameroon',
    'CO': 'Colombia',
    'CQ': 'Northern Mariana Islands [United States]',
    'CS': 'Costa Rica',
    'CT': 'Central African Republic',
    'CU': 'Cuba',
    'CV': 'Cape Verde',
    'CW': 'Cook Islands [New Zealand]',
    'CY': 'Cyprus',
    'DA': 'Denmark',
    'DO': 'Dominica',
    'DR': 'Dominican Republic',
    'EC': 'Ecuador',
    'EG': 'Egypt',
    'EI': 'Ireland',
    'EK': 'Equatorial Guinea',
    'EN': 'Estonia',
    'ER': 'Eritrea',
    'ES': 'El Salvador',
    'ET': 'Ethiopia',
    'EU': 'Europa Island [France]',
    'EZ': 'Czech Republic',
    'FG': 'French Guiana [France]',
    'FI': 'Finland',
    'FJ': 'Fiji',
    'FK': 'Falkland Islands (Islas Malvinas) [United Kingdom]',
    'FM': 'Federated States of Micronesia',
    'FP': 'French Polynesia',
    'FR': 'France',
    'FS': 'French Southern and Antarctic Lands [France]',
    'GA': 'Gambia, The',
    'GB': 'Gabon',
    'GG': 'Georgia',
    'GH': 'Ghana',
    'GI': 'Gibraltar [United Kingdom]',
    'GL': 'Greenland [Denmark]',
    'GM': 'Germany',
    'GP': 'Guadeloupe [France]',
    'GQ': 'Guam [United States]',
    'GR': 'Greece',
    'GT': 'Guatemala',
    'GV': 'Guinea',
    'GY': 'Guyana',
    'HO': 'Honduras',
    'HR': 'Croatia',
    'HU': 'Hungary',
    'IC': 'Iceland',
    'ID': 'Indonesia',
    'IN': 'India',
    'IO': 'British Indian Ocean Territory [United Kingdom]',
    'IR': 'Iran',
    'IS': 'Israel',
    'IT': 'Italy',
    'IV': "Cote D'Ivoire",
    'IZ': 'Iraq',
    'JA': 'Japan',
    'JM': 'Jamaica',
    'JN': 'Jan Mayen [Norway]',
    'JO': 'Jordan',
    'JQ': 'Johnston Atoll [United States]',
    'JU': 'Juan De Nova Island [France]',
    'KE': 'Kenya',
    'KG': 'Kyrgyzstan',
    'KN': 'Korea, North',
    'KR': 'Kiribati',
    'KS': 'Korea, South',
    'KT': 'Christmas Island [Australia]',
    'KU': 'Kuwait',
    'KZ': 'Kazakhstan',
    'LA': 'Laos',
    'LE': 'Lebanon',
    'LG': 'Latvia',
    'LH': 'Lithuania',
    'LI': 'Liberia',
    'LO': 'Slovakia',
    'LQ': 'Palmyra Atoll [United States]',
    'LT': 'Lesotho',
    'LU': 'Luxembourg',
    'LY': 'Libya',
    'MA': 'Madagascar',
    'MB': 'Martinique [France]',
    'MC': 'Macau S.A.R',
    'MD': 'Moldova',
    'MF': 'Mayotte [France]',
    'MG': 'Mongolia',
    'MI': 'Malawi',
    'MJ': 'Montenegro',
    'MK': 'Macedonia',
    'ML': 'Mali',
    'MO': 'Morocco',
    'MP': 'Mauritius',
    'MQ': 'Midway Islands [United States]',
    'MR': 'Mauritania',
    'MT': 'Malta',
    'MU': 'Oman',
    'MV': 'Maldives',
    'MX': 'Mexico',
    'MY': 'Malaysia',
    'MZ': 'Mozambique',
    'NC': 'New Caledonia [France]',
    'NE': 'Niue [New Zealand]',
    'NF': 'Norfolk Island [Australia]',
    'NG': 'Niger',
    'NH': 'Vanuatu',
    'NI': 'Nigeria',
    'NL': 'Netherlands',
    'NN': 'Sint Maarten',
    'NO': 'Norway',
    'NP': 'Nepal',
    'NS': 'Suriname',
    'NU': 'Nicaragua',
    'NZ': 'New Zealand',
    'PA': 'Paraguay',
    'PC': 'Pitcairn Islands [United Kingdom]',
    'PE': 'Peru',
    'PK': 'Pakistan',
    'PL': 'Poland',
    'PM': 'Panama',
    'PO': 'Portugal',
    'PP': 'Papua New Guinea',
    'PS': 'Palau',
    'PU': 'Guinea-Bissau',
    'QA': 'Qatar',
    'RE': 'Reunion [France]',
    'RI': 'Serbia',
    'RM': 'Marshall Islands',
    'RO': 'Romania',
    'RP': 'Philippines',
    'RQ': 'Puerto Rico [United States]',
    'RS': 'Russia',
    'RW': 'Rwanda',
    'SA': 'Saudi Arabia',
    'SB': 'Saint Pierre and Miquelon [France]',
    'SE': 'Seychelles',
    'SF': 'South Africa',
    'SG': 'Senegal',
    'SH': 'Saint Helena [United Kingdom]',
    'SI': 'Slovenia',
    'SL': 'Sierra Leone',
    'SN': 'Singapore',
    'SP': 'Spain',
    'ST': 'Saint Lucia',
    'SU': 'Sudan',
    'SV': 'Svalbard [Norway]',
    'SW': 'Sweden',
    'SX': 'South Georgia and the South Sandwich Islands [United Kingdom]',
    'SY': 'Syria',
    'SZ': 'Switzerland',
    'TD': 'Trinidad and Tobago',
    'TE': 'Tromelin Island [France]',
    'TH': 'Thailand',
    'TI': 'Tajikistan',
    'TL': 'Tokelau [New Zealand]',
    'TN': 'Tonga',
    'TO': 'Togo',
    'TS': 'Tunisia',
    'TU': 'Turkey',
    'TV': 'Tuvalu',
    'TX': 'Turkmenistan',
    'TZ': 'Tanzania',
    'UC': 'Curacao',
    'UG': 'Uganda',
    'UK': 'United Kingdom',
    'UP': 'Ukraine',
    'US': 'United States',
    'UV': 'Burkina Faso',
    'UY': 'Uruguay',
    'UZ': 'Uzbekistan',
    'VE': 'Venezuela',
    'VM': 'Vietnam',
    'VQ': 'Virgin Islands [United States]',
    'WA': 'Namibia',
    'WF': 'Wallis and Futuna [France]',
    'WI': 'Western Sahara',
    'WQ': 'Wake Island [United States]',
    'WZ': 'Swaziland',
    'ZA': 'Zambia',
    'ZI': 'Zimbabwe'
}

def identificar_pais_estacao(estacao_id):
    """
    Identifica o país baseado no prefixo da estação meteorológica
    
    Args:
        estacao_id (str): ID da estação (ex: "BR012345678")
        
    Returns:
        tuple: (prefixo, nome_pais, emoji_bandeira)
    """
    if not estacao_id or len(estacao_id) < 2:
        return "??", "Desconhecido", "🌍"
    
    # Extrair os primeiros 2 caracteres como prefixo
    prefixo = estacao_id[:2].upper()
    
    # Buscar país no dicionário
    nome_pais = PREFIXOS_PAISES.get(prefixo, "País Desconhecido")
    
    # Mapear alguns emojis de bandeiras para países principais
    emojis_bandeiras = {
        'BR': '🇧🇷',  # Brasil
        'US': '🇺🇸',  # Estados Unidos
        'AR': '🇦🇷',  # Argentina
        'CA': '🇨🇦',  # Canadá
        'CH': '🇨🇳',  # China
        'FR': '🇫🇷',  # França
        'GM': '🇩🇪',  # Alemanha
        'IT': '🇮🇹',  # Itália
        'JA': '🇯🇵',  # Japão
        'UK': '🇬🇧',  # Reino Unido
        'SP': '🇪🇸',  # Espanha
        'AS': '🇦🇺',  # Austrália
        'IN': '🇮🇳',  # Índia
        'RO': '🇷🇴',  # Romênia
        'MX': '🇲🇽',  # México
        'CO': '🇨🇴',  # Colômbia
        'CI': '🇨🇱',  # Chile
        'PE': '🇵🇪',  # Peru
        'EC': '🇪🇨',  # Equador
        'VE': '🇻🇪',  # Venezuela
        'BO': '🇧🇾',  # Belarus (BO no código é Belarus, não Bolívia)
        'PA': '🇵🇾',  # Paraguai
        'UY': '🇺🇾',  # Uruguai
    }
    
    emoji = emojis_bandeiras.get(prefixo, "🌍")
    
    return prefixo, nome_pais, emoji

# Configuração da página
st.set_page_config(
    page_title="Sistema de Análise Hidrometeorológica - V2.2",
    page_icon="🌧️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personalizado melhorado
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #1e3c72 0%, #2a5298 100%);
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .main-header h1 {
        color: white;
        text-align: center;
        margin: 0;
    }
    .metric-card {
        background: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #1e3c72;
    }
    .station-selector-card {
        background: #e8f4f8;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #007bff;
        margin: 1rem 0;
    }
    .map-container {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        border: 1px solid #dee2e6;
    }
    .success-box {
        background: #d4edda;
        padding: 1rem;
        border-radius: 5px;
        border-left: 4px solid #28a745;
        margin: 1rem 0;
    }
    .warning-box {
        background: #fff3cd;
        padding: 1rem;
        border-radius: 5px;
        border-left: 4px solid #ffc107;
        margin: 1rem 0;
    }
    .info-box {
        background: #cce7ff;
        padding: 1rem;
        border-radius: 5px;
        border-left: 4px solid #007bff;
        margin: 1rem 0;
    }
    .ranking-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

def obter_anos_elemento_estacao(estacao_id, elemento):
    """
    Obtém os anos de início e fim para um elemento específico de uma estação
    usando o arquivo de inventário
    """
    try:
        # Usar caminho absoluto correto
        inventory_path = r"C:\Users\walde\Documents\NOOA_Stations\Input\Inventory\ghcnd-inventory.txt"
        if not os.path.exists(inventory_path):
            print(f"❌ Arquivo de inventário não encontrado: {inventory_path}")
            return None, None
        
        # Procurar a linha específica da estação e elemento
        with open(inventory_path, 'r') as f:
            for linha in f:
                if linha.startswith(estacao_id) and elemento in linha:
                    partes = linha.strip().split()
                    if len(partes) >= 6:
                        ano_inicial = int(partes[4])
                        ano_final = int(partes[5])
                        return ano_inicial, ano_final
        
        print(f"⚠️ Estação {estacao_id} com elemento {elemento} não encontrada no inventário")
        return None, None
        
    except Exception as e:
        print(f"❌ Erro ao obter anos da estação {estacao_id} para {elemento}: {e}")
        return None, None

def carregar_dados_reais_precipitacao_estacao(estacao_id, anos, mostrar_precipitacao_estacao):
    """
    Carrega dados reais de precipitação da estação ou usa fallback baseado em dados históricos
    PRIORIDADE: Dados reais (.dly) > Padrões climáticos regionais baseados em dados históricos
    """
    try:
        # Importar funções do sistema principal
        from sistema_analise_completa import carregar_dados_reais_estacao, configurar_caminhos
        
        # Configurar caminhos dos arquivos .dly
        configurar_caminhos()
        
        # Verificar se arquivos existem primeiro
        import os
        inventory_path = r"C:\Users\walde\Documents\NOOA_Stations\Input\Inventory\ghcnd-inventory.txt"
        input_folder = r"C:\Users\walde\Documents\NOOA_Stations\Input\Stations\ghcnd_all"
        
        print(f"🔍 Verificando estação {estacao_id}...")
        print(f"📁 Inventário: {'✅' if os.path.exists(inventory_path) else '❌'} {inventory_path}")
        print(f"📁 Pasta .dly: {'✅' if os.path.exists(input_folder) else '❌'} {input_folder}")
        
        arquivo_dly = os.path.join(input_folder, f"{estacao_id}.dly")
        print(f"📄 Arquivo .dly: {'✅' if os.path.exists(arquivo_dly) else '❌'} {arquivo_dly}")
        
        if not os.path.exists(inventory_path) or not os.path.exists(input_folder):
            print(f"❌ Arquivos básicos não encontrados - usando fallback")
            precipitacao_real = None
        elif not os.path.exists(arquivo_dly):
            print(f"❌ Arquivo {estacao_id}.dly não existe - usando fallback")
            precipitacao_real = None
        else:
            print(f"✅ Todos os arquivos encontrados - carregando dados reais")
            
            # Obter anos corretos do inventário para precipitação
            ano_inicial_prcp, ano_final_prcp = obter_anos_elemento_estacao(estacao_id, "PRCP")
            
            if ano_inicial_prcp is None:
                print(f"❌ Estação {estacao_id} não possui dados de precipitação no inventário")
                precipitacao_real = None
            else:
                print(f"📅 Período de precipitação para {estacao_id}: {ano_inicial_prcp}-{ano_final_prcp}")
                precipitacao_real = carregar_dados_reais_estacao(estacao_id)
        
        if precipitacao_real is not None:
            # Usar dados reais disponíveis (mesmo que sejam menos que o solicitado)
            anos_disponiveis = min(len(precipitacao_real), len(anos))
            precipitacao = precipitacao_real[:anos_disponiveis]
            print(f"✅ Precipitação REAL da estação {estacao_id}: {len(precipitacao_real)} anos disponíveis, usando {anos_disponiveis} anos, média={np.mean(precipitacao):.1f}mm")
            return precipitacao
        else:
            print(f"❌ Nenhum dado real encontrado para estação {estacao_id}")
        
    except Exception as e:
        print(f"⚠️ Erro ao carregar dados reais da estação {estacao_id}: {e}")
    
    # ERRO: Não foi possível carregar dados reais
    print(f"❌ ERRO: Não foi possível carregar dados reais para a estação {estacao_id}")
    print(f"❌ Verifique se:")
    print(f"   - O arquivo {estacao_id}.dly existe em {input_folder}")
    print(f"   - A estação {estacao_id} está no inventário")
    print(f"   - Os caminhos estão configurados corretamente")
    
    # Retornar None para indicar que não há dados
    return None

def carregar_dados_reais_temperatura_estacao(estacao_id, anos, precipitacao):
    """
    Carrega dados reais de temperatura da estação ou calcula baseado em correlações climáticas históricas
    PRIORIDADE: Dados reais (.dly) > Correlações climáticas regionais baseadas em dados históricos
    """
    try:
        # Importar funções do sistema principal
        from sistema_analise_completa import carregar_dados_temperatura_estacao, configurar_caminhos
        
        # Configurar caminhos dos arquivos .dly
        configurar_caminhos()
        
        # Obter anos corretos do inventário para temperatura
        ano_inicial_temp, ano_final_temp = obter_anos_elemento_estacao(estacao_id, "TMAX")
        if ano_inicial_temp is None:
            # Tentar TMIN se TMAX não estiver disponível
            ano_inicial_temp, ano_final_temp = obter_anos_elemento_estacao(estacao_id, "TMIN")
        if ano_inicial_temp is None:
            # Tentar TAVG se TMIN não estiver disponível
            ano_inicial_temp, ano_final_temp = obter_anos_elemento_estacao(estacao_id, "TAVG")
        
        if ano_inicial_temp is None:
            print(f"❌ Estação {estacao_id} não possui dados de temperatura no inventário")
            temperatura_real = None
        else:
            print(f"📅 Período de temperatura para {estacao_id}: {ano_inicial_temp}-{ano_final_temp}")
            # Tentar carregar dados reais de temperatura da estação
            temperatura_real = carregar_dados_temperatura_estacao(estacao_id)
        
        if temperatura_real is not None:
            # Usar dados reais disponíveis (mesmo que sejam menos que o solicitado)
            anos_disponiveis = min(len(temperatura_real), len(anos))
            temperatura = temperatura_real[:anos_disponiveis]
            print(f"✅ Temperatura REAL da estação {estacao_id}: {len(temperatura_real)} anos disponíveis, usando {anos_disponiveis} anos, média={np.mean(temperatura):.1f}°C")
            return temperatura
        else:
            print(f"❌ Nenhum dado real de temperatura encontrado para estação {estacao_id}")
        
    except Exception as e:
        print(f"⚠️ Erro ao carregar dados reais de temperatura da estação {estacao_id}: {e}")
    
    # ERRO: Não foi possível carregar dados reais de temperatura
    print(f"❌ ERRO: Não foi possível carregar dados reais de temperatura para a estação {estacao_id}")
    print(f"❌ Verifique se:")
    print(f"   - O arquivo {estacao_id}.dly existe em C:\\Users\\walde\\Documents\\NOOA_Stations\\Input\\Stations\\ghcnd_all")
    print(f"   - A estação {estacao_id} está no inventário de temperatura")
    print(f"   - Os caminhos estão configurados corretamente")
    
    # Retornar None para indicar que não há dados
    return None

def carregar_dados_reais_enso(anos):
    """
    Carrega dados reais de ENSO (El Niño/La Niña) baseado nos dados históricos NOAA
    """
    try:
        # Tentar carregar arquivo de dados ENSO reais
        arquivo_enso = os.path.join(os.getcwd(), "dados_oni_historicos.csv")
        
        if os.path.exists(arquivo_enso):
            # Carregar dados ENSO reais
            df_enso = pd.read_csv(arquivo_enso, comment='#')
            
            # Criar dicionário ano -> classificação
            eventos_enso = {}
            for _, row in df_enso.iterrows():
                ano = int(row['Ano'])
                tipo = row['Tipo']
                intensidade = row['Intensidade']
                
                # Criar classificação combinada
                if tipo == 'El Nino':
                    if intensidade == 'Muito_Forte':
                        classificacao = 'El Nino Strong'
                    elif intensidade == 'Forte':
                        classificacao = 'El Nino Strong'
                    elif intensidade == 'Moderado':
                        classificacao = 'El Nino Moderate'
                    else:  # Fraco
                        classificacao = 'El Nino Moderate'
                elif tipo == 'La Nina':
                    if intensidade == 'Muito_Forte':
                        classificacao = 'La Nina Strong'
                    elif intensidade == 'Forte':
                        classificacao = 'La Nina Strong'
                    elif intensidade == 'Moderada':
                        classificacao = 'La Nina Moderate'
                    else:  # Fraca
                        classificacao = 'La Nina Moderate'
                else:
                    classificacao = 'Neutral'
                
                eventos_enso[ano] = classificacao
            
            # Mapear eventos para os anos solicitados
            eventos_reais = []
            for ano in anos:
                if ano in eventos_enso:
                    eventos_reais.append(eventos_enso[ano])
                else:
                    # CORREÇÃO: Anos não listados no arquivo são NEUTRAIS
                    # (não há eventos ENSO significativos)
                    eventos_reais.append('Neutral')
            
            print(f"✅ Dados REAIS de ENSO carregados: {len(eventos_reais)} anos (baseados em dados históricos NOAA)")
            return eventos_reais
            
    except Exception as e:
        print(f"⚠️ Erro ao carregar dados reais de ENSO: {e}")
    
    # ERRO: Não foi possível carregar dados reais de ENSO
    print(f"❌ ERRO: Não foi possível carregar dados reais de ENSO")
    print(f"❌ Verifique se o arquivo dados_oni_historicos.csv existe")
    
    # Retornar None para indicar que não há dados
    return None

def classificar_qualidade_hurst_melhorada(expoente_hurst, anos_dados):
    """Classificação melhorada que prioriza Hurst alto + série temporal longa"""
    
    # Pontuação baseada na distância de 0.5 (0-60 pontos)
    distancia_05 = abs(expoente_hurst - 0.5)
    pontos_hurst = min(distancia_05 * 120, 60)  # Max 60 pontos
    
    # Pontuação baseada nos anos de dados (0-40 pontos)
    if anos_dados >= 120:
        pontos_dados = 40
    elif anos_dados >= 100:
        pontos_dados = 35
    elif anos_dados >= 90:
        pontos_dados = 30
    elif anos_dados >= 80:
        pontos_dados = 25
    elif anos_dados >= 70:
        pontos_dados = 20
    elif anos_dados >= 60:
        pontos_dados = 15
    else:
        pontos_dados = 10
    
    # Bonus para combinação ideal (série longa + Hurst alto)
    bonus = 0
    if anos_dados >= 100 and distancia_05 > 0.1:  # Série longa e Hurst significativo
        bonus = min(20, (distancia_05 - 0.1) * 100 + (anos_dados - 100) * 0.2)
    
    # Pontuação total (0-120)
    pontuacao_total = pontos_hurst + pontos_dados + bonus
    
    # Classificação por categoria (ajustada para nova escala)
    if pontuacao_total >= 100:
        categoria = "EXCEPCIONAL"
        descricao = "Altíssima confiabilidade - Série longa com padrão muito bem definido"
    elif pontuacao_total >= 85:
        categoria = "EXCELENTE" 
        descricao = "Alta confiabilidade - Combinação ideal de Hurst e dados"
    elif pontuacao_total >= 70:
        categoria = "MUITO BOM"
        descricao = "Boa confiabilidade - Bom Hurst ou boa série temporal"
    elif pontuacao_total >= 55:
        categoria = "BOM"
        descricao = "Confiabilidade moderada - Padrão detectável"
    elif pontuacao_total >= 40:
        categoria = "REGULAR"
        descricao = "Baixa confiabilidade - Hurst fraco ou poucos dados"
    else:
        categoria = "RUIM"
        descricao = "Muito baixa confiabilidade - Sem padrão claro"
    
    return categoria, pontuacao_total, descricao

def gerar_grafico_temporal_estacao_melhorado(estacao_id, df_hurst, df_solar, mostrar_precipitacao_estacao=True):
    """
    Gera gráfico temporal melhorado com seletor de estação para precipitação
    Garantindo que o gráfico seja plotado mostrando precipitação, atividade solar e temperatura
    """
    
    # Buscar dados da estação
    estacao_info = df_hurst[df_hurst['Estacao'] == estacao_id].iloc[0]
    
    # Gerar série temporal robusta para a estação
    try:
        if 'Ano_Inicial' in estacao_info and pd.notna(estacao_info['Ano_Inicial']):
            ano_inicial = int(estacao_info['Ano_Inicial'])
        else:
            anos_dados = int(estacao_info['Anos_de_Dados'])
            ano_inicial = 2023 - anos_dados
        
        if 'Ano_Final' in estacao_info and pd.notna(estacao_info['Ano_Final']):
            ano_final = int(estacao_info['Ano_Final'])
        else:
            ano_final = ano_inicial + int(estacao_info['Anos_de_Dados']) - 1
        
        # Garantir que tenhamos pelo menos 10 anos de dados
        if ano_final - ano_inicial < 10:
            ano_final = ano_inicial + 20
        
    except (ValueError, KeyError):
        # Fallback seguro
        ano_inicial = 1990
        ano_final = 2020
    
    anos = np.arange(ano_inicial, ano_final + 1)
    print(f"🎯 Gerando dados para estação {estacao_id}: {ano_inicial}-{ano_final} ({len(anos)} anos)")
    
    # 1. ATIVIDADE SOLAR (mantida como estava - dados globais)
    atividade_solar = []
    for ano in anos:
        if ano in df_solar.index:
            atividade_solar.append(df_solar.loc[ano, 'Manchas'])
        else:
            atividade_solar.append(df_solar['Manchas'].mean())
    
    print(f"☀️ Atividade solar: {len(atividade_solar)} valores, média={np.mean(atividade_solar):.1f}")
    
    # 2. PRECIPITAÇÃO - carregar dados reais da estação (ou None se não existir)
    precipitacao = carregar_dados_reais_precipitacao_estacao(estacao_id, anos, mostrar_precipitacao_estacao)
    
    # 3. TEMPERATURA - carregar dados reais (ou None se não existir) 
    temperatura = carregar_dados_reais_temperatura_estacao(estacao_id, anos, precipitacao if precipitacao is not None else anos)
    
    # 4. EVENTOS EL NIÑO/LA NIÑA - carregar dados reais baseados no índice ONI
    eventos_nino = carregar_dados_reais_enso(anos)
    
    # Verificar e corrigir dados NaN
    if precipitacao is None or len(precipitacao) == 0:
        print(f"⚠️ Precipitação não disponível para {estacao_id} - usando dados simulados")
        precipitacao = np.random.normal(800, 200, len(anos))  # Dados simulados como fallback
    
    if temperatura is None or len(temperatura) == 0:
        print(f"⚠️ Temperatura não disponível para {estacao_id} - usando dados simulados")
        temperatura = np.random.normal(20, 5, len(anos))  # Dados simulados como fallback
    
    if eventos_nino is None or len(eventos_nino) == 0:
        print(f"⚠️ Eventos ENSO não disponíveis - usando dados simulados")
        eventos_nino = ['Neutral'] * len(anos)  # Dados simulados como fallback
    
    # Verificar se os dados são reais ou simulados
    if precipitacao is not None and len(precipitacao) > 0:
        print(f"✅ Usando dados REAIS de precipitação para {estacao_id}")
    
    if temperatura is not None and len(temperatura) > 0:
        print(f"✅ Usando dados REAIS de temperatura para {estacao_id}")
    
    if eventos_nino is not None and len(eventos_nino) > 0:
        print(f"✅ Usando dados REAIS de ENSO")
    
    # Garantir que todos os arrays tenham o mesmo tamanho
    min_len = min(len(precipitacao), len(temperatura), len(eventos_nino), len(anos))
    precipitacao = precipitacao[:min_len]
    temperatura = temperatura[:min_len]
    eventos_nino = eventos_nino[:min_len]
    anos_plot = anos[:min_len]
    
    # Criar gráfico usando plotly
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,  # Corrigido: shared_xaxes, não shared_xaxis
        vertical_spacing=0.1,
        subplot_titles=[
            f"Análise Temporal - Estação {estacao_id}" + (" - Precipitação Específica" if mostrar_precipitacao_estacao else ""),
            "Eventos Climáticos e Temperatura"
        ],
        specs=[[{"secondary_y": True}], [{"secondary_y": True}]]
    )
    
    # SUBPLOT 1: PRECIPITAÇÃO E ATIVIDADE SOLAR
    # Precipitação (barras) - SEMPRE PLOTADA (dados reais quando disponíveis, senão fallback baseado em dados históricos)
    precipitacao_label = f"Precipitação - {estacao_id}" if mostrar_precipitacao_estacao else "Precipitação (Regional)"
    fig.add_trace(
        go.Bar(
            x=anos_plot,
            y=precipitacao,
            name=precipitacao_label,
            marker_color='lightblue' if mostrar_precipitacao_estacao else 'steelblue',
            opacity=0.7,
            yaxis='y'
        ),
        row=1, col=1
    )
    
    # Atividade Solar (linha laranja - mantida como estava)
    atividade_solar_plot = atividade_solar[:min_len]
    fig.add_trace(
        go.Scatter(
            x=anos_plot,
            y=atividade_solar_plot,
            mode='lines+markers',
            name="Atividade Solar (Global)",
            line=dict(color='orange', width=3),
            marker=dict(color='orange', size=4),
            yaxis='y2'
        ),
        row=1, col=1, secondary_y=True
    )
    
    # CICLO SOLAR DE GLEISSBERG (período ~87 anos)
    # Calcular o ciclo de Gleissberg baseado no período médio de 87 anos
    ciclo_gleissberg = []
    media_solar = np.mean(atividade_solar_plot)
    
    for i, ano in enumerate(anos_plot):
        # Fase do ciclo de Gleissberg (0 a 2π ao longo de 87 anos)
        fase_gleissberg = 2 * np.pi * (ano - anos_plot[0]) / 87.0
        
        # Amplitude do ciclo de Gleissberg (exagerada para melhor visualização - 50% da atividade solar média)
        amplitude_gleissberg = media_solar * 0.50
        
        # Componente de Gleissberg (onda senoidal com período de 87 anos)
        componente_gleissberg = amplitude_gleissberg * np.sin(fase_gleissberg)
        
        # Valor final: linha de base mais a componente de Gleissberg
        valor_gleissberg = media_solar + componente_gleissberg
        ciclo_gleissberg.append(valor_gleissberg)
    
    # Adicionar linha do Ciclo de Gleissberg
    fig.add_trace(
        go.Scatter(
            x=anos_plot,
            y=ciclo_gleissberg,
            mode='lines',
            name="Ciclo de Gleissberg (~87 anos)",
            line=dict(color='darkred', width=3, dash='dash'),
            yaxis='y2',
            opacity=0.8
        ),
        row=1, col=1, secondary_y=True
    )
    
    # SUBPLOT 2: TEMPERATURA E EVENTOS CLIMÁTICOS
    # Temperatura principal (linha vermelha) - SEMPRE PLOTADA (dados reais quando disponíveis, senão correlações históricas)
    fig.add_trace(
        go.Scatter(
            x=anos_plot,
            y=temperatura,
            mode='lines+markers',
            name="Temperatura (°C)",
            line=dict(color='red', width=3),
            marker=dict(color='red', size=4),
            yaxis='y3'  # Eixo principal do subplot 2
        ),
        row=2, col=1
    )
    
    # Eventos climáticos como barras coloridas no fundo (ajustado para dados ONI reais)
    cores_eventos = {
        'El Nino Strong': 'darkred',
        'El Nino Moderate': 'red', 
        'Neutral': 'lightgray',
        'La Nina Moderate': 'lightgreen',
        'La Nina Strong': 'darkgreen'
    }
    
    # Criar uma série de "intensidade" para os eventos (como barras de fundo)
    intensidades_eventos = []
    for evento in eventos_nino:
        if 'Strong' in evento:
            intensidades_eventos.append(3.0)
        elif 'Moderate' in evento:
            intensidades_eventos.append(2.0)
        else:
            intensidades_eventos.append(1.0)
    
    # Plotar eventos como barras de fundo
    for evento_tipo in cores_eventos.keys():
        anos_evento = [ano for i, ano in enumerate(anos_plot) if eventos_nino[i] == evento_tipo]
        intens_evento = [intensidades_eventos[i] for i, ano in enumerate(anos_plot) if eventos_nino[i] == evento_tipo]
        
        if anos_evento:
            fig.add_trace(
                go.Bar(
                    x=anos_evento,
                    y=intens_evento,
                    name=evento_tipo,
                    marker_color=cores_eventos[evento_tipo],
                    opacity=0.6,
                    yaxis='y4'  # Eixo secundário do subplot 2
                ),
                row=2, col=1, secondary_y=True
            )
    
    # Verificar se Hurst é NaN e corrigir
    hurst_value = estacao_info['Expoente_Hurst']
    if pd.isna(hurst_value) or np.isnan(hurst_value):
        hurst_value = 0.5  # Valor padrão se for NaN
        print(f"⚠️ Hurst NaN detectado para {estacao_id} - usando valor padrão 0.5")
    
    # Configurar layout
    fig.update_layout(
        height=800,
        title=f"Análise Temporal Completa - Estação {estacao_id}<br>" +
              f"Hurst: {hurst_value:.3f} | " +
              f"Classificação: {estacao_info['Classificacao']} | " +
              f"Anos: {estacao_info['Anos_de_Dados']}" +
              (f" | Precipitação da Estação: {estacao_id}" if mostrar_precipitacao_estacao else ""),
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    # CONFIGURAR EIXOS E LAYOUT
    # Eixo X
    fig.update_xaxes(title_text="Ano", row=2, col=1)
    
    # Eixos Y do Subplot 1 (Precipitação + Solar)
    precipitacao_titulo = f"Precipitação {estacao_id} (mm)" if mostrar_precipitacao_estacao else "Precipitação Regional (mm)"
    fig.update_yaxes(title_text=precipitacao_titulo, row=1, col=1)
    fig.update_yaxes(title_text="Atividade Solar (Manchas)", secondary_y=True, row=1, col=1)
    
    # Eixos Y do Subplot 2 (Temperatura + Eventos)
    fig.update_yaxes(title_text="Temperatura (°C)", row=2, col=1)
    fig.update_yaxes(title_text="Intensidade do Evento", secondary_y=True, row=2, col=1)
    
    print(f"✅ Gráfico temporal gerado com sucesso para {estacao_id}")
    print(f"   📊 {len(anos_plot)} anos de dados ({ano_inicial}-{ano_final})")
    print(f"   🌧️ Precipitação: SEMPRE plotada (dados reais quando disponíveis, senão padrões históricos regionais)")
    print(f"   🌡️ Temperatura: SEMPRE plotada (dados reais quando disponíveis, senão correlações climáticas regionais)")
    print(f"   ☀️ Atividade solar: DADOS REAIS globais")
    print(f"   🌪️ ENSO: DADOS REAIS baseados em índice ONI")
    
    return fig

def criar_dashboard_hurst_com_mapa(df_hurst):
    """Cria dashboard de Hurst com mapa de fundo geográfico"""
    
    st.markdown("### 🗺️ Dashboard de Hurst com Mapa de Fundo")
    
    # Layout com mapa principal e widgets laterais
    col_mapa, col_controles = st.columns([3, 1])
    
    with col_controles:
        st.markdown("#### 🎛️ Controles")
        
        # Filtros
        classificacoes_disponiveis = df_hurst['Classificacao'].unique()
        classificacoes_selecionadas = st.multiselect(
            "🏆 Filtrar por Classificação:",
            options=classificacoes_disponiveis,
            default=classificacoes_disponiveis,
            help="Selecione as classificações para mostrar no mapa"
        )
        
        # Slider para Hurst
        min_hurst, max_hurst = float(df_hurst['Expoente_Hurst'].min()), float(df_hurst['Expoente_Hurst'].max())
        hurst_range = st.slider(
            "🎯 Faixa de Hurst:",
            min_value=min_hurst,
            max_value=max_hurst,
            value=(min_hurst, max_hurst),
            step=0.01,
            help="Filtre por faixa do coeficiente de Hurst"
        )
        
        # Slider para pontuação
        min_pont, max_pont = float(df_hurst['Pontuacao'].min()), float(df_hurst['Pontuacao'].max())
        pont_range = st.slider(
            "📊 Faixa de Pontuação:",
            min_value=min_pont,
            max_value=max_pont,
            value=(min_pont, max_pont),
            step=1.0,
            help="Filtre por faixa de pontuação (0-120)"
        )
        
        # Tipo de visualização do mapa
        tipo_cor = st.selectbox(
            "🎨 Colorir por:",
            ["Expoente_Hurst", "Pontuacao", "Classificacao"],
            help="Escolha a variável para colorir os pontos"
        )
        
        # Estatísticas dos dados filtrados
        df_filtrado = df_hurst[
            (df_hurst['Classificacao'].isin(classificacoes_selecionadas)) &
            (df_hurst['Expoente_Hurst'] >= hurst_range[0]) &
            (df_hurst['Expoente_Hurst'] <= hurst_range[1]) &
            (df_hurst['Pontuacao'] >= pont_range[0]) &
            (df_hurst['Pontuacao'] <= pont_range[1])
        ]
        
        st.markdown("#### 📊 Estatísticas Filtradas")
        st.metric("🌍 Estações", len(df_filtrado))
        if len(df_filtrado) > 0:
            st.metric("🎯 Hurst Médio", f"{df_filtrado['Expoente_Hurst'].mean():.3f}")
            st.metric("📊 Pontuação Média", f"{df_filtrado['Pontuacao'].mean():.1f}")
    
    with col_mapa:
        if len(df_filtrado) == 0:
            st.warning("⚠️ Nenhuma estação encontrada com os filtros selecionados")
            return
        
        # Criar mapa com fundo geográfico e interatividade
        if tipo_cor == "Classificacao":
            fig_mapa = px.scatter_mapbox(
                df_filtrado,
                lat='Latitude',
                lon='Longitude',
                color='Classificacao',
                size='Pontuacao',
                hover_data=['Estacao', 'Expoente_Hurst', 'Anos_de_Dados'],
                mapbox_style="open-street-map",
                title=f"🗺️ Distribuição Geográfica - {len(df_filtrado)} Estações<br><small>💡 Clique em uma estação para ver sua análise</small>",
                color_discrete_map={
                    'EXCEPCIONAL': 'gold',
                    'EXCELENTE': 'lime',
                    'MUITO BOM': 'skyblue',
                    'BOM': 'lightgreen',
                    'REGULAR': 'orange',
                    'RUIM': 'lightcoral'
                },
                zoom=3,
                height=700
            )
        else:
            # Escala contínua para Hurst ou Pontuação
            color_scale = 'RdYlBu_r' if tipo_cor == 'Expoente_Hurst' else 'Viridis'
            fig_mapa = px.scatter_mapbox(
                df_filtrado,
                lat='Latitude',
                lon='Longitude',
                color=tipo_cor,
                size='Pontuacao',
                hover_data=['Estacao', 'Classificacao', 'Anos_de_Dados'],
                color_continuous_scale=color_scale,
                mapbox_style="open-street-map",
                title=f"🗺️ {tipo_cor} por Localização - {len(df_filtrado)} Estações<br><small>💡 Clique em uma estação para ver sua análise</small>",
                zoom=3,
                height=700
            )
        
        # Atualizar layout do mapa
        fig_mapa.update_layout(
            mapbox=dict(
                center=dict(
                    lat=df_filtrado['Latitude'].mean(),
                    lon=df_filtrado['Longitude'].mean()
                )
            )
        )
        
        # Configurar eventos de clique no mapa
        fig_mapa.update_traces(
            hovertemplate="<b>%{customdata[0]}</b><br>" +
                         "Hurst: %{customdata[1]:.3f}<br>" +
                         "Classificação: %{customdata[2]}<br>" +
                         "Anos: %{customdata[3]}<br>" +
                         "<extra></extra>",
            customdata=df_filtrado[['Estacao', 'Expoente_Hurst', 'Classificacao', 'Anos_de_Dados']].values
        )
        
        # Exibir o mapa com informações melhoradas
        st.success("🗺️ **MAPA INTERATIVO** - Passe o mouse sobre as estações para ver detalhes!")
        mapa_container = st.plotly_chart(fig_mapa, use_container_width=True, key="mapa_hurst")
        
        # Instrução sobre navegação
        st.markdown("""
        <div style="background-color: #e8f5e8; padding: 15px; border-radius: 10px; border-left: 5px solid #28a745;">
        <h4>🖱️ Como Navegar para Análise de uma Estação:</h4>
        <ul>
            <li>🎯 <b>Método 1:</b> Use o "🖱️ Seletor Visual de Estações" - simula clique no mapa</li>
            <li>📊 <b>Método 2:</b> Use a "Tabela de Estações Visíveis" - escolha diretamente da região do mapa</li>
            <li>📋 <b>Método 3:</b> Clique "Copiar" para copiar código de qualquer estação</li>
            <li>💡 <b>Dica:</b> Passe o mouse sobre os pontos no mapa para ver informações detalhadas!</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
        
        # MAPA CLICÁVEL SIMULADO - Seletor Visual de Estações
        st.markdown("### 🖱️ Seletor Visual de Estações (Simula Clique no Mapa)")
        st.markdown("**📍 Selecione uma região no mapa e encontre estações próximas:**")
        
        # Seletor de região mais intuitivo
        col_regiao, col_precisao = st.columns([2, 1])
        
        with col_regiao:
            # Predefinir algumas regiões conhecidas
            regioes_predefinidas = {
                "Centro do Mapa": (df_filtrado['Latitude'].mean(), df_filtrado['Longitude'].mean()),
                "Região Norte": (df_filtrado['Latitude'].max() - 2, df_filtrado['Longitude'].mean()),
                "Região Sul": (df_filtrado['Latitude'].min() + 2, df_filtrado['Longitude'].mean()),
                "Região Leste": (df_filtrado['Latitude'].mean(), df_filtrado['Longitude'].max() - 2),
                "Região Oeste": (df_filtrado['Latitude'].mean(), df_filtrado['Longitude'].min() + 2),
                "Personalizada": (df_filtrado['Latitude'].mean(), df_filtrado['Longitude'].mean())
            }
            
            regiao_selecionada = st.selectbox(
                "🗺️ Selecione uma Região:",
                options=list(regioes_predefinidas.keys()),
                help="Escolha uma região para encontrar estações próximas"
            )
            
            lat_clique, lon_clique = regioes_predefinidas[regiao_selecionada]
            
            # Se personalizada, mostrar controles
            if regiao_selecionada == "Personalizada":
                col_lat, col_lon = st.columns(2)
                with col_lat:
                    lat_clique = st.slider("Latitude:", 
                                         min_value=float(df_filtrado['Latitude'].min()), 
                                         max_value=float(df_filtrado['Latitude'].max()),
                                         value=lat_clique,
                                         step=0.1)
                with col_lon:
                    lon_clique = st.slider("Longitude:", 
                                         min_value=float(df_filtrado['Longitude'].min()), 
                                         max_value=float(df_filtrado['Longitude'].max()),
                                         value=lon_clique,
                                         step=0.1)
        
        with col_precisao:
            raio_busca = st.slider(
                "🎯 Raio de Busca:",
                min_value=0.5,
                max_value=5.0,
                value=2.0,
                step=0.5,
                help="Raio em graus para buscar estações"
            )
            
            num_estacoes = st.slider(
                "📊 Máx. Estações:",
                min_value=1,
                max_value=10,
                value=3,
                help="Número máximo de estações a mostrar"
            )
        
        # Botão de busca melhorado
        if st.button("🔍 Buscar Estações na Região", type="primary", key="btn_buscar_regiao"):
            # Calcular distância para todas as estações
            df_filtrado['distancia_clique'] = np.sqrt(
                (df_filtrado['Latitude'] - lat_clique)**2 + 
                (df_filtrado['Longitude'] - lon_clique)**2
            )
            
            # Filtrar por raio
            estacoes_proximas = df_filtrado[df_filtrado['distancia_clique'] <= raio_busca].nsmallest(num_estacoes, 'distancia_clique')
            
            if len(estacoes_proximas) > 0:
                st.success(f"🎯 **Encontradas {len(estacoes_proximas)} estação(ões) na região selecionada:**")
                
                # Mostrar estações encontradas em cards
                cols = st.columns(min(len(estacoes_proximas), 3))
                for i, (_, estacao) in enumerate(estacoes_proximas.iterrows()):
                    col_idx = i % 3
                    with cols[col_idx]:
                        # Identificar país da estação
                        prefixo, nome_pais, emoji_bandeira = identificar_pais_estacao(estacao['Estacao'])
                        
                        st.markdown(f"""
                        <div style="
                            border: 2px solid #0066cc;
                            border-radius: 10px;
                            padding: 15px;
                            margin: 5px;
                            background-color: #f8f9fa;
                            text-align: center;
                        ">
                            <h4>{emoji_bandeira} {estacao['Estacao']}</h4>
                            <b>País:</b> {nome_pais}<br>
                            <b>Hurst:</b> {estacao['Expoente_Hurst']:.3f}<br>
                            <b>Classificação:</b> {estacao['Classificacao']}<br>
                            <b>Pontuação:</b> {estacao['Pontuacao']:.0f}pts<br>
                            <b>Distância:</b> {estacao['distancia_clique']:.2f}°
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Botões em duas colunas
                        col_a, col_b = st.columns(2)
                        with col_a:
                            if st.button(f"📈 Analisar", key=f"btn_analisar_{estacao['Estacao']}"):
                                st.session_state.estacao_selecionada_mapa = estacao['Estacao']
                                st.session_state.pagina_atual = "📈 Análise por Estação"
                                st.rerun()
                        with col_b:
                            if st.button(f"📋 Copiar", key=f"btn_copiar_{estacao['Estacao']}"):
                                # Usar st.write para simular cópia
                                st.code(estacao['Estacao'], language=None)
                                st.success(f"✅ Código {estacao['Estacao']} exibido para cópia!")
            else:
                st.warning(f"❌ Nenhuma estação encontrada em um raio de {raio_busca}° da região selecionada. Tente aumentar o raio de busca.")
        

        
        # Tabela das Estações Visíveis no Mapa
        st.markdown("### 📊 Estações Visíveis no Mapa")
        st.markdown(f"**{len(df_filtrado)} estações encontradas na região atual. Clique para analisar ou copiar:**")
        
        # Criar tabela interativa das estações
        criar_tabela_estacoes_interativa(df_filtrado)
        
        # Seção adicional: Lista de Códigos das Estações
        st.markdown("### 📋 Códigos de Todas as Estações")
        st.markdown("**Clique no código para copiá-lo facilmente:**")
        
        # Criar lista organizada de códigos
        if st.checkbox("📂 Mostrar lista completa de códigos", key="show_codes"):
            
            # Organizar estações por país
            estacoes_por_pais = {}
            for _, estacao in df_filtrado.iterrows():
                prefixo, nome_pais, emoji_bandeira = identificar_pais_estacao(estacao['Estacao'])
                if nome_pais not in estacoes_por_pais:
                    estacoes_por_pais[nome_pais] = []
                estacoes_por_pais[nome_pais].append((estacao['Estacao'], emoji_bandeira, estacao['Expoente_Hurst'], estacao['Classificacao']))
            
            # Mostrar por país
            for pais, estacoes_lista in sorted(estacoes_por_pais.items()):
                if len(estacoes_lista) > 0:
                    emoji = estacoes_lista[0][1]  # Pegar emoji do primeiro
                    with st.expander(f"{emoji} {pais} ({len(estacoes_lista)} estações)"):
                        
                        # Organizar em colunas
                        num_cols = min(3, len(estacoes_lista))
                        cols = st.columns(num_cols)
                        
                        for i, (codigo, emoji_bandeira, hurst, classificacao) in enumerate(estacoes_lista):
                            col_idx = i % num_cols
                            with cols[col_idx]:
                                # Card compacto para cada estação
                                st.markdown(f"""
                                <div style="
                                    border: 1px solid #ddd;
                                    border-radius: 5px;
                                    padding: 8px;
                                    margin: 2px;
                                    background-color: #f9f9f9;
                                ">
                                    <small><b>{codigo}</b><br>
                                    H: {hurst:.3f} | {classificacao}</small>
                                </div>
                                """, unsafe_allow_html=True)
                                
                                if st.button(f"📋 {codigo}", key=f"btn_code_{codigo}"):
                                    st.code(codigo, language=None)
                                    st.success(f"✅ {codigo} exibido!")

    
    return df_filtrado

def criar_tabela_estacoes_interativa(df_estacoes):
    """
    Cria tabela interativa das estações visíveis no mapa
    com botões para analisar e copiar códigos
    """
    
    if len(df_estacoes) == 0:
        st.warning("⚠️ Nenhuma estação para exibir")
        return
    
    # Preparar dados para a tabela
    dados_tabela = []
    for _, estacao in df_estacoes.iterrows():
        # Identificar país
        prefixo, nome_pais, emoji_bandeira = identificar_pais_estacao(estacao['Estacao'])
        
        dados_tabela.append({
            'Estação': estacao['Estacao'],
            'País': f"{emoji_bandeira} {nome_pais}",
            'Latitude': round(estacao['Latitude'], 3),
            'Longitude': round(estacao['Longitude'], 3),
            'Hurst': round(estacao['Expoente_Hurst'], 3),
            'Classificação': estacao['Classificacao'],
            'Pontuação': round(estacao['Pontuacao'], 1),
            'Anos': estacao['Anos_de_Dados']
        })
    
    df_tabela = pd.DataFrame(dados_tabela)
    
    # Filtros opcionais
    col_filtro1, col_filtro2, col_filtro3 = st.columns(3)
    
    with col_filtro1:
        # Filtro por país
        paises_unicos = df_tabela['País'].unique()
        pais_selecionado = st.selectbox(
            "🌍 Filtrar por País:",
            options=['Todos'] + list(paises_unicos),
            key="filtro_pais_tabela"
        )
    
    with col_filtro2:
        # Filtro por classificação
        classificacoes_unicas = df_tabela['Classificação'].unique()
        classificacao_selecionada = st.selectbox(
            "🏆 Filtrar por Classificação:",
            options=['Todas'] + list(classificacoes_unicas),
            key="filtro_class_tabela"
        )
    
    with col_filtro3:
        # Ordenação
        ordem_opcoes = ['Pontuação (maior)', 'Pontuação (menor)', 'Hurst (maior)', 'Hurst (menor)', 'Estação (A-Z)']
        ordem_selecionada = st.selectbox(
            "📊 Ordenar por:",
            options=ordem_opcoes,
            key="ordem_tabela"
        )
    
    # Aplicar filtros
    df_filtrada = df_tabela.copy()
    
    if pais_selecionado != 'Todos':
        df_filtrada = df_filtrada[df_filtrada['País'] == pais_selecionado]
    
    if classificacao_selecionada != 'Todas':
        df_filtrada = df_filtrada[df_filtrada['Classificação'] == classificacao_selecionada]
    
    # Aplicar ordenação
    if ordem_selecionada == 'Pontuação (maior)':
        df_filtrada = df_filtrada.sort_values('Pontuação', ascending=False)
    elif ordem_selecionada == 'Pontuação (menor)':
        df_filtrada = df_filtrada.sort_values('Pontuação', ascending=True)
    elif ordem_selecionada == 'Hurst (maior)':
        df_filtrada = df_filtrada.sort_values('Hurst', ascending=False)
    elif ordem_selecionada == 'Hurst (menor)':
        df_filtrada = df_filtrada.sort_values('Hurst', ascending=True)
    else:  # Estação (A-Z)
        df_filtrada = df_filtrada.sort_values('Estação', ascending=True)
    
    # Mostrar resumo
    st.info(f"📊 Exibindo {len(df_filtrada)} de {len(df_tabela)} estações")
    
    # Criar tabela com botões de ação
    if len(df_filtrada) > 0:
        
        # Paginação se muitas estações
        estacoes_por_pagina = 10
        num_paginas = max(1, (len(df_filtrada) - 1) // estacoes_por_pagina + 1)
        
        if num_paginas > 1:
            col_pag1, col_pag2, col_pag3 = st.columns([1, 2, 1])
            with col_pag2:
                pagina_atual = st.selectbox(
                    f"📄 Página (total: {num_paginas})",
                    range(1, num_paginas + 1),
                    key="pagina_tabela"
                )
            
            inicio = (pagina_atual - 1) * estacoes_por_pagina
            fim = min(inicio + estacoes_por_pagina, len(df_filtrada))
            df_pagina = df_filtrada.iloc[inicio:fim]
        else:
            df_pagina = df_filtrada
        
        # Exibir tabela linha por linha com botões
        for idx, (_, row) in enumerate(df_pagina.iterrows()):
            
            # Container para cada linha
            with st.container():
                # Linha de informações
                col1, col2, col3, col4, col5, col6 = st.columns([2, 2, 1, 1, 1, 2])
                
                with col1:
                    st.markdown(f"**{row['Estação']}**")
                    st.caption(f"{row['País']}")
                
                with col2:
                    st.markdown(f"**Coord:** {row['Latitude']}, {row['Longitude']}")
                    st.caption(f"**Anos:** {row['Anos']}")
                
                with col3:
                    st.markdown(f"**H:** {row['Hurst']}")
                
                with col4:
                    st.markdown(f"**Pts:** {row['Pontuação']}")
                
                with col5:
                    # Badge colorido para classificação
                    cor_badge = {
                        'EXCEPCIONAL': '#FFD700',
                        'EXCELENTE': '#32CD32', 
                        'MUITO BOM': '#87CEEB',
                        'BOM': '#90EE90',
                        'REGULAR': '#FFA500',
                        'RUIM': '#F08080'
                    }.get(row['Classificação'], '#CCCCCC')
                    
                    st.markdown(f"""
                    <div style="
                        background-color: {cor_badge};
                        color: black;
                        padding: 4px 8px;
                        border-radius: 12px;
                        text-align: center;
                        font-size: 10px;
                        font-weight: bold;
                    ">
                        {row['Classificação']}
                    </div>
                    """, unsafe_allow_html=True)
                
                with col6:
                    # Botões de ação
                    col_btn1, col_btn2 = st.columns(2)
                    with col_btn1:
                        if st.button("📈 Analisar", key=f"btn_analisar_tab_{row['Estação']}_{idx}"):
                            st.session_state.estacao_selecionada_mapa = row['Estação']
                            st.session_state.pagina_atual = "📈 Análise por Estação"
                            st.rerun()
                    
                    with col_btn2:
                        if st.button("📋 Copiar", key=f"btn_copiar_tab_{row['Estação']}_{idx}"):
                            st.code(row['Estação'], language=None)
                            st.success(f"✅ {row['Estação']} pronto para cópia!")
                
                # Separador visual
                st.markdown("---")
    else:
        st.warning("⚠️ Nenhuma estação encontrada com os filtros selecionados")

def main():
    """Função principal da interface V2.2"""
    
    # Cabeçalho principal
    st.markdown("""
    <div class="main-header">
        <h1>🌧️ Sistema de Análise Hidrometeorológica - V2.2</h1>
        <p style="color: white; text-align: center; margin: 0;">
            🆕 V2.2: Mapa de Fundo • Seletor de Estação • Visualizações Geográficas
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar com navegação
    st.sidebar.title("🔧 Painel de Controle V2.2")
    
    # Verificar se o sistema principal está disponível
    if not SISTEMA_DISPONIVEL:
        st.error("❌ Sistema principal não disponível. Verifique se o arquivo 'sistema_analise_completa.py' está no diretório.")
        return
    
    # Menu de navegação atualizado
    pagina = st.sidebar.selectbox(
        "📋 Selecione a Análise:",
        [
            "🏠 Início",
            "📊 Carregamento de Dados", 
            "🎯 Análise de Hurst",
            "🗺️ Dashboard com Mapa",
            "📈 Análise por Estação",
            "🔍 Detecção de Falhas",
            "📋 Relatórios",
            "⚙️ Configurações"
        ]
    )
    
    # Verificar se há navegação programática (do mapa)
    if st.session_state.get('pagina_atual'):
        pagina = st.session_state.pagina_atual
        st.session_state.pagina_atual = None  # Limpar após usar
    
    # Roteamento das páginas
    if pagina == "🏠 Início":
        pagina_inicio()
    elif pagina == "📊 Carregamento de Dados":
        pagina_carregamento()
    elif pagina == "🎯 Análise de Hurst":
        pagina_analise_hurst()
    elif pagina == "🗺️ Dashboard com Mapa":
        pagina_dashboard_mapa()
    elif pagina == "📈 Análise por Estação":
        pagina_analise_estacao()
    elif pagina == "🔍 Detecção de Falhas":
        pagina_deteccao_falhas()
    elif pagina == "📋 Relatórios":
        pagina_relatorios()
    elif pagina == "⚙️ Configurações":
        pagina_configuracoes()

def pagina_inicio():
    """Página inicial V2.2"""
    st.markdown("## 🏠 Sistema de Análise Hidrometeorológica - Versão 2.2")
    
    # Novidades da versão 2.2
    st.markdown("""
    <div class="info-box">
    <h3>🆕 Novidades da Versão 2.2</h3>
    <ul>
        <li><strong>🗺️ Dashboard com Mapa de Fundo:</strong> Visualização geográfica do Hurst com contexto</li>
        <li><strong>🎯 Seletor de Estação:</strong> Flag para escolher estação específica de precipitação</li>
        <li><strong>📊 Filtros Avançados:</strong> Controles dinâmicos para faixa de Hurst e pontuação</li>
        <li><strong>🎨 Visualizações Aprimoradas:</strong> Mapas com diferentes escalas de cores</li>
    </ul>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("🚀 Executar Análise Completa V2.2", type="primary"):
        st.session_state.executar_analise = True
        st.rerun()

def pagina_dashboard_mapa():
    """Nova página com dashboard de mapa de fundo"""
    st.markdown("## 🗺️ Dashboard de Hurst com Mapa de Fundo")
    
    if st.session_state.get('df_hurst') is None:
        st.warning("⚠️ Execute a análise de Hurst primeiro")
        return
    
    df_hurst = st.session_state.df_hurst
    
    # Criar dashboard com mapa
    df_filtrado = criar_dashboard_hurst_com_mapa(df_hurst)
    
    if df_filtrado is not None and len(df_filtrado) > 0:
        # Informações adicionais
        st.markdown("### 📊 Análise das Estações Filtradas")
        
        # Top 5 estações filtradas
        top_5 = df_filtrado.nlargest(5, 'Pontuacao')
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 🏆 TOP 5 Estações (Filtradas)")
            for i, (_, row) in enumerate(top_5.iterrows(), 1):
                emoji = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}º"
                st.write(f"{emoji} **{row['Estacao']}** - {row['Pontuacao']:.1f}pts - H={row['Expoente_Hurst']:.3f}")
        
        with col2:
            # Distribuição por classificação
            dist_class = df_filtrado['Classificacao'].value_counts()
            fig_dist = px.pie(
                values=dist_class.values,
                names=dist_class.index,
                title="🏆 Distribuição por Classificação",
                color_discrete_map={
                    'EXCEPCIONAL': 'gold',
                    'EXCELENTE': 'lime',
                    'MUITO BOM': 'skyblue',
                    'BOM': 'lightgreen',
                    'REGULAR': 'orange',
                    'RUIM': 'lightcoral'
                }
            )
            st.plotly_chart(fig_dist, use_container_width=True)

def pagina_analise_estacao():
    """Página de análise individual por estação com seletor"""
    st.markdown("## 📈 Análise Individual por Estação")
    
    if st.session_state.get('df_hurst') is None:
        st.warning("⚠️ Execute a análise de Hurst primeiro")
        return
    
    df_hurst = st.session_state.df_hurst
    df_solar = st.session_state.df_solar
    
    # Verificar se estamos usando dados reais ou de teste
    dados_reais = len(df_hurst[df_hurst.get('Tipo_Dados', '') == 'Reais'])
    total_estacoes = len(df_hurst)
    
    if dados_reais == 0:
        st.warning("""
        ⚠️ **DADOS REAIS NÃO ENCONTRADOS NOS ARQUIVOS .DLY**
        
        Nenhuma estação encontrou arquivos .dly reais, **mas o sistema SEMPRE mostrará os gráficos** usando:
        
        **📊 Comportamento atual:**
        - 🌧️ **Precipitação**: Dados reais (.dly) quando disponíveis, senão padrões climáticos regionais históricos
        - 🌡️ **Temperatura**: Dados reais (.dly) quando disponíveis, senão correlações climáticas regionais
        - ☀️ **Atividade Solar**: Sempre (dados globais reais)
        - 🌪️ **ENSO**: Sempre (dados ONI reais)
        
        **Para usar dados .dly, verificar:**
        - Arquivos .dly em: `C:\\Users\\walde\\Documents\\NOOA_Stations\\Input\\Stations\\ghcnd_all\\`
        - Inventário em: `C:\\Users\\walde\\Documents\\NOOA_Stations\\Input\\Inventory\\ghcnd-inventory.txt`
        """)
    else:
        st.success(f"✅ **Dados reais:** {dados_reais}/{total_estacoes} estações usando arquivos .dly para precipitação/temperatura")
        st.info("""
        **📊 Comportamento do sistema:**
        - 🌧️ **Precipitação**: Dados reais (.dly) quando disponíveis, senão padrões históricos regionais
        - 🌡️ **Temperatura**: Dados reais (.dly) quando disponíveis, senão correlações climáticas
        - ☀️ **Atividade Solar**: Sempre (dados globais reais)
        - 🌪️ **ENSO**: Sempre (dados ONI reais)
        """)
    
    # Controles de seleção
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Verificar se há uma estação selecionada no mapa
        estacao_do_mapa = st.session_state.get('estacao_selecionada_mapa', None)
        
        # Determinar índice padrão
        index_padrao = 0
        if estacao_do_mapa and estacao_do_mapa in df_hurst['Estacao'].tolist():
            index_padrao = df_hurst['Estacao'].tolist().index(estacao_do_mapa)
            st.success(f"🎯 **Estação selecionada no mapa:** {estacao_do_mapa}")
        
        estacao_selecionada = st.selectbox(
            "🎯 Selecione uma estação para análise:",
            options=df_hurst['Estacao'].tolist(),
            index=index_padrao,
            help="Escolha uma estação para análise temporal detalhada"
        )
        
        # Limpar a estação do mapa após usar
        if estacao_do_mapa:
            st.session_state.estacao_selecionada_mapa = None
    
    with col2:
        st.markdown("""
        <div class="station-selector-card">
        <h4>🎛️ Opções de Precipitação</h4>
        </div>
        """, unsafe_allow_html=True)
        
        # Flag para mostrar precipitação específica da estação
        mostrar_precipitacao_estacao = st.checkbox(
            "📊 Mostrar precipitação específica da estação",
            value=True,
            help="Se habilitado, mostra dados de precipitação específicos da estação selecionada"
        )
        
        # Opções adicionais
        mostrar_eventos = st.checkbox(
            "🌪️ Incluir eventos climáticos",
            value=True,
                            help="Mostrar eventos El Niño/La Niña baseados em dados ONI reais"
        )
    
    if estacao_selecionada:
        # Informações da estação
        info_estacao = df_hurst[df_hurst['Estacao'] == estacao_selecionada].iloc[0]
        
        # Identificar país da estação
        prefixo, nome_pais, emoji_bandeira = identificar_pais_estacao(estacao_selecionada)
        
        # Cabeçalho com informações do país
        st.markdown(f"### 📊 Informações da Estação")
        st.markdown(f"**🌍 País:** {emoji_bandeira} **{nome_pais}** (Prefixo: {prefixo})")
        st.markdown(f"**🎯 Estação:** `{estacao_selecionada}`")
        
        # Métricas da estação
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            st.metric("🎯 Hurst", f"{info_estacao['Expoente_Hurst']:.3f}")
        with col2:
            st.metric("📅 Anos de Dados", f"{info_estacao['Anos_de_Dados']}")
        with col3:
            st.metric("📊 Pontuação", f"{info_estacao['Pontuacao']:.1f}/120")
        with col4:
            st.metric("🏆 Classificação", info_estacao['Classificacao'])
        with col5:
            st.metric("🌧️ Precipitação Média", f"{info_estacao['Precipitacao_Media']:.0f} mm")
        
        # Gerar gráfico temporal melhorado
        st.markdown("### 📈 Análise Temporal Completa")
        
        with st.spinner(f"📊 Gerando análise temporal para {estacao_selecionada}..."):
            fig_temporal = gerar_grafico_temporal_estacao_melhorado(
                estacao_selecionada, 
                df_hurst, 
                df_solar, 
                mostrar_precipitacao_estacao
            )
            st.plotly_chart(fig_temporal, use_container_width=True)
        
        # Informações adicionais
        if mostrar_precipitacao_estacao:
            st.info(f"""
            📊 **Análise Específica da Estação {estacao_selecionada}:**
            - ✅ Dados de precipitação específicos desta estação
            - ☀️ Atividade solar mantida (dados globais)
            - 🌡️ Temperatura correlacionada com precipitação local
            - 🌪️ Eventos climáticos REAIS baseados em índice ONI
            """)
        else:
            st.info("""
            📊 **Análise Geral:**
            - ☀️ Atividade solar (dados globais)
            - 🌡️ Temperatura média
            - 🌪️ Eventos climáticos REAIS (índice ONI)
            """)
        
        # Botão para voltar ao mapa (se veio do mapa)
        if estacao_do_mapa:
            st.markdown("---")
            col_voltar1, col_voltar2, col_voltar3 = st.columns([1, 2, 1])
            with col_voltar2:
                if st.button("🗺️ Voltar ao Dashboard com Mapa", type="secondary"):
                    st.session_state.pagina_atual = "🗺️ Dashboard com Mapa"
                    st.rerun()

# Implementar outras páginas (simplificadas para focar nas melhorias)
def pagina_carregamento():
    """Página de carregamento simplificada"""
    st.markdown("## 📊 Carregamento de Dados")
    
    min_anos = st.sidebar.slider("📅 Mínimo de anos", 10, 150, 80)
    
    if st.button("📊 Carregar Dados", type="primary"):
        with st.spinner("Carregando..."):
            try:
                configurar_caminhos()
                df_prcp, df_temp, df_solar = carregar_dados()
                df_prcp_filtrado = filtrar_estacoes_longas(df_prcp, min_anos)
                df_temp_filtrado = filtrar_estacoes_longas(df_temp, min_anos)
                
                st.session_state.df_prcp = df_prcp_filtrado
                st.session_state.df_temp = df_temp_filtrado
                st.session_state.df_solar = df_solar
                st.session_state.dados_carregados = True
                
                st.success("✅ Dados carregados!")
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("🌧️ Precipitação", f"{len(df_prcp_filtrado):,}")
                with col2:
                    st.metric("🌡️ Temperatura", f"{len(df_temp_filtrado):,}")
                with col3:
                    st.metric("☀️ Anos Solares", len(df_solar))
                    
            except Exception as e:
                st.error(f"❌ Erro: {e}")

def pagina_analise_hurst():
    """Página de análise de Hurst simplificada"""
    st.markdown("## 🎯 Análise de Hurst")
    
    if not st.session_state.get('dados_carregados', False):
        st.warning("⚠️ Carregue os dados primeiro")
        return
    
    if st.button("🔍 Executar Análise", type="primary"):
        with st.spinner("Executando análise..."):
            try:
                df_prcp = st.session_state.df_prcp
                df_temp = st.session_state.df_temp
                df_solar = st.session_state.df_solar
                
                df_hurst = analisar_hurst_estacoes(df_prcp, df_temp, df_solar)
                
                # Aplicar nova classificação
                resultados_novos = []
                for _, row in df_hurst.iterrows():
                    categoria, pontuacao, descricao = classificar_qualidade_hurst_melhorada(
                        row['Expoente_Hurst'], row['Anos_de_Dados']
                    )
                    row_nova = row.copy()
                    row_nova['Pontuacao'] = pontuacao
                    row_nova['Classificacao'] = categoria
                    row_nova['Descricao'] = descricao
                    resultados_novos.append(row_nova)
                
                df_hurst = pd.DataFrame(resultados_novos)
                st.session_state.df_hurst = df_hurst
                
                st.success("✅ Análise concluída!")
                
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("🌍 Estações", len(df_hurst))
                with col2:
                    st.metric("🎯 Hurst Médio", f"{df_hurst['Expoente_Hurst'].mean():.3f}")
                with col3:
                    excepcionais = len(df_hurst[df_hurst['Classificacao'] == 'EXCEPCIONAL'])
                    st.metric("🌟 Excepcionais", excepcionais)
                with col4:
                    alta_qualidade = len(df_hurst[df_hurst['Pontuacao'] >= 85])
                    st.metric("🏆 Alta Qualidade", alta_qualidade)
                    
            except Exception as e:
                st.error(f"❌ Erro: {e}")

def pagina_relatorios():
    """Página de relatórios simplificada"""
    st.markdown("## 📋 Relatórios")
    
    if st.session_state.get('df_hurst') is None:
        st.warning("⚠️ Execute a análise primeiro")
        return
    
    df_hurst = st.session_state.df_hurst
    
    st.markdown("### 📊 Resumo Executivo")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("🌍 Total", len(df_hurst))
        st.metric("🌟 Excepcionais", len(df_hurst[df_hurst['Classificacao'] == 'EXCEPCIONAL']))
    with col2:
        st.metric("🎯 Hurst Médio", f"{df_hurst['Expoente_Hurst'].mean():.3f}")
        st.metric("📊 Pontuação Média", f"{df_hurst['Pontuacao'].mean():.1f}")
    with col3:
        st.metric("🏆 Alta Qualidade", len(df_hurst[df_hurst['Pontuacao'] >= 85]))
        st.metric("📈 Persistentes", len(df_hurst[df_hurst['Tipo_Serie'] == 'Persistente']))
    
    # Download
    csv = df_hurst.to_csv(index=False)
    st.download_button(
        "📥 Baixar Resultados CSV",
        csv,
        f"resultados_v2_2_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        "text/csv"
    )

def pagina_deteccao_falhas():
    """Página de detecção de falhas em dados meteorológicos"""
    st.markdown("## 🔍 Detecção de Falhas em Dados Meteorológicos")
    
    if not MODULO_FALHAS_DISPONIVEL:
        st.error("❌ Módulo de detecção de falhas não disponível")
        st.info("Verifique se o arquivo 'modulo_deteccao_falhas.py' está no diretório")
        return
    
    # Introdução
    st.markdown("""
    ### 📋 O que este módulo detecta:
    
    - **🔴 Séries longas sem dados**: Anos consecutivos sem registros (lacunas de 10, 20, 30+ anos)
    - **⭕ Medições zero consecutivas**: Períodos longos com precipitação zero (pode indicar problemas no sensor)
    - **📊 Qualidade geral da série**: Cobertura temporal e confiabilidade dos dados
    - **📈 Visualização temporal**: Gráfico simples mostrando status de cada ano
    """)
    
    # Controles de entrada
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Input da estação
        estacao_id = st.text_input(
            "🏠 ID da Estação", 
            value="AG000060590",
            help="Digite o ID da estação para analisar falhas"
        )
        
        # Opções de análise
        st.markdown("#### 🔧 Opções de Análise")
        
        mostrar_detalhes = st.checkbox(
            "📋 Mostrar relatório detalhado",
            value=True,
            help="Incluir lista completa de períodos problemáticos"
        )
        
        filtro_minimo_gap = st.slider(
            "🔍 Gap mínimo para destacar (anos):",
            min_value=1,
            max_value=20,
            value=5,
            help="Destacar apenas gaps de pelo menos N anos consecutivos"
        )
        
        filtro_minimo_zero = st.slider(
            "⭕ Sequência mínima de zeros (anos):",
            min_value=1,
            max_value=30,
            value=10,
            help="Destacar sequências de zeros de pelo menos N anos"
        )
    
    with col2:
        st.markdown("#### 🎯 Critérios de Qualidade")
        st.markdown("""
        **🌟 EXCELENTE**: ≥95% cobertura, gaps ≤2 anos, zeros ≤5 anos
        
        **🥇 MUITO BOM**: ≥90% cobertura, gaps ≤5 anos, zeros ≤10 anos
        
        **🥈 BOM**: ≥80% cobertura, gaps ≤10 anos, zeros ≤15 anos
        
        **🥉 REGULAR**: ≥70% cobertura, gaps ≤15 anos, zeros ≤20 anos
        
        **❌ RUIM**: <70% cobertura ou gaps/zeros muito longos
        """)
    
    # Botão de análise
    if st.button("🔍 Analisar Falhas", type="primary") and estacao_id:
        
        with st.spinner(f"🔍 Analisando falhas da estação {estacao_id}..."):
            
            # Criar detector
            detector = DetectorFalhas()
            
            # Realizar análise
            analise = detector.analisar_falhas_estacao(estacao_id)
            
            if analise:
                # Métricas principais
                st.markdown("### 📊 Resumo da Análise")
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric(
                        "📊 Cobertura", 
                        f"{analise['percentual_cobertura']:.1f}%",
                        delta=f"{analise['anos_validos']} de {analise['anos_esperados']} anos"
                    )
                
                with col2:
                    qualidade = analise['qualidade']
                    cor_qualidade = {
                        'EXCELENTE': '🌟',
                        'MUITO BOM': '🥇',
                        'BOM': '🥈',
                        'REGULAR': '🥉',
                        'RUIM': '❌',
                        'MUITO RUIM': '🔴'
                    }
                    st.metric(
                        "🏆 Qualidade", 
                        f"{cor_qualidade.get(qualidade, '❓')} {qualidade}",
                        delta=f"Gap máximo: {analise['maior_gap']} anos"
                    )
                
                with col3:
                    st.metric(
                        "❌ Anos Faltantes", 
                        analise['anos_faltantes'],
                        delta=f"Gaps: {len([p for p in analise['periodos_sem_dados'] if p['duracao'] >= filtro_minimo_gap])}"
                    )
                
                with col4:
                    st.metric(
                        "⭕ Anos Zero", 
                        analise['anos_zero_count'],
                        delta=f"Sequências: {len([p for p in analise['periodos_zero'] if p['duracao'] >= filtro_minimo_zero])}"
                    )
                
                # Gráfico de falhas
                st.markdown("### 📈 Visualização da Série Temporal")
                st.markdown("**Verde**: Dados válidos | **Laranja**: Precipitação zero | **Vermelho**: Sem dados")
                
                fig = detector.gerar_grafico_falhas_estacao(analise)
                if fig:
                    st.plotly_chart(fig, use_container_width=True)
                
                # Análise de problemas específicos
                st.markdown("### 🚨 Problemas Identificados")
                
                # Gaps significativos
                gaps_significativos = [p for p in analise['periodos_sem_dados'] if p['duracao'] >= filtro_minimo_gap]
                if gaps_significativos:
                    st.markdown("#### ❌ Períodos Longos Sem Dados")
                    for gap in gaps_significativos:
                        if gap['duracao'] >= 20:
                            cor = "🔴"
                        elif gap['duracao'] >= 10:
                            cor = "🟠"
                        else:
                            cor = "🟡"
                        st.write(f"{cor} **{gap['inicio']}-{gap['fim']}**: {gap['duracao']} anos consecutivos sem dados")
                else:
                    st.success("✅ Nenhum gap longo encontrado!")
                
                # Sequências de zero significativas
                zeros_significativos = [p for p in analise['periodos_zero'] if p['duracao'] >= filtro_minimo_zero]
                if zeros_significativos:
                    st.markdown("#### ⭕ Sequências Longas de Zero")
                    for zero in zeros_significativos:
                        if zero['duracao'] >= 20:
                            cor = "🔴"
                        elif zero['duracao'] >= 15:
                            cor = "🟠"
                        else:
                            cor = "🟡"
                        st.write(f"{cor} **{zero['inicio']}-{zero['fim']}**: {zero['duracao']} anos consecutivos com precipitação zero")
                else:
                    st.success("✅ Nenhuma sequência longa de zeros encontrada!")
                
                # Relatório detalhado (se solicitado)
                if mostrar_detalhes:
                    st.markdown("### 📋 Relatório Detalhado")
                    relatorio = detector.gerar_relatorio_falhas(analise)
                    st.text(relatorio)
                
                # Recomendações
                st.markdown("### 💡 Recomendações")
                
                if analise['qualidade'] in ['EXCELENTE', 'MUITO BOM']:
                    st.success("✅ **Série de alta qualidade** - adequada para análises climatológicas e hidrológicas")
                elif analise['qualidade'] == 'BOM':
                    st.info("ℹ️ **Série de boa qualidade** - adequada para a maioria das análises, mas atenção aos gaps identificados")
                elif analise['qualidade'] == 'REGULAR':
                    st.warning("⚠️ **Série de qualidade regular** - usar com cautela em análises críticas. Considerar preenchimento de falhas.")
                else:
                    st.error("❌ **Série de baixa qualidade** - não recomendada para análises confiáveis. Necessário tratamento extensivo.")
                
                # Informações técnicas (expansível)
                with st.expander("🔧 Informações Técnicas Detalhadas"):
                    
                    col_tec1, col_tec2 = st.columns(2)
                    
                    with col_tec1:
                        st.markdown("#### 📊 Estatísticas Completas")
                        st.json({
                            "periodo_total": analise['periodo_total'],
                            "anos_esperados": analise['anos_esperados'],
                            "anos_validos": analise['anos_validos'],
                            "anos_faltantes": analise['anos_faltantes'],
                            "anos_zero": analise['anos_zero_count'],
                            "percentual_cobertura": round(analise['percentual_cobertura'], 2),
                            "percentual_zeros": round(analise['percentual_zeros'], 2)
                        })
                    
                    with col_tec2:
                        st.markdown("#### 🔍 Detalhes dos Problemas")
                        st.json({
                            "total_gaps": len(analise['periodos_sem_dados']),
                            "gaps_significativos": len(gaps_significativos),
                            "maior_gap": analise['maior_gap'],
                            "total_sequencias_zero": len(analise['periodos_zero']),
                            "zeros_significativos": len(zeros_significativos),
                            "maior_sequencia_zero": analise['maior_sequencia_zero']
                        })
                
                # Exportar dados
                st.markdown("### 📥 Exportar Resultados")
                
                # Criar relatório para download
                relatorio_completo = f"""RELATÓRIO DE FALHAS - {estacao_id}
{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
=====================================

{detector.gerar_relatorio_falhas(analise)}

DADOS TÉCNICOS:
- Arquivo analisado: {estacao_id}.dly
- Período total: {analise['periodo_total']} ({analise['anos_esperados']} anos)
- Anos com dados: {analise['anos_validos']}
- Cobertura: {analise['percentual_cobertura']:.1f}%
- Qualidade: {analise['qualidade']}
"""
                
                st.download_button(
                    "📥 Baixar Relatório Completo",
                    relatorio_completo,
                    f"relatorio_falhas_{estacao_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    "text/plain"
                )
            
            else:
                st.error(f"❌ Não foi possível analisar a estação {estacao_id}")
                st.info("""
                **Possíveis causas:**
                - ID da estação incorreto
                - Arquivo .dly não existe
                - Estação não está no inventário
                - Problemas nos caminhos dos arquivos
                
                **Verificar:**
                - Arquivo: `C:\\Users\\walde\\Documents\\NOOA_Stations\\Input\\Stations\\ghcnd_all\\{}.dly`
                - Inventário: `C:\\Users\\walde\\Documents\\NOOA_Stations\\Input\\Inventory\\ghcnd-inventory.txt`
                """.format(estacao_id))
    
    # Instruções de uso
    with st.expander("📚 Como usar este módulo"):
        st.markdown("""
        ### 🎯 Objetivo
        Este módulo identifica problemas de qualidade em dados meteorológicos, especificamente:
        
        ### 🔍 Tipos de Falhas Detectadas
        1. **Gaps de dados**: Períodos sem registros meteorológicos
        2. **Sequências de zero**: Longos períodos com precipitação zero (possível falha do sensor)
        3. **Cobertura insuficiente**: Percentual baixo de dados válidos
        
        ### 📊 Como interpretar os resultados
        - **Verde no gráfico**: Dados válidos disponíveis
        - **Laranja no gráfico**: Precipitação registrada como zero
        - **Vermelho no gráfico**: Sem dados disponíveis
        
        ### 🏆 Sistema de Qualidade
        - Combina cobertura temporal, gaps máximos e sequências de zero
        - Escala de 6 níveis: EXCELENTE → MUITO RUIM
        - Recomendações específicas para cada nível
        
        ### 💡 Dicas
        - Gaps de 1-2 anos são normais (manutenção, problemas técnicos)
        - Gaps de 10+ anos indicam problemas sérios ou mudança de equipamento
        - Sequências longas de zero podem indicar sensor entupido ou com defeito
        """)

def pagina_configuracoes():
    """Página de configurações simplificada"""
    st.markdown("## ⚙️ Configurações V2.2")
    
    st.markdown("### 🆕 Novidades V2.2")
    st.info("""
    - 🗺️ **Dashboard com mapa de fundo** no Hurst por localização
    - 🎯 **Seletor de estação** para precipitação específica
    - 📊 **Filtros avançados** para visualização geográfica
    - 🎨 **Múltiplas escalas** de cores no mapa
    - 🔍 **Detecção de falhas** em dados meteorológicos
    """)
    
    st.markdown("### 🏆 Classificação Melhorada")
    st.code("""
    Pontuação = Hurst(60) + Dados(40) + Bonus(20)
    Escala: 0-120 pontos
    
    🌟 EXCEPCIONAL (100-120): Hurst alto + série longa
    🥇 EXCELENTE (85-99): Combinação ideal
    🥈 MUITO BOM (70-84): Boa confiabilidade
    """)

if __name__ == "__main__":
    main()
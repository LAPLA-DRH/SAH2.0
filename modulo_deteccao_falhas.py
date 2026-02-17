#!/usr/bin/env python
# coding: utf-8

"""
Módulo de Detecção de Falhas em Dados Meteorológicos
====================================================

Este módulo identifica e analisa falhas em séries temporais de precipitação,
incluindo:
- Séries longas sem dados (anos consecutivos sem registros)
- Medições zero consecutivas (10, 20, 30+ anos)
- Períodos com dados faltantes
- Qualidade geral da série temporal

Autor: Sistema GRADEX
Data: 2025
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import streamlit as st
from datetime import datetime

# Importar função de identificação de país
try:
    from melhorias_v2_2_streamlit import identificar_pais_estacao
    IDENTIFICACAO_PAIS_DISPONIVEL = True
except ImportError:
    # Definir função dummy se não estiver disponível
    def identificar_pais_estacao(estacao_id):
        return "??", "Desconhecido", "🌍"
    IDENTIFICACAO_PAIS_DISPONIVEL = False

class DetectorFalhas:
    """Classe para detectar falhas em dados meteorológicos"""
    
    def __init__(self, input_folder=None):
        """
        Inicializa o detector de falhas
        
        Args:
            input_folder (str): Caminho para pasta com arquivos .dly
        """
        self.input_folder = input_folder or r"C:\Users\walde\Documents\NOOA_Stations\Input\Stations\ghcnd_all"
        self.inventory_path = r"C:\Users\walde\Documents\NOOA_Stations\Input\Inventory\ghcnd-inventory.txt"
    
    def obter_anos_elemento_estacao(self, estacao_id, elemento):
        """Obtém anos de início e fim do inventário"""
        try:
            if not os.path.exists(self.inventory_path):
                return None, None
            
            with open(self.inventory_path, 'r') as f:
                for linha in f:
                    if linha.startswith(estacao_id) and elemento in linha:
                        partes = linha.strip().split()
                        if len(partes) >= 6:
                            return int(partes[4]), int(partes[5])
            return None, None
        except Exception:
            return None, None
    
    def analisar_falhas_estacao(self, estacao_id):
        """
        Analisa falhas de uma estação específica
        
        Args:
            estacao_id (str): ID da estação
            
        Returns:
            dict: Dicionário com análise de falhas
        """
        try:
            # Verificar se arquivo existe
            arquivo_estacao = os.path.join(self.input_folder, f"{estacao_id}.dly")
            if not os.path.exists(arquivo_estacao):
                return None
            
            # Obter período do inventário
            ano_inicial, ano_final = self.obter_anos_elemento_estacao(estacao_id, "PRCP")
            if ano_inicial is None:
                return None
            
            # Carregar dados de precipitação
            dados_anuais = {}
            
            with open(arquivo_estacao, 'r') as f:
                for linha in f:
                    if len(linha) >= 21:
                        ano = int(linha[11:15])
                        mes = int(linha[15:17])
                        elemento = linha[17:21].strip()
                        
                        if elemento == "PRCP" and ano_inicial <= ano <= ano_final:
                            # Extrair valores diários
                            valores_mensais = []
                            pos = 21
                            
                            for dia in range(31):
                                if pos + 8 <= len(linha):
                                    valor_str = linha[pos:pos+5].strip()
                                    
                                    if valor_str and valor_str != "-9999":
                                        try:
                                            valor = float(valor_str)
                                            if valor >= 0:
                                                valores_mensais.append(valor)
                                        except ValueError:
                                            pass
                                    
                                    pos += 8
                            
                            # Calcular total mensal
                            if valores_mensais:
                                if ano not in dados_anuais:
                                    dados_anuais[ano] = []
                                dados_anuais[ano].append(sum(valores_mensais))
            
            # Calcular totais anuais
            precipitacao_anual = {}
            for ano in range(ano_inicial, ano_final + 1):
                if ano in dados_anuais and len(dados_anuais[ano]) >= 10:  # Pelo menos 10 meses
                    precipitacao_anual[ano] = sum(dados_anuais[ano])
                else:
                    precipitacao_anual[ano] = None  # Ano sem dados suficientes
            
            # Analisar falhas
            analise = self._analisar_series_falhas(precipitacao_anual, ano_inicial, ano_final)
            analise['estacao_id'] = estacao_id
            analise['periodo_total'] = f"{ano_inicial}-{ano_final}"
            analise['anos_esperados'] = ano_final - ano_inicial + 1
            
            return analise
            
        except Exception as e:
            print(f"❌ Erro ao analisar falhas da estação {estacao_id}: {e}")
            return None
    
    def _analisar_series_falhas(self, dados_anuais, ano_inicial, ano_final):
        """Analisa padrões de falhas na série temporal"""
        
        anos_completos = list(range(ano_inicial, ano_final + 1))
        anos_com_dados = [ano for ano, valor in dados_anuais.items() if valor is not None]
        anos_sem_dados = [ano for ano, valor in dados_anuais.items() if valor is None]
        anos_zero = [ano for ano, valor in dados_anuais.items() if valor is not None and valor == 0]
        
        # Detectar períodos consecutivos sem dados
        periodos_sem_dados = self._detectar_periodos_consecutivos(anos_sem_dados)
        
        # Detectar períodos consecutivos com zero
        periodos_zero = self._detectar_periodos_consecutivos(anos_zero)
        
        # Calcular estatísticas
        total_anos = len(anos_completos)
        anos_validos = len(anos_com_dados)
        anos_faltantes = len(anos_sem_dados)
        anos_zero_count = len(anos_zero)
        
        percentual_cobertura = (anos_validos / total_anos) * 100 if total_anos > 0 else 0
        percentual_zeros = (anos_zero_count / anos_validos) * 100 if anos_validos > 0 else 0
        
        # Classificar qualidade
        qualidade = self._classificar_qualidade_serie(percentual_cobertura, periodos_sem_dados, periodos_zero)
        
        return {
            'anos_com_dados': anos_com_dados,
            'anos_sem_dados': anos_sem_dados,
            'anos_zero': anos_zero,
            'dados_anuais': dados_anuais,
            'total_anos': total_anos,
            'anos_validos': anos_validos,
            'anos_faltantes': anos_faltantes,
            'anos_zero_count': anos_zero_count,
            'percentual_cobertura': percentual_cobertura,
            'percentual_zeros': percentual_zeros,
            'periodos_sem_dados': periodos_sem_dados,
            'periodos_zero': periodos_zero,
            'maior_gap': max([p['duracao'] for p in periodos_sem_dados], default=0),
            'maior_sequencia_zero': max([p['duracao'] for p in periodos_zero], default=0),
            'qualidade': qualidade
        }
    
    def _detectar_periodos_consecutivos(self, anos_lista):
        """Detecta períodos consecutivos em uma lista de anos"""
        if not anos_lista:
            return []
        
        periodos = []
        anos_ordenados = sorted(anos_lista)
        inicio = anos_ordenados[0]
        fim = anos_ordenados[0]
        
        for i in range(1, len(anos_ordenados)):
            if anos_ordenados[i] == fim + 1:
                fim = anos_ordenados[i]
            else:
                if fim - inicio >= 0:  # Período de pelo menos 1 ano
                    periodos.append({
                        'inicio': inicio,
                        'fim': fim,
                        'duracao': fim - inicio + 1
                    })
                inicio = anos_ordenados[i]
                fim = anos_ordenados[i]
        
        # Adicionar último período
        if fim - inicio >= 0:
            periodos.append({
                'inicio': inicio,
                'fim': fim,
                'duracao': fim - inicio + 1
            })
        
        return periodos
    
    def _classificar_qualidade_serie(self, percentual_cobertura, periodos_sem_dados, periodos_zero):
        """Classifica a qualidade da série temporal"""
        
        # Critérios de qualidade
        maior_gap = max([p['duracao'] for p in periodos_sem_dados], default=0)
        maior_zero = max([p['duracao'] for p in periodos_zero], default=0)
        
        if percentual_cobertura >= 95 and maior_gap <= 2 and maior_zero <= 5:
            return "EXCELENTE"
        elif percentual_cobertura >= 90 and maior_gap <= 5 and maior_zero <= 10:
            return "MUITO BOM"
        elif percentual_cobertura >= 80 and maior_gap <= 10 and maior_zero <= 15:
            return "BOM"
        elif percentual_cobertura >= 70 and maior_gap <= 15 and maior_zero <= 20:
            return "REGULAR"
        elif percentual_cobertura >= 50 and maior_gap <= 25 and maior_zero <= 30:
            return "RUIM"
        else:
            return "MUITO RUIM"
    
    def gerar_grafico_falhas_estacao(self, analise_falhas):
        """Gera gráfico de falhas para uma estação"""
        
        if not analise_falhas:
            return None
        
        estacao_id = analise_falhas['estacao_id']
        dados_anuais = analise_falhas['dados_anuais']
        
        # Preparar dados para plotagem
        anos = sorted(dados_anuais.keys())
        valores = [dados_anuais[ano] for ano in anos]
        
        # Criar status para cada ano
        status = []
        cores = []
        for valor in valores:
            if valor is None:
                status.append("Sem Dados")
                cores.append('red')
            elif valor == 0:
                status.append("Zero")
                cores.append('orange')
            else:
                status.append("Com Dados")
                cores.append('green')
        
        # Criar gráfico
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=(
                f"Série Temporal - {estacao_id}",
                "Status dos Dados por Ano"
            ),
            row_heights=[0.7, 0.3],
            vertical_spacing=0.1
        )
        
        # Subplot 1: Série temporal
        fig.add_trace(
            go.Scatter(
                x=anos,
                y=[v if v is not None else 0 for v in valores],
                mode='lines+markers',
                name='Precipitação (mm)',
                line=dict(color='blue', width=2),
                marker=dict(size=4),
                connectgaps=False
            ),
            row=1, col=1
        )
        
        # Subplot 2: Status dos dados
        fig.add_trace(
            go.Bar(
                x=anos,
                y=[1] * len(anos),
                marker_color=cores,
                name='Status',
                showlegend=False,
                hovertemplate='Ano: %{x}<br>Status: %{text}<extra></extra>',
                text=status
            ),
            row=2, col=1
        )
        
        # Layout
        fig.update_layout(
            height=600,
            title=f"Análise de Falhas - {estacao_id}<br>" +
                  f"Cobertura: {analise_falhas['percentual_cobertura']:.1f}% | " +
                  f"Qualidade: {analise_falhas['qualidade']} | " +
                  f"Maior Gap: {analise_falhas['maior_gap']} anos",
            showlegend=True
        )
        
        # Atualizar eixos
        fig.update_xaxes(title_text="Ano", row=2, col=1)
        fig.update_yaxes(title_text="Precipitação (mm)", row=1, col=1)
        fig.update_yaxes(title_text="Status", showticklabels=False, row=2, col=1)
        
        return fig
    
    def gerar_relatorio_falhas(self, analise_falhas):
        """Gera relatório textual das falhas"""
        
        if not analise_falhas:
            return "Nenhuma análise disponível"
        
        relatorio = f"""
📊 RELATÓRIO DE FALHAS - {analise_falhas['estacao_id']}
{'='*60}

📅 PERÍODO ANALISADO: {analise_falhas['periodo_total']}
📈 ESTATÍSTICAS GERAIS:
   • Total de anos esperados: {analise_falhas['anos_esperados']}
   • Anos com dados válidos: {analise_falhas['anos_validos']}
   • Anos sem dados: {analise_falhas['anos_faltantes']}
   • Anos com precipitação zero: {analise_falhas['anos_zero_count']}
   • Cobertura temporal: {analise_falhas['percentual_cobertura']:.1f}%
   • Percentual de zeros: {analise_falhas['percentual_zeros']:.1f}%

🎯 QUALIDADE DA SÉRIE: {analise_falhas['qualidade']}

❌ PROBLEMAS IDENTIFICADOS:
   • Maior período sem dados: {analise_falhas['maior_gap']} anos consecutivos
   • Maior sequência de zeros: {analise_falhas['maior_sequencia_zero']} anos consecutivos
   • Número de gaps: {len(analise_falhas['periodos_sem_dados'])}
   • Número de sequências zero: {len(analise_falhas['periodos_zero'])}

🔍 PERÍODOS SEM DADOS:"""

        for periodo in analise_falhas['periodos_sem_dados']:
            if periodo['duracao'] >= 3:  # Mostrar apenas gaps significativos
                relatorio += f"\n   • {periodo['inicio']}-{periodo['fim']} ({periodo['duracao']} anos)"
        
        relatorio += "\n\n🔍 PERÍODOS COM ZEROS CONSECUTIVOS:"
        for periodo in analise_falhas['periodos_zero']:
            if periodo['duracao'] >= 5:  # Mostrar apenas sequências significativas
                relatorio += f"\n   • {periodo['inicio']}-{periodo['fim']} ({periodo['duracao']} anos)"
        
        return relatorio


def criar_dashboard_falhas():
    """Cria dashboard Streamlit para análise de falhas"""
    
    st.markdown("## 🔍 Análise de Falhas em Dados Meteorológicos")
    
    # Inicializar detector
    detector = DetectorFalhas()
    
    # Input da estação
    estacao_id = st.text_input(
        "🏠 ID da Estação", 
        value="AG000060590",
        help="Digite o ID da estação para analisar falhas"
    )
    
    # Mostrar informações do país se estação for válida
    if estacao_id and len(estacao_id) >= 2:
        prefixo, nome_pais, emoji_bandeira = identificar_pais_estacao(estacao_id)
        st.markdown(f"**🌍 País:** {emoji_bandeira} **{nome_pais}** (Prefixo: {prefixo})")
        st.markdown(f"**🎯 Estação:** `{estacao_id}`")
    
    if st.button("🔍 Analisar Falhas") and estacao_id:
        
        with st.spinner(f"Analisando falhas da estação {estacao_id}..."):
            
            # Realizar análise
            analise = detector.analisar_falhas_estacao(estacao_id)
            
            if analise:
                # Métricas principais
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric(
                        "📊 Cobertura", 
                        f"{analise['percentual_cobertura']:.1f}%",
                        delta=f"{analise['anos_validos']} de {analise['anos_esperados']} anos"
                    )
                
                with col2:
                    st.metric(
                        "🏆 Qualidade", 
                        analise['qualidade'],
                        delta=f"Gap máximo: {analise['maior_gap']} anos"
                    )
                
                with col3:
                    st.metric(
                        "❌ Anos Faltantes", 
                        analise['anos_faltantes'],
                        delta=f"{analise['percentual_cobertura']:.1f}% dados"
                    )
                
                with col4:
                    st.metric(
                        "⭕ Anos Zero", 
                        analise['anos_zero_count'],
                        delta=f"{analise['percentual_zeros']:.1f}% zeros"
                    )
                
                # Gráfico de falhas
                st.markdown("### 📈 Visualização da Série Temporal")
                fig = detector.gerar_grafico_falhas_estacao(analise)
                if fig:
                    st.plotly_chart(fig, use_container_width=True)
                
                # Relatório detalhado
                st.markdown("### 📋 Relatório Detalhado")
                relatorio = detector.gerar_relatorio_falhas(analise)
                st.text(relatorio)
                
                # Informações técnicas (expansível)
                with st.expander("🔧 Informações Técnicas"):
                    st.json({
                        "periodos_sem_dados": analise['periodos_sem_dados'],
                        "periodos_zero": analise['periodos_zero'],
                        "anos_com_dados": len(analise['anos_com_dados']),
                        "anos_sem_dados": len(analise['anos_sem_dados'])
                    })
            
            else:
                st.error(f"❌ Não foi possível analisar a estação {estacao_id}")
                st.info("Verifique se o ID da estação está correto e se o arquivo .dly existe")


if __name__ == "__main__":
    # Teste básico do módulo
    detector = DetectorFalhas()
    analise = detector.analisar_falhas_estacao("AG000060590")
    
    if analise:
        print("✅ Módulo de detecção de falhas funcionando!")
        print(f"Estação: {analise['estacao_id']}")
        print(f"Qualidade: {analise['qualidade']}")
        print(f"Cobertura: {analise['percentual_cobertura']:.1f}%")
    else:
        print("❌ Erro no módulo de detecção de falhas")


from flask import Flask, render_template, jsonify, request
import pandas as pd
import os
import requests
import time as time_module
from threading import Thread
from datetime import datetime, timedelta # Adicionado timedelta
import webbrowser
import hashlib
import sys
import logging

# Configura logging
logging.basicConfig(filename='app.log', level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# === CONFIGURAÇÕES ===
app = Flask(__name__)
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EXCEL_PATH = os.path.join(BASE_DIR, 'dados', 'Planilha logistica.xlsx')

# Certifica que a pasta 'dados' existe
os.makedirs(os.path.dirname(EXCEL_PATH), exist_ok=True)
logging.info(f"Diretório base: {BASE_DIR}")
logging.info(f"Caminho do Excel: {EXCEL_PATH}")

# IDs do Google Drive
GOOGLE_DRIVE_FILE_ID = '1-E-r61C-jYXrcLueJyBPosgUbjZMMEBy'
GOOGLE_DRIVE_URL = f'https://drive.google.com/uc?export=download&id={GOOGLE_DRIVE_FILE_ID}'

# Dicionário global para armazenar os dados do dashboard
dados_dashboard = {}
dados_completos_df = pd.DataFrame()

# -----------------------------------------------------------------------------
# ⚠️ 1. MAPA DE COLUNAS DEFINITIVO (Baseado na aba Dashboard e seus indicadores)
# -----------------------------------------------------------------------------
# Os nomes à esquerda são os esperados pelo código. Os nomes à direita DEVERÃO
# ser os nomes exatos das colunas do seu Excel.
COLUNAS_MAP = {
    'Pedidos Faturados': 'Pedidos faturados',
    'Itens Bipados': 'Itens Bipados',
    'Faturamento': 'Faturamento',
    'Meta Faturamento': 'Meta Faturamento',  # <--- NOVA COLUNA ADICIONADA
    'Taxa Ocupação': 'Taxa Ocup',
    'IQE Estoque': 'IQE',
    'Pedidos Separados': 'Pedidos separados',
    'Itens Faturados': 'Itens Faturados',
    'Pedidos Bipados HH': 'Pedidos Bipados Hora-Homem',
    'Pedidos Omni': 'Pedidos Omni',
    'Pedidos Revendedor': 'Pedidos revendedor',
    'Pedidos Bipados Hora': 'Pedidos Bipados Hora',
    'Recado': 'Recado',
}

# Cidades detectadas na sua planilha (usadas para ranking)
CIDADES_COLUNAS = [
    'Itapetinga', 'Macarani', 'Maiquinique', 'Itambé', 
    'Itarantim', 'Caatiba', 'Potiraguá'
]
# -----------------------------------------------------------------------------


# === FUNÇÕES ===
def baixar_planilha_drive():
    """Baixa a planilha do Google Drive."""
    try:
        logging.info(f"Tentando baixar planilha de: {GOOGLE_DRIVE_URL}")
        response = requests.get(GOOGLE_DRIVE_URL)
        logging.info(f"Status da requisição: {response.status_code}")
        if response.status_code == 200:
            with open(EXCEL_PATH, 'wb') as f:
                f.write(response.content)
            logging.info("Planilha baixada com sucesso.")
        else:
            logging.error(f"Erro ao baixar planilha: {response.status_code}")
    except Exception as e:
        logging.error(f"Erro ao baixar planilha: {str(e)}")

def processar_dados_completos():
    """Lê a planilha e armazena os dados completos no DataFrame global."""
    global dados_completos_df
    try:
        if not os.path.exists(EXCEL_PATH):
            logging.info(f"Arquivo não encontrado em {EXCEL_PATH}. Baixando...")
            baixar_planilha_drive()
        
        logging.info(f"Tentando ler o arquivo: {EXCEL_PATH}")
        # Lendo a aba "Dashboard"
        df = pd.read_excel(EXCEL_PATH, sheet_name="Faturamento")
        df.columns = df.columns.str.strip()
        
        # 1. Pré-processamento e Padronização
        df_padronizado = pd.DataFrame()
        
        # Coluna Data (Essencial)
        if 'Data' not in df.columns:
            logging.error("Erro: Coluna 'Data' não encontrada na planilha. Verifique se o nome está correto.")
            dados_completos_df = pd.DataFrame()
            return
            
        df_padronizado['Data'] = pd.to_datetime(df['Data'], errors='coerce').dt.normalize()
        df_padronizado = df_padronizado.dropna(subset=['Data'])
        df = df.loc[df_padronizado.index].fillna(0) # Aplica filtro de data no DF original
        
        # Mapeamento de métricas
        for nome_padrao, nome_excel in COLUNAS_MAP.items():
            if nome_excel in df.columns:
                valores = df[nome_excel]
                
                # Se for texto (provavelmente número formatado ou moeda), limpa antes de converter
                if valores.dtype == 'object':
                    valores = valores.astype(str).str.replace('R$', '', regex=False)\
                                                 .str.replace('.', '', regex=False)\
                                                 .str.replace(',', '.', regex=False)\
                                                 .str.strip()
                
                # Converte para numérico, tratando erros
                df_padronizado[nome_padrao] = pd.to_numeric(valores, errors='coerce').fillna(0)
            else:
                df_padronizado[nome_padrao] = 0
                logging.warning(f"⚠️ Coluna '{nome_excel}' (esperada como '{nome_padrao}') não encontrada.")

        # Mapeamento de Cidades
        for cidade_col in CIDADES_COLUNAS:
            if cidade_col in df.columns:
                df_padronizado[cidade_col] = pd.to_numeric(df[cidade_col], errors='coerce').fillna(0)
            else:
                df_padronizado[cidade_col] = 0
                logging.warning(f"⚠️ Coluna de cidade '{cidade_col}' não encontrada.")
                
        # Adiciona coluna Separador (para manter a estrutura do ranking de divergências, mesmo que seja 'Não Aplicável')
        df_padronizado['Separador'] = 'Não Aplicável'
        
        dados_completos_df = df_padronizado.copy()
        logging.info("Dados completos da planilha carregados e padronizados com sucesso.")
        
    except FileNotFoundError:
        logging.error("Erro: Planilha não encontrada após a tentativa de download.")
    except Exception as e:
        logging.error(f"Erro ao processar dados da planilha: {str(e)}")

def get_divergencias_ranking_from_sheet(data_inicio, data_fim):
    try:
        df_div = pd.read_excel(EXCEL_PATH, sheet_name="Divergências")
        df_div['Data'] = pd.to_datetime(df_div['Data'], errors='coerce')
        # Filtra pelo período
        df_div = df_div[(df_div['Data'] >= data_inicio) & (df_div['Data'] <= data_fim)]
        # Soma por separador (todas as colunas exceto 'Data')
        separadores = [col for col in df_div.columns if col != "Data"]
        ranking = []
        for sep in separadores:
            total = pd.to_numeric(df_div[sep], errors='coerce').fillna(0).sum()
            if total > 0:
                ranking.append({"nome": sep, "valor": int(total)})
        ranking = sorted(ranking, key=lambda x: x["valor"], reverse=True)
        return ranking[:6]  # Apenas os 4 primeiros
    except Exception as e:
        logging.error(f"Erro ao processar divergências por separador: {str(e)}")
        return []
    

def get_total_divergencias_from_sheet(data_inicio, data_fim):
    """Soma todas as divergências da aba 'Divergências' para o período."""
    try:
        df_div = pd.read_excel(EXCEL_PATH, sheet_name="Divergências")
        df_div['Data'] = pd.to_datetime(df_div['Data'], errors='coerce')
        
        # Filtra pelo período
        df_div = df_div[(df_div['Data'] >= data_inicio) & (df_div['Data'] <= data_fim)]
        
        # Identifica as colunas dos separadores (todas exceto 'Data')
        separadores = [col for col in df_div.columns if col != "Data"]
        
        # Soma todos os valores de todas as colunas de separadores
        total_geral = 0
        for sep in separadores:
            total_geral += pd.to_numeric(df_div[sep], errors='coerce').fillna(0).sum()
            
        return int(total_geral)
    except Exception as e:
        logging.error(f"Erro ao calcular total de divergências da planilha: {str(e)}")
        return 0

def atualizar_periodicamente(intervalo=20):
    """Atualiza os dados em segundo plano."""
    while True:
        logging.info("Iniciando atualização periódica...")
        baixar_planilha_drive()
        processar_dados_completos()
        logging.info("Atualização concluída. Aguardando próximo ciclo.")
        time_module.sleep(intervalo)

# === ROTAS ===
@app.route('/')
def index():
    """Renderiza a página inicial do dashboard."""
    return render_template('index.html')

@app.route('/dados')
def get_dados():
    """Retorna os dados do dashboard em formato JSON, com filtro de período dinâmico."""
    global dados_completos_df
    if dados_completos_df.empty:
        # ... (Mantém o retorno de dados vazios em caso de DF vazio)
        # ...
        logging.warning("DataFrame principal vazio. Retornando dados zerados.")
        return jsonify({
            'taxa_ocupacao': 0, 'iqe_estoque': 0, 'pedidos_faturados_dia': 0,
            'pedidos_separados': [], 'itens_faturados': [], 'pedidos_bipados_hora_homem': [],
            'pedidos_faturados_omni': 0, 'pedidos_faturados_revendedor': 0,
            'rotulos_grafico': [], 'recado': 'Nenhum dado para este período.',
            'itens_bipados': 0, 'divergencia_separacao': 0,
            'ultima_atualizacao': '',
            'cidades_por_dia': [],
            'Pedidos Bipados Hora': 'sum',
        })
        
    df_filtrado = dados_completos_df.copy()
    
    # Parâmetros de filtro
    periodo_selecionado = request.args.get('periodo')
    ano_selecionado = request.args.get('ano', type=int) # NOVO
    mes_selecionado = request.args.get('mes', type=int) # NOVO

    data_maxima_disponivel = dados_completos_df['Data'].max().normalize()
    data_inicio_filtro = None
    data_fim_filtro = data_maxima_disponivel

    logging.info(f"Filtros aplicados - Período: {periodo_selecionado}, Ano: {ano_selecionado}, Mês: {mes_selecionado}")

    # --- LÓGICA DE FILTRO ---
    if periodo_selecionado:
        dias = int(periodo_selecionado)
        data_inicio_filtro = data_maxima_disponivel - timedelta(days=dias - 1)
        
    elif ano_selecionado:
        # Filtro por ano e opcionalmente por mês
        if mes_selecionado:
            # Filtro por mês específico dentro do ano
            data_inicio_filtro = datetime(ano_selecionado, mes_selecionado, 1)
            # Calcula o último dia do mês
            proximo_mes = data_inicio_filtro.replace(day=28) + timedelta(days=4)
            data_fim_filtro = proximo_mes - timedelta(days=proximo_mes.day)
        else:
            # Filtro pelo ano inteiro
            data_inicio_filtro = datetime(ano_selecionado, 1, 1)
            data_fim_filtro = datetime(ano_selecionado, 12, 31)
    else:
        # Filtro Padrão (Últimos 30 dias)
        data_inicio_filtro = data_maxima_disponivel - timedelta(days=29)

    # Aplica o filtro de Data
    if data_inicio_filtro and data_fim_filtro:
        df_filtrado = dados_completos_df[
            (dados_completos_df['Data'] >= data_inicio_filtro) & 
            (dados_completos_df['Data'] <= data_fim_filtro)
        ]

    if df_filtrado.empty:
        logging.warning("Nenhum dado encontrado para o período selecionado após filtros.")
        # Retorno de dados vazios em caso de DF vazio
        return jsonify({
            'taxa_ocupacao': 0, 'iqe_estoque': 0, 'pedidos_faturados_dia': 0,
            'pedidos_separados': [], 'itens_faturados': [], 'pedidos_bipados_hora_homem': [],
            'pedidos_faturados_omni': 0, 'pedidos_faturados_revendedor': 0,
            'rotulos_grafico': [], 'recado': 'Nenhum dado para este período.',
            'itens_bipados': 0, 'divergencia_separacao': 0,
            'ultima_atualizacao': '',
            'cidades_por_dia': [],
            'divergencias_ranking': []
        })

    # --- AGREGAÇÃO E CÁLCULO DAS MÉTRICAS ---
    
    # 1. Indicadores Card (Soma ou Média)
    pedidos_faturados_dia_total = df_filtrado['Pedidos Faturados'].sum()
    pedidos_separados_total = df_filtrado['Pedidos Separados'].sum()
    itens_bipados_total = df_filtrado['Itens Bipados'].sum()
    divergencia_separacao_total = get_total_divergencias_from_sheet(data_inicio_filtro, data_fim_filtro)
    
    taxa_ocupacao_media = df_filtrado['Taxa Ocupação'].mean() 
    iqe_estoque_media = df_filtrado['IQE Estoque'].mean() 

    percentual_faturamento = 0.0
    
    # Verifica se as colunas existem nos dados completos
    if 'Faturamento' in dados_completos_df.columns and 'Meta Faturamento' in dados_completos_df.columns:
        
        # 1. Identifica o mês de referência (baseado na data final do filtro)
        # Converte a string da data final para um objeto datetime para extrair o mês/ano
        data_referencia = pd.to_datetime(data_fim_filtro)
        mes_ref = data_referencia.month
        ano_ref = data_referencia.year
        
        # 2. Puxa TODOS os dados daquele mês específico do dataframe ORIGINAL (ignorando o filtro de dias)
        df_mes_inteiro = dados_completos_df[
            (dados_completos_df['Data'].dt.month == mes_ref) & 
            (dados_completos_df['Data'].dt.year == ano_ref)
        ].copy()

        if not df_mes_inteiro.empty:
            
            # 3. Como os dados já foram limpos no carregamento, basta somar direto
            soma_faturamento_mes = float(df_mes_inteiro['Faturamento'].sum())
            
            # 4. Encontra a Meta definida no mês
            # Filtra apenas os dias onde a meta foi preenchida com um valor maior que zero
            metas_validas = df_mes_inteiro[df_mes_inteiro['Meta Faturamento'] > 0]['Meta Faturamento']
            
            if not metas_validas.empty:
                # Pega a meta preenchida. Usar max() é mais seguro caso existam lançamentos repetidos ou o dia 1 esteja zerado.
                meta_do_mes = float(metas_validas.max()) 
                
                # 5. Calcula o progresso final
                if meta_do_mes > 0:
                    percentual_faturamento = float((soma_faturamento_mes / meta_do_mes) * 100)
            else:
                logging.warning(f"Nenhuma meta de faturamento definida no mês {mes_ref}/{ano_ref}.")

    # 2. Agregação Diária (Para gráficos)
    agregado_dia = df_filtrado.groupby('Data').agg({
        'Pedidos Separados': 'sum',
        'Itens Faturados': 'sum',
        'Pedidos Bipados HH': 'mean', # Média do indicador H-H por dia
        'Pedidos Faturados': 'sum',
        'Pedidos Bipados Hora': 'sum'
    }).reset_index()
    
    # 3. Gráfico de Pizza (Omni vs Revendedor)
    pedidos_omni = df_filtrado['Pedidos Omni'].sum()
    pedidos_revendedor = df_filtrado['Pedidos Revendedor'].sum()

    # 4. Ranking de Cidades
    cidades_valores = {cidade: float(df_filtrado[cidade].sum()) for cidade in CIDADES_COLUNAS}
    cidades_ordenadas = sorted(cidades_valores.items(), key=lambda x: x[1], reverse=True)
    cidades_por_dia = [{'cidade': c, 'valor': int(v)} for c, v in cidades_ordenadas if v > 0]
    
    ultima_modificacao_timestamp = os.path.getmtime(EXCEL_PATH)
    ultima_atualizacao = datetime.fromtimestamp(ultima_modificacao_timestamp).strftime('%d/%m/%Y %H:%M:%S')
    
    # Recado: Pega a última linha válida para o recado, ou um valor padrão
    recado_atual = df_filtrado['Recado'].iloc[-1] if not df_filtrado.empty else 'Dashboard em funcionamento.'
    
    divergencias_ranking = get_divergencias_ranking_from_sheet(data_inicio_filtro, data_fim_filtro)

    dados_filtrados = {
        # Indicadores principais
        'percentual_faturamento': int(percentual_faturamento), # <-- Atualizado
        'taxa_ocupacao': round(taxa_ocupacao_media, 2),
        'iqe_estoque': round(iqe_estoque_media, 2),
        'pedidos_faturados_dia': int(pedidos_faturados_dia_total),
        'pedidos_separados': int(pedidos_separados_total), 
        'itens_bipados': int(itens_bipados_total),
        'divergencia_separacao': int(divergencia_separacao_total),
        
        # Gráficos (Listas)
        'pedidos_separados_array': [int(v) for v in agregado_dia['Pedidos Separados'].tolist()], # Lista para o gráfico
        'itens_faturados': [int(v) for v in agregado_dia['Itens Faturados'].tolist()],
        'pedidos_bipados_hora_homem': [round(v, 2) for v in agregado_dia['Pedidos Bipados HH'].tolist()],
        'pedidos_faturados_dia_array': [int(v) for v in agregado_dia['Pedidos Faturados'].tolist()],
        'pedidos_bipados_hora_array': [int(v) for v in agregado_dia['Pedidos Bipados Hora'].tolist()],

        # Gráfico de Pizza
        'pedidos_faturados_omni': int(pedidos_omni),
        'pedidos_faturados_revendedor': int(pedidos_revendedor),
        
        # Rankings e Labels
        'rotulos_grafico': agregado_dia['Data'].dt.strftime('%d/%m').tolist(),
        'recado': str(recado_atual),
        'ultima_atualizacao': ultima_atualizacao,
        'cidades_por_dia': cidades_por_dia,
        'divergencias_ranking': divergencias_ranking
    }

    logging.info(f"Dados retornados com sucesso para a rota /dados. Total de dias: {len(agregado_dia)}")
    return jsonify(dados_filtrados)

@app.route('/api/entregas_por_mes', methods=['GET'])
def entregas_por_mes():
    try:
        df = pd.read_excel(EXCEL_PATH, sheet_name="Entregas")
        df['Data'] = pd.to_datetime(df['Data'], errors='coerce')
        df = df.dropna(subset=['Data', 'Entregas'])
        # Agrupa por ano e mês, somando as entregas
        df['AnoMes'] = df['Data'].dt.to_period('M')
        entregas_mes = df.groupby('AnoMes')['Entregas'].sum().reset_index()
        # Ordena do mais recente para o mais antigo e pega os últimos 4 meses
        entregas_mes = entregas_mes.sort_values('AnoMes', ascending=False).head(4)
        entregas_mes = entregas_mes.sort_values('AnoMes')  # Para exibir do mais antigo ao mais recente
        labels = entregas_mes['AnoMes'].dt.strftime('%b/%Y').tolist()
        valores = entregas_mes['Entregas'].astype(int).tolist()
        return jsonify({'labels': labels, 'valores': valores})
    except Exception as e:
        print("Erro ao processar entregas por mês:", e)
        return jsonify({'labels': [], 'valores': []})
    
@app.route('/meses')
def get_meses():
    """Retorna a lista de meses únicos para um ano selecionado."""
    ano_selecionado = request.args.get('ano', type=int)
    if not ano_selecionado or dados_completos_df.empty:
        return jsonify([])
    
    df_filtrado = dados_completos_df[dados_completos_df['Data'].dt.year == ano_selecionado]
    meses_unicos = sorted(df_filtrado['Data'].dt.month.unique().tolist())
    return jsonify(meses_unicos)

@app.route('/anos')
def get_anos():
    """Retorna a lista de anos únicos disponíveis."""
    if dados_completos_df.empty:
        return jsonify([])
    anos_unicos = sorted(dados_completos_df['Data'].dt.year.unique().tolist(), reverse=True)
    return jsonify(anos_unicos)
        
    # CORREÇÃO CRÍTICA: Filtra por Ano-Mês (YYYY-MM)
    df_filtrado = dados_completos_df[dados_completos_df['Data'].dt.strftime('%Y-%m') == mes_selecionado]
    
    dias_unicos = df_filtrado['Data'].dt.strftime('%Y-%m-%d').unique().tolist()
    logging.info(f"Dias retornados para o mês {mes_selecionado}: {dias_unicos}")
    return jsonify(dias_unicos)

# === INICIALIZAÇÃO ===
if __name__ == '__main__':
    # Carrega os dados imediatamente na inicialização
    logging.info("Iniciando carregamento inicial dos dados...")
    processar_dados_completos()
    
    # Define a URL do dashboard
    url = "http://127.0.0.1:5000/"
    
    # Função para abrir o navegador
    def open_browser():
        time_module.sleep(1)
        try:
            # Opção de abrir em nova aba
            webbrowser.open_new_tab(url)
            logging.info("Dashboard aberto no navegador.")
        except Exception as e:
            logging.error(f"Não foi possível abrir o navegador: {str(e)}")

    # Inicia a thread de atualização periódica
    thread_atualizacao = Thread(target=atualizar_periodicamente)
    thread_atualizacao.daemon = True
    thread_atualizacao.start()
    
    # Inicia a thread para abrir o navegador
    browser_thread = Thread(target=open_browser)
    browser_thread.start()
    
    # Inicia o servidor Flask
    logging.info("Iniciando servidor Flask...")
    app.run(debug=True, use_reloader=False)
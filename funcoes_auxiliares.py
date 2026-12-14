
import warnings
import pandas as pd
import numpy as np
import operator

OPERADORES = {
    '<': operator.lt,
    '>': operator.gt,
    '<=': operator.le,
    '>=': operator.ge,
}

# ////////////////////////////////////////////////////////////////////
#       Comparacao
# ////////////////////////////////////////////////////////////////////
def fn_comparacao_satisfeita(p_parametros, p_operador):
  valor_1, valor_2 = p_parametros[0], p_parametros[1]

  if p_operador not in OPERADORES:
    raise ValueError(f"Operador inválido: {p_operador}")

  return bool(OPERADORES[p_operador](valor_1, valor_2))

def fn_condicao_atendida():
  return True

# Desativa avisos de atualizações futuras (FutureWarning) para limpar o output
warnings.simplefilter(action='ignore', category=FutureWarning)
pd.options.mode.chained_assignment = None

def fn_executar_funcao(fn, *args, **kwargs):
  return fn(*args, **kwargs)


# ----------------------------------------------------------------------------------
# RELATORIO DETALHADO DE DESEMPENHO
# recebe dataframe coma as operacoes executadas e
# retorna as operações e métricas para avaliar o desempenho
# ---------------------Exemplo------------------------------------------------------
import numpy as np
import pandas as pd


def fn_relat_detalhado_desempenho(df_operacoes):
    df_ops = df_operacoes.copy()

    if df_ops.empty:
        return df_ops, 0.0, 0.0, 0.0

    dt_compra_dt = pd.to_datetime(df_ops["Data Compra"], format="%d/%m/%Y")
    dt_venda_dt = pd.to_datetime(df_ops["Data Venda"], format="%d/%m/%Y")

    df_ops["Valor Compra"] = df_ops["Valor Compra"].astype(float)
    df_ops["Valor Venda"] = df_ops["Valor Venda"].astype(float)
    df_ops["Dias Aplicados"] = (dt_venda_dt - dt_compra_dt).dt.days.clip(lower=0)

    df_ops["Resultado (R$)"] = (df_ops["Valor Venda"] - df_ops["Valor Compra"]).round(2)
    df_ops["Retorno (%)"] = ((df_ops["Valor Venda"] / df_ops["Valor Compra"] - 1) * 100).round(2)

    # Retorno acumulado composto (juros compostos)
    fatores = (df_ops["Retorno (%)"] / 100) + 1
    df_ops["Retorno Acumulado (%)"] = ((fatores.cumprod() - 1) * 100).round(2)

    fator_acumulado_total = float(fatores.prod())
    retorno_acumulado_final = round((fator_acumulado_total - 1) * 100, 2)

    # Soma apenas dos dias em que houve posição aberta
    dias_totais_aplicados = int(df_ops["Dias Aplicados"].sum())
    anos_aplicados = dias_totais_aplicados / 365.25

    if anos_aplicados > 0 and fator_acumulado_total > 0:
        cagr = round(((fator_acumulado_total ** (1 / anos_aplicados)) - 1) * 100, 2)
    else:
        cagr = 0.0

  # Frequência anual baseada no intervalo entre o início da estratégia e a data atual
    qtd_media_ops_ano = round(len(df_ops) / anos_estrategia, 2)   

    return df_ops, retorno_acumulado_final, cagr, qtd_media_ops_ano

# -------------------- FORMATA COLUNAS   ------------------------------------------
# renomeia e filtra colunas que vieram da Base de Dados bruta para rodar na Simulação
# ----------------------------------------------------------------------------------
def fn_fmt_colunas_para_simulacao(df_ativo, p_ajustado):
  df_local = df_ativo.copy()
  if p_ajustado:
    df_local.rename(columns={'Abertura_ajust': 'Abertura'}, inplace=True)
    df_local.rename(columns={'Fechamento_ajust': 'Fechamento'}, inplace=True)
    df_local.rename(columns={'Maxima_ajust': 'Maxima'}, inplace=True)
    df_local.rename(columns={'Minima_ajust': 'Minima'}, inplace=True)
    df_local = df_local.drop(columns=['Abertura_orig','Fechamento_orig','Maxima_orig','Minima_orig'])
  else:
    df_local.rename(columns={'Abertura_orig': 'Abertura'}, inplace=True)
    df_local.rename(columns={'Fechamento_orig': 'Fechamento'}, inplace=True)
    df_local.rename(columns={'Maxima_orig': 'Maxima'}, inplace=True)
    df_local.rename(columns={'Minima_orig': 'Minima'}, inplace=True)
    df_local = df_local.drop(columns=['Abertura_ajust','Fechamento_ajust','Maxima_ajust','Minima_ajust'])
  return df_local

# ----------------------------------------------------------------------------------
# PLOTA RETORNO ACUMULADO x BOVA11
# Entrada: operações simuladas
# Saída: grafico exibindo o retoro do ativo versus o retorno de BOVA11
# ---------------------Exemplo------------------------------------------------------
# ATIVO, PARAMETROS_BASE_DADOS,DT_INICIO_ESTRATEGIA,QT_DIAS_AGUARD_COMPRA = 'BBDC4', [15,1.5], '2023-02-01', 2

# df_ativo = df_dados_historicos_formatado[df_dados_historicos_formatado['Ativo']==ATIVO].copy()
# df_ativo = df_ativo[df_ativo['Data'] >= DT_INICIO_ESTRATEGIA]
# df_ops = fn_fechou_fora_dentro_saida_mm(df_ativo, PARAMETROS_BASE_DADOS, QT_DIAS_AGUARD_COMPRA)
# df_desempenho, retorno_acumulado_final, qtd_media_ops_ano, ret_acumulado_medio_ano = fn_relat_detalhado_desempenho(df_ops)
# plotar_retorno_acumulado(df_ops)

import numpy as np
import pandas as pd

def fn_relat_detalhado_desempenho(df_operacoes):
    df_ops = df_operacoes.copy()

    if df_ops.empty:
        return df_ops, 0.0, 0.0, 0.0

    dt_compra_dt = pd.to_datetime(df_ops["Data Compra"], format="%d/%m/%Y")
    dt_venda_dt = pd.to_datetime(df_ops["Data Venda"], format="%d/%m/%Y")

    df_ops["Valor Compra"] = df_ops["Valor Compra"].astype(float)
    df_ops["Valor Venda"] = df_ops["Valor Venda"].astype(float)
    df_ops["Resultado (R$)"] = (df_ops["Valor Venda"] - df_ops["Valor Compra"]).round(2)
    df_ops["Retorno (%)"] = ((df_ops["Valor Venda"] / df_ops["Valor Compra"] - 1) * 100).round(2)

    # Retorno acumulado composto (juros compostos)
    fatores = (df_ops["Retorno (%)"] / 100) + 1
    df_ops["Retorno Acumulado (%)"] = ((fatores.cumprod() - 1) * 100).round(2)

    fator_acumulado_total = float(fatores.prod())
    retorno_acumulado_final = round((fator_acumulado_total - 1) * 100, 2)

    # Período da primeira compra até a data atual para CAGR e média anual de operações
    dt_inicio_estrategia = dt_compra_dt.min().normalize()
    data_atual = pd.Timestamp.today().normalize()
    anos_estrategia = (data_atual - dt_inicio_estrategia).days / 365.25

    if anos_estrategia <= 0:
        anos_estrategia = 1.0

    if fator_acumulado_total > 0:
        retorno_medio_anual = round(((fator_acumulado_total ** (1 / anos_estrategia)) - 1) * 100, 2)
    else:
        retorno_medio_anual = 0.0

    qtd_media_ops_ano = round(len(df_ops) / anos_estrategia, 2)

    return df_ops, retorno_acumulado_final, retorno_medio_anual, qtd_media_ops_ano

  # ----------------------------------------------------------------------------------
# PLOTA RETORNO ACUMULADO x BOVA11
# Entrada: operações simuladas
# Saída: grafico exibindo o retoro do ativo versus o retorno de BOVA11
# ---------------------Exemplo------------------------------------------------------
# ATIVO, PARAMETROS_BASE_DADOS,DT_INICIO_ESTRATEGIA,QT_DIAS_AGUARD_COMPRA = 'BBDC4', [15,1.5], '2023-02-01', 2

# df_ativo = df_dados_historicos_formatado[df_dados_historicos_formatado['Ativo']==ATIVO].copy()
# df_ativo = df_ativo[df_ativo['Data'] >= DT_INICIO_ESTRATEGIA]
# df_ops = fn_fechou_fora_dentro_saida_mm(df_ativo, PARAMETROS_BASE_DADOS, QT_DIAS_AGUARD_COMPRA)
# df_desempenho, retorno_acumulado_final, qtd_media_ops_ano, ret_acumulado_medio_ano = fn_relat_detalhado_desempenho(df_ops)
# plotar_retorno_acumulado(df_ops)

import matplotlib.pyplot as plt
import pandas as pd
import yfinance as yf

def plotar_retorno_acumulado(df_ops):
    # Copia o DataFrame de operações
    df = df_ops.copy()
    df['Data Venda'] = pd.to_datetime(df['Data Venda'], format='%d/%m/%Y')
    df = df.sort_values('Data Venda')

    # Determina a data de início e fim com base nas operações reais
    data_inicio = df['Data Venda'].min()
    data_fim = df['Data Venda'].max()

    # Baixa dados do BOVA11 para o mesmo período
    try:
        bova = yf.download('BOVA11.SA', start=data_inicio, end=data_fim + pd.Timedelta(days=1))
        bova = bova.reset_index()
        bova['Data'] = pd.to_datetime(bova['Date']).dt.tz_localize(None)
        # Calcula o retorno acumulado de BOVA11
        # Se as colunas forem MultiIndex devido ao yfinance, ajusta a seleção
        col_fechamento = ('Close', 'BOVA11.SA') if isinstance(bova.columns, pd.MultiIndex) else 'Close'
        preco_inicial = bova[col_fechamento].iloc[0]
        bova['Retorno Acumulado BOVA11 (%)'] = ((bova[col_fechamento] / preco_inicial) - 1) * 100
    except Exception as e:
        print(f"Erro ao baixar dados do BOVA11: {e}")
        bova = pd.DataFrame()

    # Plota o gráfico
    plt.figure(figsize=(12, 6))

    # Linha da Estratégia
    plt.plot(df['Data Venda'], df['Retorno Acumulado (%)'], marker='o', linestyle='-', color='tab:blue', label='Estratégia (Retorno Acumulado %)')

    # Linha do BOVA11 (se baixado com sucesso)
    if not bova.empty:
        plt.plot(bova['Data'], bova['Retorno Acumulado BOVA11 (%)'], linestyle='--', color='tab:orange', label='BOVA11 (Retorno Acumulado %)')

    plt.title('Evolução do Retorno Acumulado: Estratégia vs BOVA11', fontsize=14, fontweight='bold')
    plt.xlabel('Data', fontsize=12)
    plt.ylabel('Retorno Acumulado (%)', fontsize=12)
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend(fontsize=10)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

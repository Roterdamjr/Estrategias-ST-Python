
import warnings
import yfinance as yf
import pandas as pd
# -------------------- BUSCA DADOS HISTÓRICOS E AJUSTADOS ----------------------
# Descrição: Carrega base_dados com as cotações históricas ajustadas
# e não ajustadas
# de uma lista de ativos a partir de uma data de corte
# ------------------------------------------------------------------------------
def fn_download_dados_yfinance(p_ativo, p_dt_inicio,p_auto_adjust):
  print('Baixando...'+p_ativo)
  df_dados = yf.download(p_ativo, start=p_dt_inicio, progress=False, auto_adjust=p_auto_adjust)

  if isinstance(df_dados.columns, pd.MultiIndex):
      df_dados.columns = df_dados.columns.droplevel('Ticker')

  df_dados = df_dados.reset_index()
  df_dados['Date'] = df_dados['Date'].dt.tz_localize(None)
  df_dados['Ativo'] = p_ativo.replace('.SA', '')
  df_dados.rename(columns={'Date': 'Data'}, inplace=True)

  return df_dados

def fn_dados_historicos_b3(ativos, dt_inicio):
  warnings.filterwarnings("ignore", category=FutureWarning, message=".*YF.download\\(\\) has changed argument auto_adjust.*")

  lista_dfs_ajust, lista_dfs_orig = [], []

  for ativo in ativos:
    lista_dfs_ajust.append(fn_download_dados_yfinance(ativo,dt_inicio,True))
    lista_dfs_orig.append(fn_download_dados_yfinance(ativo,dt_inicio,False))

  # Combina todos os dados em um único DataFrame
  df_dados_ajust = pd.concat(lista_dfs_ajust, ignore_index=True)
  df_dados_ajust.rename(columns={'Close': 'Fechamento_ajust'}, inplace=True)
  df_dados_ajust.rename(columns={'High': 'Maxima_ajust'}, inplace=True)
  df_dados_ajust.rename(columns={'Low': 'Minima_ajust'}, inplace=True)
  df_dados_ajust.rename(columns={'Open': 'Abertura_ajust'}, inplace=True)
  df_dados_ajust['Abertura_Dia_Seguinte_Ajust'] = (
      df_dados_ajust.groupby('Ativo')['Abertura_ajust'].shift(-1).round(2)
  )

  df_dados_orig = pd.concat(lista_dfs_orig, ignore_index=True)
  df_dados_orig.rename(columns={'Close': 'Fechamento_orig'}, inplace=True)
  df_dados_orig.rename(columns={'High': 'Maxima_orig'}, inplace=True)
  df_dados_orig.rename(columns={'Low': 'Minima_orig'}, inplace=True)
  df_dados_orig.rename(columns={'Open': 'Abertura_orig'}, inplace=True)
  df_dados_orig['Abertura_Dia_Seguinte_Orig'] = (
      df_dados_orig.groupby('Ativo')['Abertura_orig'].shift(-1).round(2)
  )

  cols_ajust = ['Ativo', 'Data', 'Abertura_ajust', 'Fechamento_ajust', 'Maxima_ajust', 'Minima_ajust','Abertura_Dia_Seguinte_Ajust']
  cols_orig = ['Ativo', 'Data', 'Abertura_orig', 'Fechamento_orig', 'Maxima_orig', 'Minima_orig', 'Volume','Abertura_Dia_Seguinte_Orig']

  # Faz o join usando 'Data' e 'Ativo' para evitar duplicações cruzadas
  df_dados_historicos_b3 = pd.merge(
      df_dados_ajust[cols_ajust],
      df_dados_orig[cols_orig],
      on=['Data', 'Ativo'],
      how='inner',
  )
  df_dados_historicos_b3['Data_Dia_Seguinte'] = (
      df_dados_historicos_b3.groupby('Ativo')['Data'].shift(-1)
  )
# Arredonda apenas as colunas identificadas para 2 casas decimais
  colunas_float = df_dados_historicos_b3.select_dtypes(include=['float64', 'float32']).columns
  df_dados_historicos_b3[colunas_float] = df_dados_historicos_b3[colunas_float].round(2)

  return df_dados_historicos_b3

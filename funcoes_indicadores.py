
# /////////////////////////////////////////////////////////////////////////////////
#   Banda de Bollinger
#   Retorna bandas superior e inferior para determinado ativo, media movel e desvio padrao
# /////////////////////////////////////////////////////////////////////////////////
def fn_bollinger(p_dados_ativo, p_parametros):

  p_media_movel,p_qtde_desvio_padrao=p_parametros[0],p_parametros[1]
  p_dados_ativo['media_movel'] = (p_dados_ativo['Fechamento']).rolling(window=p_media_movel).mean()
  desvio_padrao_movel = (p_dados_ativo['Fechamento']).rolling(window=p_media_movel).std()
  p_dados_ativo['banda_superior'] = round(p_dados_ativo['media_movel'] + (desvio_padrao_movel * p_qtde_desvio_padrao), 2)
  p_dados_ativo['banda_inferior'] = round(p_dados_ativo['media_movel'] - (desvio_padrao_movel * p_qtde_desvio_padrao), 2)

  return p_dados_ativo

# ////////////////////////////////////////////////////////////////////
#       RSI
# ////////////////////////////////////////////////////////////////////
def fn_rsi(p_dados_ativo, p_parametros):
  p_periodo = p_parametros[0]
  df = p_dados_ativo.copy()

  delta = df['Fechamento'].diff()
  ganho = delta.clip(lower=0)
  perda = (-delta).clip(lower=0)

  media_ganho = ganho.ewm(
      alpha=1 / p_periodo, min_periods=p_periodo, adjust=False
  ).mean()
  media_perda = perda.ewm(
      alpha=1 / p_periodo, min_periods=p_periodo, adjust=False
  ).mean()

  rs = media_ganho / media_perda
  df['rsi'] = 100 - (100 / (1 + rs))
  df.loc[media_perda == 0, 'rsi'] = 100.0
  df['rsi_inferior'] = p_parametros[1]
  df['rsi_superior'] = p_parametros[2]

  return df

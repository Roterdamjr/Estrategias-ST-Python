
# ------------------------------------------------------------------------------
# INDICATOR BREAKOUT
#     Entrada no rompimanto de uma linha do indicador, saída também no rompimento de uma linha
#     conforme os operadores.
# ----------------------------------------------------------------------------------
#     Exemplo:
# df_ativo = df_dados_historicos_formatado[df_dados_historicos_formatado['Ativo']=='VALE3'].copy()
# df_ativo = df_ativo[df_ativo['Data'] >= '2022-01-01']
# p_parametros_base_dados = [14, 0.7]
# df_operacoes, retorno_acumulado_final, qtd_media_ops_ano, ret_acum_medio_ano = \
#               fn_indicator_breakout(df_ativo,
#                                   fn_bollinger,
#                                   p_parametros_base_dados,
#                                   cols_entrada=['Fechamento', 'banda_superior'],
#                                   operador_entrada='>',
#                                   cols_saida=['Fechamento', 'banda_inferior'],
#                                   operador_saida='<')
# ----------------------------------------------------------------------------------

def fn_indicator_breakout(df_ativo,
                       fn_estrategia,
                       parametros_base_dados,
                       cols_entrada,
                       operador_entrada,
                       cols_saida,
                       operador_saida):

  # executa estrategia mapeando df_base_dados
  df_base_dados = fn_executar_funcao(fn_estrategia, df_ativo, parametros_base_dados)

  operacoes = []
  comprado = False

  for row in df_base_dados.itertuples(index=False):
    # ignora o último candle se não houver candle seguinte para executar a ordem
    if pd.isna(row.Data_Dia_Seguinte) or pd.isna(row.Abertura_Dia_Seguinte_Orig):
      continue

    # captura nomes das colunas na base de dados; ex: banda_superior, Close
    parametros_entrada = [getattr(row, col) for col in cols_entrada]
    parametros_saida = [getattr(row, col) for col in cols_saida]

    # verifica se a comparação atende; p ex: row.banda_inferior < row.Close
    eh_sinal_entrada  = fn_executar_funcao(fn_comparacao_satisfeita, parametros_entrada, operador_entrada)
    eh_sinal_saida    = fn_executar_funcao(fn_comparacao_satisfeita, parametros_saida, operador_saida)

    if eh_sinal_entrada & fn_condicao_atendida() & (not comprado):
      comprado = True
      vl_compra = round(row.Abertura_Dia_Seguinte_Orig,2)
      dt_compra = row.Data_Dia_Seguinte
    elif eh_sinal_saida & comprado:
      comprado = False
      vl_venda = round(row.Abertura_Dia_Seguinte_Orig,2)
      dt_venda = row.Data_Dia_Seguinte
      arr = [dt_compra, vl_compra, dt_venda, vl_venda]
      operacoes.append(arr)

  # Se nenhuma operação for realizada, retorna o DataFrame estruturado vazio, 0.0% de retorno acumulado, 0.0 de média e 0.0 de retorno anual
  if len(operacoes) == 0:
    df_vazio = pd.DataFrame(columns=['Data Compra', 'Valor Compra', 'Data Venda',
                                    'Valor Venda', 'Resultado (R$)', 'Retorno (%)', 'Retorno Acumulado (%)'])
    return df_vazio, 0.0, 0.0, 0.0

  df_ops = pd.DataFrame(
      operacoes,
      columns=['Data Compra', 'Valor Compra', 'Data Venda', 'Valor Venda'],
  )

  # Converte as datas antes da formatação em string para calcular a média anualizada das operações
  dt_compra_dt = pd.to_datetime(df_ops['Data Compra'])
  dt_venda_dt = pd.to_datetime(df_ops['Data Venda'])

  # Formata colunas para visualização
  df_ops['Data Compra'] = dt_compra_dt.dt.strftime('%d/%m/%Y')
  df_ops['Data Venda'] = dt_venda_dt.dt.strftime('%d/%m/%Y')
  df_ops['Valor Compra'] = df_ops['Valor Compra'].astype(float)
  df_ops['Valor Venda'] = df_ops['Valor Venda'].astype(float)

  df_ops['Resultado (R$)'] = (df_ops['Valor Venda'] - df_ops['Valor Compra']).round(2)
  df_ops['Retorno (%)'] = ((df_ops['Valor Venda'] / df_ops['Valor Compra'] - 1) * 100).round(2)

  # Calcula o retorno acumulado de forma composta (juros compostos)
  fatores = (df_ops['Retorno (%)'] / 100) + 1
  df_ops['Retorno Acumulado (%)'] = ((fatores.cumprod() - 1) * 100).round(2)

  retorno_acumulado_final = df_ops['Retorno Acumulado (%)'].iloc[-1]

  # Calcula a quantidade média de operações por ano com base no período da base de dados fornecida
  data_inicio = pd.to_datetime(df_ativo['Data']).min()
  data_fim = pd.to_datetime(df_ativo['Data']).max()

  anos_totais = (data_fim - data_inicio).days / 365.25
  if anos_totais <= 0:
      anos_totais = 1.0

  qtd_media_ops_ano = round(len(df_ops) / anos_totais, 2)

  # Calcula o retorno acumulado médio por ano (CAGR - Taxa de Crescimento Anual Composta)
  # Formula: ((Retorno_Acumulado / 100 + 1) ** (1 / anos_totais) - 1) * 100
  fator_acumulado = (retorno_acumulado_final / 100) + 1
  if fator_acumulado > 0:
      ret_acumulado_medio_ano = round(((fator_acumulado) ** (1 / anos_totais) - 1) * 100, 2)
  else:
      ret_acumulado_medio_ano = -100.0

  return df_ops, retorno_acumulado_final, qtd_media_ops_ano, ret_acumulado_medio_ano

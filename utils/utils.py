import pandas as pd

BONUS_BASE = 1000

def process_employee_data(df_process):
    """Valida e calcula o bônus final para cada funcionário no DataFrame.

    Corrige problemas de tipo (ex.: NaN em `nome`) e persiste resultados
    diretamente no DataFrame usando `df.at[index, col]`.
    """
    for index, row in df_process.iterrows():
        # Valida bonus_percentual
        try:
            bonus = float(row['bonus_percentual'])
        except (ValueError, TypeError):
            df_process.at[index, 'motivo'] = 'Bônus não numérico'
            continue
        if bonus < 0 or bonus > 1:
            df_process.at[index, 'motivo'] = 'Bônus inválido'
            continue

        # Valida nome: tratar NaN e strings
        nome = row.get('nome') if hasattr(row, 'get') else row['nome']
        if pd.isna(nome):
            df_process.at[index, 'motivo'] = 'Nome vazio'
            continue
        nome_str = str(nome).strip()
        if nome_str == '':
            df_process.at[index, 'motivo'] = 'Nome vazio'
            continue
        if any(char.isdigit() for char in nome_str):
            df_process.at[index, 'motivo'] = 'Nome inválido'
            continue

        # Valida area
        if row.get('area') not in ['Vendas', 'TI', 'Financeiro', 'RH', 'Operações']:
            df_process.at[index, 'motivo'] = 'Área inválida'
            continue

        # Valida salario
        try:
            salario = float(row['salario'])
        except (ValueError, TypeError):
            df_process.at[index, 'motivo'] = 'Salário não numérico'
            continue
        if salario < 0:
            df_process.at[index, 'motivo'] = 'Salário inválido'
            continue

        # Se todos os validations passaram, calcula bônus final
        df_process.at[index, 'bonus_final'] = BONUS_BASE + salario * bonus

    return df_process


def generate_kpis(df):
    if df is None or df.empty:
        return {}

    total = df['area'].value_counts().to_dict()
    media = df.groupby('area')['salario'].mean().round(2).to_dict()
    bonus_total = float(df['bonus_final'].sum().round(2))
    top_3 = df.nlargest(3, 'bonus_final')[['nome', 'bonus_final']].to_dict('records')

    return {
        "total_funcionarios_por_area": total,
        "salario_medio_por_area": media,
        "bonus_total_geral": bonus_total,
        "top_3_funcionarios_por_bonus": top_3
    }
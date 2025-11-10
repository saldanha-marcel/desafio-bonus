import pandas as pd
import csv
from utils.utils import process_employee_data, generate_kpis
import os
import json

BONUS_BASE = 1000

def extract_data(file_path: str) -> pd.DataFrame | None:
    try:
        return pd.read_csv(file_path)
    except FileNotFoundError:
        print(f"Arquivo não encontrado: {file_path}")
        return None
    except Exception as e:
        print(f"Erro ao ler o arquivo {file_path}: {e}")
        return None

def validate_data(df: pd.DataFrame):
    """Processa e separa funcionários válidos e inválidos."""
    try:
        df_processed = process_employee_data(df)
    except Exception as e:
        print(f"⚠️ Erro ao processar dados: {e}")
        return None, None

    valid_rows = df_processed[df_processed['motivo'].isnull()].copy()
    invalid_rows = df_processed[df_processed['motivo'].notnull()].copy()

    if 'motivo' in valid_rows:
        valid_rows.drop(columns=['motivo'], inplace=True)
    if 'bonus_final' in invalid_rows:
        invalid_rows.drop(columns=['bonus_final'], inplace=True)

    return valid_rows, invalid_rows

def save_outputs(valid_df: pd.DataFrame, invalid_df: pd.DataFrame, kpis: dict, output_path: str):
    """Salva dados e KPIs em arquivos."""
    os.makedirs(output_path, exist_ok=True)

    valid_output_file = os.path.join(output_path, 'relatorio_individual.csv')
    invalid_output_file = os.path.join(output_path, 'erros.csv')
    kpis_output_file = os.path.join(output_path, 'kpis.json')

    valid_df.to_csv(valid_output_file, index=False, encoding='utf-8')
    invalid_df.to_csv(invalid_output_file, index=False, encoding='utf-8')

    with open(kpis_output_file, 'w', encoding='utf-8') as f:
        json.dump(kpis, f, ensure_ascii=False, indent=4)

    print(f"Dados válidos salvos em: {valid_output_file}")
    print(f"Dados inválidos salvos em: {invalid_output_file}")
    print(f"KPIs salvos em: {kpis_output_file}")

def run_pipeline(input_path, output_path):
    df = extract_data(input_path)
    if df is None:
        return

    valid_data, invalid_data = validate_data(df)
    if valid_data is None or invalid_data is None:
        return

    kpis = generate_kpis(valid_data)
    save_outputs(valid_data, invalid_data, kpis, output_path)

if __name__ == "__main__":
    input_path = os.path.join('.', 'data', 'funcionarios.csv')
    output_path = os.path.join('.', 'data')
    run_pipeline(input_path, output_path)

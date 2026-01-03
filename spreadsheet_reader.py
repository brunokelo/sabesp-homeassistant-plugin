"""Spreadsheet reader for different sources."""
import logging
import json
from typing import List, Dict, Any
import pandas as pd

_LOGGER = logging.getLogger(__name__)


class SpreadsheetReader:
    """Classe para ler dados de diferentes fontes de planilhas."""

    def __init__(self, source_type: str, config: Dict[str, Any]):
        """Inicializar o leitor."""
        self.source_type = source_type
        self.config = config
        self._client = None

    def read_data(self) -> pd.DataFrame:
        """Ler dados da fonte configurada."""
        if self.source_type == "google_sheets":
            return self._read_google_sheets()
        elif self.source_type == "local_file":
            return self._read_local_file()
        else:
            raise ValueError(f"Tipo de fonte não suportado: {self.source_type}")

    def _read_google_sheets(self) -> pd.DataFrame:
        """Ler dados do Google Sheets."""
        try:
            import gspread
            from oauth2client.service_account import ServiceAccountCredentials
            from datetime import datetime

            # Configurar credenciais
            scope = [
                "https://spreadsheets.google.com/feeds",
                "https://www.googleapis.com/auth/drive",
            ]
            
            credentials_dict = json.loads(self.config.get("credentials_json"))
            credentials = ServiceAccountCredentials.from_json_keyfile_dict(
                credentials_dict, scope
            )
            
            self._client = gspread.authorize(credentials)

            # Abrir a planilha
            spreadsheet_id = self.config.get("spreadsheet_id")
            worksheet_name = self.config.get("worksheet_name", "Leituras")
            
            spreadsheet = self._client.open_by_key(spreadsheet_id)
            worksheet = spreadsheet.worksheet(worksheet_name)

            # Obter todos os valores (incluindo cabeçalho)
            all_values = worksheet.get_all_values()
            
            if len(all_values) < 2:
                _LOGGER.warning("Planilha vazia ou só com cabeçalho")
                return pd.DataFrame()
            
            # Separar cabeçalho e dados
            headers = all_values[0]
            data_rows = all_values[1:]
            
            _LOGGER.info(f"Headers originais do Google Sheets: {headers}")
            
            # Detectar se primeira coluna é timestamp do Google Forms
            # Verifica se o nome contém palavras-chave de timestamp
            first_col_name = headers[0].lower() if headers else ""
            is_timestamp = any(keyword in first_col_name for keyword in [
                'carimbo', 'timestamp', 'data/hora', 'hora', 'date/time'
            ])
            
            if is_timestamp:
                _LOGGER.info(f"Detectado timestamp do Google Forms na primeira coluna: '{headers[0]}'. Ignorando...")
                headers_filtered = headers[1:]  # Ignora primeira coluna
                data_filtered = [row[1:] for row in data_rows]  # Ignora primeira coluna de cada linha
            else:
                _LOGGER.info(f"Primeira coluna não é timestamp: '{headers[0]}'. Mantendo todas as colunas...")
                headers_filtered = headers
                data_filtered = data_rows
            
            _LOGGER.info(f"Headers após filtro: {headers_filtered}")
            
            # Criar DataFrame
            df = pd.DataFrame(data_filtered, columns=headers_filtered)
            
            # Converter datas do formato brasileiro (dd/mm/yyyy) para ISO (yyyy-mm-dd)
            date_columns = ['data_leitura', 'data_leitura_concessionaria', 'proxima_leitura_concessionaria']
            
            for col in date_columns:
                if col in df.columns:
                    df[col] = df[col].apply(self._convert_brazilian_date)
            
            # Remover linhas completamente vazias
            df = df.dropna(how='all')
            
            _LOGGER.info(f"Lidos {len(df)} registros do Google Sheets (primeira coluna ignorada)")
            return df

        except Exception as err:
            _LOGGER.error(f"Erro ao ler Google Sheets: {err}")
            import traceback
            _LOGGER.error(traceback.format_exc())
            raise
    
    def _convert_brazilian_date(self, date_str: str) -> str:
        """
        Converter data do formato brasileiro (dd/mm/yyyy) para ISO (yyyy-mm-dd).
        
        Aceita formatos:
        - dd/mm/yyyy (02/01/2026)
        - d/m/yyyy (2/1/2026)
        - yyyy-mm-dd (2026-01-02) - já no formato correto
        """
        from datetime import datetime
        
        if not date_str or pd.isna(date_str) or str(date_str).strip() == '':
            return None
        
        date_str = str(date_str).strip()
        
        # Se já está no formato ISO, retornar
        if '-' in date_str and len(date_str) >= 10:
            try:
                datetime.strptime(date_str[:10], '%Y-%m-%d')
                return date_str[:10]
            except:
                pass
        
        # Tentar formato brasileiro dd/mm/yyyy ou d/m/yyyy
        if '/' in date_str:
            try:
                # Tentar com dia/mês/ano
                parts = date_str.split('/')
                if len(parts) == 3:
                    day, month, year = parts
                    # Garantir formato de 4 dígitos no ano
                    if len(year) == 2:
                        year = '20' + year
                    
                    # Criar data e formatar em ISO
                    date_obj = datetime(int(year), int(month), int(day))
                    return date_obj.strftime('%Y-%m-%d')
            except Exception as e:
                _LOGGER.warning(f"Não foi possível converter data '{date_str}': {e}")
                return None
        
        _LOGGER.warning(f"Formato de data não reconhecido: '{date_str}'")
        return None

    def _read_local_file(self) -> pd.DataFrame:
        """Ler dados de arquivo local (Excel ou CSV)."""
        try:
            file_path = self.config.get("file_path")
            
            if file_path.endswith(".xlsx") or file_path.endswith(".xls"):
                df = pd.read_excel(file_path)
            elif file_path.endswith(".csv"):
                df = pd.read_csv(file_path)
            else:
                raise ValueError("Formato de arquivo não suportado. Use .xlsx, .xls ou .csv")

            _LOGGER.info(f"Lidos {len(df)} registros do arquivo local")
            return df

        except Exception as err:
            _LOGGER.error(f"Erro ao ler arquivo local: {err}")
            raise

    def write_reading(self, date: str, reading: float, reading_type: str = "manual",
                     next_utility_date: str = None) -> bool:
        """Escrever nova leitura na planilha."""
        try:
            if self.source_type == "google_sheets":
                return self._write_google_sheets(date, reading, reading_type, next_utility_date)
            elif self.source_type == "local_file":
                return self._write_local_file(date, reading, reading_type, next_utility_date)
        except Exception as err:
            _LOGGER.error(f"Erro ao escrever leitura: {err}")
            return False

    def _write_google_sheets(self, date: str, reading: float, reading_type: str = "manual",
                            next_utility_date: str = None) -> bool:
        """Escrever nova leitura no Google Sheets."""
        try:
            if self._client is None:
                self._read_google_sheets()  # Inicializar cliente

            spreadsheet_id = self.config.get("spreadsheet_id")
            worksheet_name = self.config.get("worksheet_name", "Leituras")
            
            spreadsheet = self._client.open_by_key(spreadsheet_id)
            worksheet = spreadsheet.worksheet(worksheet_name)

            # Preparar nova linha
            new_row = [date, reading, reading_type, next_utility_date or ""]
            worksheet.append_row(new_row)

            _LOGGER.info(f"Nova leitura {reading_type} adicionada: {date} - {reading}")
            return True

        except Exception as err:
            _LOGGER.error(f"Erro ao escrever no Google Sheets: {err}")
            return False

    def _write_local_file(self, date: str, reading: float, reading_type: str = "manual",
                         next_utility_date: str = None) -> bool:
        """Escrever nova leitura em arquivo local."""
        try:
            file_path = self.config.get("file_path")
            df = self._read_local_file()

            # Adicionar nova linha
            new_row = {
                "data_leitura": date,
                "leitura": reading,
                "tipo": reading_type,
                "proxima_leitura_concessionaria": next_utility_date or ""
            }
            df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)

            # Salvar arquivo
            if file_path.endswith(".xlsx") or file_path.endswith(".xls"):
                df.to_excel(file_path, index=False)
            elif file_path.endswith(".csv"):
                df.to_csv(file_path, index=False)

            _LOGGER.info(f"Nova leitura {reading_type} adicionada ao arquivo: {date} - {reading}")
            return True

        except Exception as err:
            _LOGGER.error(f"Erro ao escrever no arquivo local: {err}")
            return False

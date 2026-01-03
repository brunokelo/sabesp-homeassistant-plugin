"""Constants for Water Consumption Monitor integration."""

DOMAIN = "water_consumption_monitor"
PLATFORMS = ["sensor"]

# Configuração
CONF_SOURCE_TYPE = "source_type"
CONF_SPREADSHEET_URL = "spreadsheet_url"
CONF_SPREADSHEET_ID = "spreadsheet_id"
CONF_WORKSHEET_NAME = "worksheet_name"
CONF_CREDENTIALS_JSON = "credentials_json"
CONF_FILE_PATH = "file_path"
CONF_UPDATE_INTERVAL = "update_interval"

# Tarifas
CONF_TARIFF_TIER1_LIMIT = "tariff_tier1_limit"
CONF_TARIFF_TIER1_PRICE = "tariff_tier1_price"
CONF_TARIFF_TIER2_LIMIT = "tariff_tier2_limit"
CONF_TARIFF_TIER2_PRICE = "tariff_tier2_price"
CONF_TARIFF_TIER3_LIMIT = "tariff_tier3_limit"
CONF_TARIFF_TIER3_PRICE = "tariff_tier3_price"
CONF_TARIFF_MINIMUM_CHARGE = "tariff_minimum_charge"
CONF_SEWAGE_MULTIPLIER = "sewage_multiplier"
CONF_CALCULATE_SEWAGE = "calculate_sewage"

# Tipos de fonte de dados
SOURCE_TYPE_GOOGLE_SHEETS = "google_sheets"
SOURCE_TYPE_EXCEL_ONLINE = "excel_online"
SOURCE_TYPE_LOCAL_FILE = "local_file"
SOURCE_TYPE_DATABASE = "database"

# Nomes das colunas (padrão)
COL_DATE = "data_leitura"
COL_READING = "leitura"
COL_TYPE = "tipo"  # manual ou concessionaria
COL_UTILITY_NEXT_READING_DATE = "proxima_leitura_concessionaria"

# Tipos de leitura
READING_TYPE_MANUAL = "manual"
READING_TYPE_UTILITY = "concessionaria"

# Atributos dos sensores
ATTR_DAILY_CONSUMPTION = "consumo_diario"
ATTR_MONTHLY_PROJECTION = "projecao_mensal"
ATTR_LAST_READING = "ultima_leitura"
ATTR_LAST_READING_DATE = "data_ultima_leitura"
ATTR_UTILITY_LAST_READING = "leitura_concessionaria"
ATTR_UTILITY_LAST_READING_DATE = "data_leitura_concessionaria"
ATTR_UTILITY_NEXT_READING_DATE = "proxima_leitura_concessionaria"
ATTR_COMPARISON = "comparacao_concessionaria"
ATTR_PROJECTION_30_DAYS = "projecao_30_dias"
ATTR_AVERAGE_DAILY = "media_diaria"
ATTR_MONTHLY_COST = "custo_mensal"
ATTR_MONTHLY_HISTORY = "historico_mensal"

# Valores padrão de tarifas (SABESP)
DEFAULT_TARIFF_TIER1_LIMIT = 10.0
DEFAULT_TARIFF_TIER1_PRICE = 3.80
DEFAULT_TARIFF_TIER2_LIMIT = 20.0
DEFAULT_TARIFF_TIER2_PRICE = 6.01
DEFAULT_TARIFF_TIER3_LIMIT = 50.0
DEFAULT_TARIFF_TIER3_PRICE = 14.98
DEFAULT_TARIFF_MINIMUM_CHARGE = 37.96
DEFAULT_SEWAGE_MULTIPLIER = 1.0
DEFAULT_CALCULATE_SEWAGE = True

# Nome da tabela do banco de dados
DB_TABLE_NAME = "water_readings"

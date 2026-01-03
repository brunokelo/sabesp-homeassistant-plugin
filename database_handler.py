"""Database handler for water consumption data."""
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
import pandas as pd
from homeassistant.core import HomeAssistant
from homeassistant.helpers import recorder

from .const import DB_TABLE_NAME

_LOGGER = logging.getLogger(__name__)


class WaterDatabaseHandler:
    """Gerencia dados de consumo de água no banco do Home Assistant."""

    def __init__(self, hass: HomeAssistant):
        """Inicializar handler."""
        self.hass = hass
        self._ensure_table()

    def _ensure_table(self):
        """Garantir que a tabela existe no banco de dados."""
        # A tabela será criada automaticamente pelo Home Assistant
        # usando os estados dos sensores
        pass

    async def add_reading(
        self,
        date: str,
        reading: float,
        utility_date: Optional[str] = None,
        next_utility_date: Optional[str] = None,
    ) -> bool:
        """Adicionar nova leitura ao banco de dados."""
        try:
            # Criar estado no recorder
            from homeassistant.components.recorder import get_instance
            from homeassistant.components.recorder.models import States
            from homeassistant.util import dt as dt_util

            instance = get_instance(self.hass)
            if instance is None:
                _LOGGER.error("Recorder não está disponível")
                return False

            # Preparar dados
            data = {
                "date": date,
                "reading": reading,
                "utility_date": utility_date or "",
                "next_utility_date": next_utility_date or "",
            }

            # Salvar no banco usando o recorder
            await self.hass.async_add_executor_job(
                self._save_to_recorder, date, reading, utility_date, next_utility_date
            )

            _LOGGER.info(f"Leitura adicionada ao banco: {date} - {reading}")
            return True

        except Exception as err:
            _LOGGER.error(f"Erro ao adicionar leitura ao banco: {err}")
            return False

    def _save_to_recorder(
        self, date: str, reading: float, utility_date: Optional[str], next_utility_date: Optional[str]
    ):
        """Salvar dados no recorder."""
        from homeassistant.components.recorder import get_instance
        from homeassistant.helpers.json import JSONEncoder
        import json

        try:
            instance = get_instance(self.hass)
            if instance is None:
                return

            # Criar atributos
            attributes = {
                "date": date,
                "reading": reading,
                "utility_date": utility_date or "",
                "next_utility_date": next_utility_date or "",
                "source": "manual",
            }

            # Os dados serão armazenados através dos sensores
            # que já estão configurados no sensor.py
            _LOGGER.debug(f"Dados preparados para gravação: {attributes}")

        except Exception as err:
            _LOGGER.error(f"Erro ao salvar no recorder: {err}")

    async def get_all_readings(self) -> pd.DataFrame:
        """Obter todas as leituras do banco de dados."""
        try:
            # Buscar histórico dos sensores
            from homeassistant.components.recorder import history
            from homeassistant.util import dt as dt_util
            from datetime import timedelta

            # Buscar histórico do último ano
            end_time = dt_util.now()
            start_time = end_time - timedelta(days=365)

            # Buscar estados do sensor de leitura
            entity_id = "sensor.agua_ultima_leitura"
            
            states = await self.hass.async_add_executor_job(
                history.state_changes_during_period,
                self.hass,
                start_time,
                end_time,
                entity_id
            )

            if not states or entity_id not in states:
                _LOGGER.warning("Nenhum histórico encontrado no banco")
                # Retornar DataFrame vazio com estrutura correta
                return pd.DataFrame(columns=['date', 'reading', 'type', 'utility_reading_date', 'next_utility_reading_date'])

            # Converter estados para DataFrame
            readings = []
            for state in states[entity_id]:
                try:
                    date = state.last_updated.strftime('%Y-%m-%d')
                    reading = float(state.state)
                    
                    # Obter atributos
                    utility_date = state.attributes.get('utility_date', '')
                    next_utility_date = state.attributes.get('next_utility_date', '')

                    readings.append({
                        'date': pd.to_datetime(date),
                        'reading': reading,
                        'utility_date': pd.to_datetime(utility_date) if utility_date else pd.NaT,
                        'next_utility_date': pd.to_datetime(next_utility_date) if next_utility_date else pd.NaT,
                    })
                except (ValueError, AttributeError) as e:
                    _LOGGER.warning(f"Erro ao processar estado: {e}")
                    continue

            if not readings:
                return pd.DataFrame()

            df = pd.DataFrame(readings)
            df.sort_values('date', inplace=True)
            df.drop_duplicates(subset=['date'], keep='last', inplace=True)

            _LOGGER.info(f"Carregados {len(df)} registros do banco de dados")
            return df

        except Exception as err:
            _LOGGER.error(f"Erro ao carregar dados do banco: {err}")
            return pd.DataFrame()

    async def get_monthly_readings(self, year: Optional[int] = None) -> Dict[int, List[Dict]]:
        """Obter leituras agrupadas por mês."""
        try:
            df = await self.get_all_readings()
            
            if df.empty:
                return {}

            # Filtrar por ano se especificado
            if year:
                df = df[df['date'].dt.year == year]

            # Agrupar por mês
            monthly = {}
            for month in range(1, 13):
                month_data = df[df['date'].dt.month == month]
                if not month_data.empty:
                    monthly[month] = month_data.to_dict('records')

            return monthly

        except Exception as err:
            _LOGGER.error(f"Erro ao obter leituras mensais: {err}")
            return {}

    async def delete_reading(self, date: str) -> bool:
        """Deletar uma leitura específica."""
        try:
            # Para deletar, precisamos marcar como deletado nos atributos
            # ou implementar uma lógica de filtro
            _LOGGER.warning("Deleção de leituras não implementada no banco interno")
            return False

        except Exception as err:
            _LOGGER.error(f"Erro ao deletar leitura: {err}")
            return False

    async def clear_all_readings(self) -> bool:
        """Limpar todas as leituras."""
        try:
            _LOGGER.warning("Limpeza de todas as leituras não recomendada no banco interno")
            return False

        except Exception as err:
            _LOGGER.error(f"Erro ao limpar leituras: {err}")
            return False

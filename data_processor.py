"""Data processor for water consumption calculations."""
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
import pandas as pd
import numpy as np

_LOGGER = logging.getLogger(__name__)


class WaterDataProcessor:
    """Processa dados de consumo de água e realiza cálculos."""

    def __init__(self, data: pd.DataFrame, tariff_config: Optional[Dict] = None):
        """Inicializar processador."""
        self.data = data
        self.tariff_config = tariff_config or {}
        self.tariff_calculator = None
        if self.tariff_config:
            from .tariff_calculator import TariffCalculator
            self.tariff_calculator = TariffCalculator(self.tariff_config)
        self._prepare_data()

    def _parse_date_column(self, date_series):
        """
        Parsear coluna de datas com suporte a múltiplos formatos.
        Tenta formato brasileiro (DD/MM/YYYY) primeiro, depois outros formatos.
        """
        parsed_dates = pd.Series([pd.NaT] * len(date_series), index=date_series.index)
        
        # Formatos a tentar, em ordem de prioridade
        date_formats = [
            '%d/%m/%Y',      # Formato brasileiro: 02/01/2026
            '%d/%m/%y',      # Formato brasileiro curto: 02/01/26
            '%d-%m-%Y',      # Formato brasileiro com hífen: 02-01-2026
            '%Y-%m-%d',      # Formato ISO: 2026-01-02
            '%Y/%m/%d',      # Formato ISO com barra: 2026/01/02
            '%d.%m.%Y',      # Formato com ponto: 02.01.2026
        ]
        
        for idx, value in date_series.items():
            if pd.isna(value) or value == '' or value is None:
                continue
            
            # Converter para string se necessário
            value_str = str(value).strip()
            
            # Tentar cada formato
            for date_format in date_formats:
                try:
                    parsed_dates[idx] = pd.to_datetime(value_str, format=date_format)
                    break
                except (ValueError, TypeError):
                    continue
            
            # Se nenhum formato funcionou, tentar parsing automático do pandas
            if pd.isna(parsed_dates[idx]):
                try:
                    # dayfirst=True prioriza formato DD/MM/YYYY
                    parsed_dates[idx] = pd.to_datetime(value_str, dayfirst=True, errors='coerce')
                except:
                    _LOGGER.warning(f"Não foi possível parsear data: {value_str}")
        
        return parsed_dates

    def _prepare_data(self):
        """Preparar e limpar dados."""
        _LOGGER.info(f"=== INICIANDO PREPARAÇÃO DOS DADOS ===")
        _LOGGER.info(f"Colunas originais: {self.data.columns.tolist()}")
        _LOGGER.info(f"Shape original: {self.data.shape}")
        _LOGGER.info(f"Primeiras 3 linhas:")
        _LOGGER.info(f"\n{self.data.head(3)}")
        
        # Padronizar nomes de colunas
        column_mapping = {
            'data_leitura': 'date',
            'Data da Leitura': 'date',
            'Data': 'date',
            'leitura': 'reading',
            'Leitura': 'reading',
            'Valor': 'reading',
            'tipo': 'type',
            'Tipo': 'type',
            'tipo_leitura': 'type',
            'Tipo Leitura': 'type',
            'Origem': 'type',
            'data_leitura_concessionaria': 'utility_reading_date',
            'Data Leitura Concessionaria': 'utility_reading_date',
            'proxima_leitura_concessionaria': 'next_utility_date',
            'Próxima Leitura': 'next_utility_date',
        }

        # Renomear colunas se necessário
        renamed_cols = []
        for old_name, new_name in column_mapping.items():
            if old_name in self.data.columns:
                self.data.rename(columns={old_name: new_name}, inplace=True)
                renamed_cols.append(f"{old_name} → {new_name}")
        
        if renamed_cols:
            _LOGGER.info(f"Colunas renomeadas: {renamed_cols}")
        
        _LOGGER.info(f"Colunas finais: {self.data.columns.tolist()}")
        
        # VERIFICAÇÃO CRÍTICA: Garantir que coluna 'date' existe
        if 'date' not in self.data.columns:
            _LOGGER.error(f"❌ ERRO: Coluna 'date' não encontrada!")
            _LOGGER.error(f"Colunas disponíveis: {self.data.columns.tolist()}")
            _LOGGER.error(f"Primeiras linhas do DataFrame:")
            _LOGGER.error(f"\n{self.data.head()}")
            raise ValueError(
                "Coluna 'data_leitura' não encontrada na planilha.\n"
                "Sua primeira coluna deve se chamar EXATAMENTE: data_leitura\n"
                f"Colunas encontradas: {self.data.columns.tolist()}"
            )

        # VERIFICAÇÃO: Garantir que coluna 'reading' existe
        if 'reading' not in self.data.columns:
            _LOGGER.error(f"❌ ERRO: Coluna 'reading' não encontrada!")
            raise ValueError(
                "Coluna 'leitura' não encontrada na planilha.\n"
                "Você deve ter uma coluna chamada: leitura\n"
                f"Colunas encontradas: {self.data.columns.tolist()}"
            )

        # Converter datas com suporte a formato brasileiro (DD/MM/YYYY)
        _LOGGER.info(f"Convertendo coluna 'date'...")
        _LOGGER.info(f"Valores originais da coluna date: {self.data['date'].head().tolist()}")
        self.data['date'] = self._parse_date_column(self.data['date'])
        _LOGGER.info(f"Valores convertidos da coluna date: {self.data['date'].head().tolist()}")
        
        if 'utility_reading_date' in self.data.columns:
            _LOGGER.info(f"Convertendo coluna 'utility_reading_date'...")
            self.data['utility_reading_date'] = self._parse_date_column(self.data['utility_reading_date'])
        
        if 'next_utility_date' in self.data.columns:
            _LOGGER.info(f"Convertendo coluna 'next_utility_date'...")
            self.data['next_utility_date'] = self._parse_date_column(self.data['next_utility_date'])

        # Converter leituras para numérico
        _LOGGER.info(f"Convertendo coluna 'reading' para numérico...")
        _LOGGER.info(f"Valores originais: {self.data['reading'].head().tolist()}")
        self.data['reading'] = pd.to_numeric(self.data['reading'], errors='coerce')
        _LOGGER.info(f"Valores convertidos: {self.data['reading'].head().tolist()}")

        # Padronizar tipo de leitura
        if 'type' not in self.data.columns:
            _LOGGER.warning("⚠️ Coluna 'type' não encontrada, assumindo todas como 'manual'")
            self.data['type'] = 'manual'
        else:
            _LOGGER.info(f"Padronizando coluna 'type'...")
            _LOGGER.info(f"Valores originais: {self.data['type'].head().tolist()}")
            # Converter para string e padronizar
            self.data['type'] = self.data['type'].astype(str).str.lower().str.strip()
            self.data['type'] = self.data['type'].fillna('manual')
            # Aceitar variações
            self.data['type'] = self.data['type'].replace({
                'concessionária': 'concessionaria',
                'concessionaria': 'concessionaria',
                'sabesp': 'concessionaria',
                'oficial': 'concessionaria',
                'conta': 'concessionaria',
                'manual': 'manual',
                'pessoal': 'manual',
                'minha': 'manual',
                'nan': 'manual',
                'none': 'manual',
            })
            _LOGGER.info(f"Valores convertidos: {self.data['type'].head().tolist()}")

        # Verificar se há dados antes de ordenar
        if not self.data.empty and 'date' in self.data.columns:
            # Ordenar por data
            self.data.sort_values('date', inplace=True)
            self.data.reset_index(drop=True, inplace=True)

            # Remover linhas com dados inválidos
            self.data.dropna(subset=['date', 'reading'], inplace=True)

    def process(self) -> Dict[str, Any]:
        """Processar dados e retornar métricas calculadas."""
        try:
            if self.data.empty:
                _LOGGER.warning("Nenhum dado válido encontrado")
                return self._empty_result()

            _LOGGER.info(f"=== PROCESSANDO DADOS ===")
            _LOGGER.info(f"Total de linhas: {len(self.data)}")
            _LOGGER.info(f"Colunas: {self.data.columns.tolist()}")
            _LOGGER.info(f"Tipos: {self.data['type'].value_counts().to_dict()}")

            # Separar dados manuais e da concessionária
            manual_data = self.data[self.data['type'] == 'manual'].copy()
            utility_data = self.data[self.data['type'] == 'concessionaria'].copy()
            
            _LOGGER.info(f"Leituras manuais: {len(manual_data)}")
            _LOGGER.info(f"Leituras concessionária: {len(utility_data)}")

            result = {
                # Dados gerais (última leitura - qualquer tipo)
                "last_reading": self._get_last_reading(),
                "last_reading_date": self._get_last_reading_date(),
                "last_reading_type": self._get_last_reading_type(),
                
                # Métricas de leituras manuais
                "manual_last_reading": self._get_last_reading_by_type('manual'),
                "manual_last_date": self._get_last_date_by_type('manual'),
                "manual_daily_consumption": self._calculate_daily_consumption(manual_data),
                "manual_average_daily": self._calculate_average_daily(manual_data),
                "manual_monthly_projection": self._calculate_monthly_projection(manual_data),
                "manual_projection_30_days": self._calculate_30_day_projection(manual_data, 'manual'),
                
                # Métricas de leituras da concessionária
                "utility_last_reading": self._get_last_reading_by_type('concessionaria'),
                "utility_last_date": self._get_last_date_by_type('concessionaria'),
                "utility_daily_consumption": self._calculate_daily_consumption(utility_data),
                "utility_average_daily": self._calculate_average_daily(utility_data),
                "utility_monthly_projection": self._calculate_monthly_projection(utility_data),
                "utility_projection_30_days": self._calculate_30_day_projection(utility_data, 'concessionaria'),
                
                # Comparação entre manual e concessionária
                "comparison": self._compare_readings(manual_data, utility_data),
                
                # Históricos
                "manual_history": self._get_consumption_history(manual_data),
                "utility_history": self._get_consumption_history(utility_data),
                "all_history": self._get_consumption_history(self.data),
                
                # Histórico mensal (NOVO)
                "monthly_history": self._calculate_monthly_history(utility_data),
                
                # Dados do mês atual (NOVO)
                "current_month_data": self._calculate_current_month_data(utility_data),
            }
            
            _LOGGER.info(f"✅ Processamento concluído com sucesso!")
            _LOGGER.info(f"Última leitura: {result['last_reading']} m³")
            _LOGGER.info(f"Histórico mensal: {len(result['monthly_history'])} meses")

            return result
            
        except Exception as e:
            _LOGGER.error(f"❌ Erro ao processar dados: {e}", exc_info=True)
            return self._empty_result()

    def _empty_result(self) -> Dict[str, Any]:
        """Retornar resultado vazio com estrutura completa."""
        return {
            "last_reading": 0,
            "last_reading_date": None,
            "last_reading_type": None,
            "manual_last_reading": 0,
            "manual_last_date": None,
            "manual_daily_consumption": {},
            "manual_average_daily": 0,
            "manual_monthly_projection": 0,
            "manual_projection_30_days": {},
            "utility_last_reading": 0,
            "utility_last_date": None,
            "utility_daily_consumption": {},
            "utility_average_daily": 0,
            "utility_monthly_projection": 0,
            "utility_projection_30_days": {},
            "comparison": {
                "status": "sem_dados",
                "message": "Nenhum dado disponível ainda",
                "difference": 0,
            },
            "manual_history": [],
            "utility_history": [],
            "all_history": [],
            # Campos adicionados para v2.0
            "monthly_history": {},
            "current_month_data": {
                "has_data": False,
                "month": None,
                "month_name": None,
                "year": None,
                "days_elapsed": 0,
                "days_remaining": 0,
                "days_in_month": 0,
                "consumption_so_far": 0,
                "daily_average": 0,
                "projected_consumption": 0,
                "projected_cost": {
                    "total_cost": 0,
                    "breakdown_text": "Sem dados disponíveis",
                },
            },
            "cost_projection": {
                "current_month": {
                    "consumption": 0,
                    "cost": {
                        "total_cost": 0,
                        "water": {"total_water_cost": 0},
                        "sewage": {"total_sewage_cost": 0},
                        "breakdown_text": "Sem dados disponíveis",
                    },
                },
                "tariff_info": {
                    "tier1": {"limit": 10.0, "price": 3.80},
                    "tier2": {"limit": 20.0, "price": 6.01},
                    "tier3": {"limit": 50.0, "price": 14.98},
                    "minimum_charge": 37.96,
                },
            },
        }

    def _get_last_reading(self) -> float:
        """Obter última leitura (qualquer tipo)."""
        if self.data.empty:
            return 0
        return float(self.data.iloc[-1]['reading'])

    def _get_last_reading_date(self) -> str:
        """Obter data da última leitura (qualquer tipo)."""
        if self.data.empty:
            return None
        return self.data.iloc[-1]['date'].strftime('%Y-%m-%d')

    def _get_last_reading_type(self) -> str:
        """Obter tipo da última leitura."""
        if self.data.empty:
            return None
        return self.data.iloc[-1]['type']

    def _get_last_reading_by_type(self, reading_type: str) -> float:
        """Obter última leitura de um tipo específico."""
        filtered = self.data[self.data['type'] == reading_type]
        if filtered.empty:
            return 0
        return float(filtered.iloc[-1]['reading'])

    def _get_last_date_by_type(self, reading_type: str) -> str:
        """Obter última data de um tipo específico."""
        filtered = self.data[self.data['type'] == reading_type]
        if filtered.empty:
            return None
        return filtered.iloc[-1]['date'].strftime('%Y-%m-%d')

    def _calculate_daily_consumption(self, data: pd.DataFrame) -> Dict[str, float]:
        """Calcular consumo diário entre leituras."""
        daily_consumption = {}
        
        if len(data) < 2:
            return daily_consumption
        
        for i in range(1, len(data)):
            prev_row = data.iloc[i-1]
            curr_row = data.iloc[i]
            
            days_diff = (curr_row['date'] - prev_row['date']).days
            reading_diff = curr_row['reading'] - prev_row['reading']
            
            if days_diff > 0 and reading_diff >= 0:
                daily_avg = reading_diff / days_diff
                date_str = curr_row['date'].strftime('%Y-%m-%d')
                daily_consumption[date_str] = float(round(daily_avg, 2))
        
        return daily_consumption

    def _calculate_average_daily(self, data: pd.DataFrame) -> float:
        """Calcular média de consumo diário."""
        if len(data) < 2:
            return 0.0

        # Usar todos os dados disponíveis ou últimos 60 dias
        sixty_days_ago = datetime.now() - timedelta(days=60)
        recent_data = data[data['date'] >= sixty_days_ago]

        if len(recent_data) < 2:
            recent_data = data  # Usar todos se não houver 60 dias

        # Calcular consumo total e dias totais
        first_reading = recent_data.iloc[0]['reading']
        last_reading = recent_data.iloc[-1]['reading']
        first_date = recent_data.iloc[0]['date']
        last_date = recent_data.iloc[-1]['date']

        days_diff = (last_date - first_date).days
        consumption = last_reading - first_reading

        if days_diff > 0 and consumption >= 0:
            return float(round(consumption / days_diff, 2))
        
        return 0.0

    def _calculate_monthly_projection(self, data: pd.DataFrame) -> float:
        """Calcular projeção de consumo mensal."""
        avg_daily = self._calculate_average_daily(data)
        return float(round(avg_daily * 30, 2))

    def _calculate_30_day_projection(self, data: pd.DataFrame, reading_type: str) -> Dict[str, Any]:
        """Calcular projeção detalhada para os próximos 30 dias."""
        if data.empty:
            return {}

        avg_daily = self._calculate_average_daily(data)
        last_reading = float(data.iloc[-1]['reading'])
        last_date = data.iloc[-1]['date']

        projection = {
            "start_date": last_date.strftime('%Y-%m-%d'),
            "end_date": (last_date + timedelta(days=30)).strftime('%Y-%m-%d'),
            "start_reading": last_reading,
            "projected_end_reading": float(round(last_reading + (avg_daily * 30), 2)),
            "projected_consumption": float(round(avg_daily * 30, 2)),
            "daily_average": avg_daily,
            "type": reading_type,
        }

        return projection

    def _compare_readings(self, manual_data: pd.DataFrame, utility_data: pd.DataFrame) -> Optional[Dict[str, Any]]:
        """Comparar leituras manuais com leituras da concessionária."""
        if utility_data.empty:
            return {
                "status": "sem_dados_concessionaria",
                "message": "Nenhuma leitura da concessionária registrada"
            }

        if manual_data.empty:
            return {
                "status": "sem_dados_manuais",
                "message": "Nenhuma leitura manual registrada"
            }

        # Pegar última leitura da concessionária
        last_utility = utility_data.iloc[-1]
        utility_date = last_utility['date']
        utility_reading = last_utility['reading']

        # Encontrar leitura manual mais próxima (até 7 dias de diferença)
        manual_data['days_diff'] = abs((manual_data['date'] - utility_date).dt.days)
        closest_manual = manual_data[manual_data['days_diff'] <= 7].nsmallest(1, 'days_diff')

        if closest_manual.empty:
            return {
                "status": "sem_comparacao",
                "message": "Não há leitura manual próxima à data da concessionária",
                "utility_date": utility_date.strftime('%Y-%m-%d'),
                "utility_reading": float(utility_reading),
            }

        manual_reading = float(closest_manual.iloc[0]['reading'])
        manual_date = closest_manual.iloc[0]['date']
        days_difference = int(closest_manual.iloc[0]['days_diff'])

        # Calcular diferença
        difference = manual_reading - utility_reading
        percentage_diff = (difference / utility_reading * 100) if utility_reading > 0 else 0

        # Determinar status
        if abs(percentage_diff) < 2:
            status = "ok"
        elif abs(percentage_diff) < 5:
            status = "atencao"
        else:
            status = "divergente"

        comparison = {
            "status": status,
            "utility_date": utility_date.strftime('%Y-%m-%d'),
            "utility_reading": float(utility_reading),
            "manual_date": manual_date.strftime('%Y-%m-%d'),
            "manual_reading": float(manual_reading),
            "days_between": int(days_difference),
            "difference": float(round(difference, 2)),
            "percentage_difference": float(round(percentage_diff, 2)),
            "message": self._get_comparison_message(status, percentage_diff),
        }

        # Adicionar próxima leitura prevista se disponível
        if pd.notna(last_utility.get('next_utility_date')):
            comparison["next_utility_date"] = last_utility['next_utility_date'].strftime('%Y-%m-%d')

        # Adicionar diferença de consumo mensal
        utility_monthly = self._calculate_monthly_projection(utility_data)
        manual_monthly = self._calculate_monthly_projection(manual_data)
        if utility_monthly > 0 and manual_monthly > 0:
            comparison["utility_monthly_projection"] = utility_monthly
            comparison["manual_monthly_projection"] = manual_monthly
            comparison["monthly_difference"] = float(round(manual_monthly - utility_monthly, 2))

        return comparison

    def _get_comparison_message(self, status: str, percentage: float) -> str:
        """Gerar mensagem de comparação baseada no status."""
        if status == "ok":
            return "Leituras conferem! Diferença dentro do esperado."
        elif status == "atencao":
            return f"Pequena divergência de {abs(percentage):.1f}%. Verifique."
        elif status == "divergente":
            return f"Divergência significativa de {abs(percentage):.1f}%! Verifique sua conta."
        else:
            return "Status desconhecido"

    def _get_consumption_history(self, data: pd.DataFrame) -> list:
        """Obter histórico de consumo."""
        history = []
        
        if len(data) < 2:
            return history
        
        for i in range(1, len(data)):
            prev_row = data.iloc[i-1]
            curr_row = data.iloc[i]
            
            days_diff = (curr_row['date'] - prev_row['date']).days
            consumption = curr_row['reading'] - prev_row['reading']
            
            if days_diff > 0 and consumption >= 0:
                history.append({
                    "date": curr_row['date'].strftime('%Y-%m-%d'),
                    "reading": float(curr_row['reading']),
                    "consumption": float(round(consumption, 2)),
                    "days": int(days_diff),
                    "daily_average": float(round(consumption / days_diff, 2)),
                    "type": str(curr_row['type']),
                })
        
        return history

    def _calculate_monthly_history(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Calcular histórico mensal de consumo."""
        if len(data) < 2:
            return {}
        
        monthly_data = {}
        
        for i in range(1, len(data)):
            prev_row = data.iloc[i-1]
            curr_row = data.iloc[i]
            
            # Data da leitura atual
            curr_date = curr_row['date']
            month_key = curr_date.strftime('%Y-%m')
            month_name = curr_date.strftime('%B')
            
            # Calcular consumo
            days_diff = (curr_date - prev_row['date']).days
            consumption = curr_row['reading'] - prev_row['reading']
            
            if days_diff > 0 and consumption >= 0:
                # Calcular custo se tiver tarifa configurada
                cost_data = {}
                if self.tariff_calculator:
                    try:
                        cost_result = self.tariff_calculator.calculate_total_cost(consumption)
                        cost_data = {
                            "total_cost": float(cost_result.get("total_cost", 0)),
                            "water_cost": float(cost_result.get("water", {}).get("total_water_cost", 0)),
                            "sewage_cost": float(cost_result.get("sewage", {}).get("total_sewage_cost", 0)),
                        }
                    except Exception as e:
                        _LOGGER.warning(f"Erro ao calcular custo para mês {month_key}: {e}")
                        cost_data = {"total_cost": 0.0, "water_cost": 0.0, "sewage_cost": 0.0}
                
                monthly_data[month_key] = {
                    "month": month_key,
                    "month_name": month_name,
                    "year": int(curr_date.year),
                    "consumption": float(round(consumption, 2)),
                    "days": int(days_diff),
                    "daily_average": float(round(consumption / days_diff, 2)),
                    "reading_start": float(prev_row['reading']),
                    "reading_end": float(curr_row['reading']),
                    "date_start": prev_row['date'].strftime('%Y-%m-%d'),
                    "date_end": curr_date.strftime('%Y-%m-%d'),
                    **cost_data
                }
        
        return monthly_data

    def _calculate_current_month_data(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Calcular dados do mês atual."""
        from datetime import datetime
        import calendar
        
        _LOGGER.info(f"=== CALCULANDO MÊS ATUAL ===")
        
        # Usar TODOS os dados (manual + concessionária) para cálculo
        all_data = self.data.copy()
        
        _LOGGER.info(f"Total de leituras disponíveis: {len(all_data)}")
        
        if len(all_data) < 2:
            _LOGGER.warning("Menos de 2 leituras, não há dados suficientes")
            return {
                "has_data": False,
                "month": None,
                "month_name": None,
                "year": None,
                "days_elapsed": 0,
                "days_remaining": 0,
                "days_in_month": 0,
                "consumption_so_far": 0,
                "daily_average": 0,
                "projected_consumption": 0,
                "projected_cost": {"total_cost": 0, "breakdown_text": "Sem dados disponíveis"},
            }
        
        now = datetime.now()
        
        # Pegar última leitura (qualquer tipo)
        last_row = all_data.iloc[-1]
        last_date = last_row['date']
        
        _LOGGER.info(f"Última leitura: {last_date.strftime('%Y-%m-%d')} ({last_row['reading']} m³) - tipo: {last_row['type']}")
        _LOGGER.info(f"Data atual: {now.strftime('%Y-%m-%d')}")
        
        # Verificar se temos leitura do mês atual
        has_current_month = (last_date.year == now.year and last_date.month == now.month)
        
        _LOGGER.info(f"Tem leitura do mês atual? {has_current_month}")
        
        if not has_current_month:
            _LOGGER.info("⚠️ Última leitura NÃO é do mês atual")
            return {
                "has_data": False,
                "month": None,
                "month_name": None,
                "year": None,
                "days_elapsed": 0,
                "days_remaining": 0,
                "days_in_month": 0,
                "consumption_so_far": 0,
                "daily_average": 0,
                "projected_consumption": 0,
                "projected_cost": {"total_cost": 0, "breakdown_text": "Sem dados disponíveis"},
            }
        
        _LOGGER.info("✅ Última leitura é do mês atual!")
        
        # Encontrar a primeira leitura do mês atual
        current_month_data = all_data[
            (all_data['date'].dt.year == now.year) & 
            (all_data['date'].dt.month == now.month)
        ].copy()
        
        _LOGGER.info(f"Leituras do mês atual: {len(current_month_data)}")
        
        # SEMPRE pegar a última leitura do mês anterior como ponto de partida
        # Isso garante que o consumo do mês seja calculado corretamente
        prev_month_data = all_data[all_data['date'] < current_month_data.iloc[0]['date']]
        
        if len(prev_month_data) > 0:
            # Usar última leitura do mês anterior
            first_reading = prev_month_data.iloc[-1]['reading']
            first_date = prev_month_data.iloc[-1]['date']
            _LOGGER.info(f"Usando última leitura do mês anterior como referência: {first_date.strftime('%Y-%m-%d')} - {first_reading} m³")
        else:
            # Se não tem leitura anterior E tem múltiplas do mês, usar primeira do mês
            if len(current_month_data) > 1:
                first_reading = current_month_data.iloc[0]['reading']
                first_date = current_month_data.iloc[0]['date']
                _LOGGER.info(f"Usando primeira leitura do mês (sem anterior): {first_date.strftime('%Y-%m-%d')} - {first_reading} m³")
            else:
                # Não tem leitura anterior nem múltiplas do mês
                return {
                    "has_data": False,
                    "month": None,
                    "month_name": None,
                    "year": None,
                    "days_elapsed": 0,
                    "days_remaining": 0,
                    "days_in_month": 0,
                    "consumption_so_far": 0,
                    "daily_average": 0,
                    "projected_consumption": 0,
                    "projected_cost": {"total_cost": 0, "breakdown_text": "Precisa de mais leituras"},
                }
        
        last_reading = current_month_data.iloc[-1]['reading']
        last_date_month = current_month_data.iloc[-1]['date']
        
        # Calcular consumo até agora no mês
        consumption_so_far = last_reading - first_reading
        days_diff = (last_date_month - first_date).days
        
        _LOGGER.info(f"Primeira leitura (referência): {first_date.strftime('%Y-%m-%d')} - {first_reading} m³")
        _LOGGER.info(f"Última leitura: {last_date_month.strftime('%Y-%m-%d')} - {last_reading} m³")
        _LOGGER.info(f"Consumo até agora: {consumption_so_far} m³ em {days_diff} dias")
        
        # Dados do mês
        days_in_month = calendar.monthrange(now.year, now.month)[1]
        days_elapsed = now.day  # Dias decorridos no mês
        days_remaining = days_in_month - days_elapsed
        
        # Calcular média diária
        daily_average = consumption_so_far / days_diff if days_diff > 0 else 0
        
        # Projeção para o mês inteiro
        projected_consumption = daily_average * days_in_month
        
        _LOGGER.info(f"Dias no mês: {days_in_month}")
        _LOGGER.info(f"Dias decorridos: {days_elapsed}")
        _LOGGER.info(f"Dias restantes: {days_remaining}")
        _LOGGER.info(f"Média diária: {daily_average:.2f} m³/dia")
        _LOGGER.info(f"Projeção mensal: {projected_consumption:.2f} m³")
        
        # Calcular custo projetado
        projected_cost_data = {"total_cost": 0, "breakdown_text": "Sem dados de tarifa"}
        if self.tariff_calculator:
            try:
                cost_result = self.tariff_calculator.calculate_total_cost(projected_consumption)
                projected_cost_data = cost_result
                _LOGGER.info(f"Custo projetado: R$ {cost_result.get('total_cost', 0):.2f}")
            except Exception as e:
                _LOGGER.warning(f"Erro ao calcular custo projetado: {e}")
        
        return {
            "has_data": True,
            "month": now.strftime('%Y-%m'),
            "month_name": now.strftime('%B'),
            "year": int(now.year),
            "days_elapsed": int(days_elapsed),
            "days_remaining": int(days_remaining),
            "days_in_month": int(days_in_month),
            "consumption_so_far": float(round(consumption_so_far, 2)),
            "daily_average": float(round(daily_average, 2)),
            "projected_consumption": float(round(projected_consumption, 2)),
            "projected_cost": projected_cost_data,
        }

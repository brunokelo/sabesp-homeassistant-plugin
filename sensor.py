"""Sensor platform for Water Consumption Monitor."""
import logging
from typing import Any, Dict

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Water Consumption Monitor sensors."""
    coordinator = hass.data[DOMAIN][entry.entry_id]

    sensors = [
        # Sensores gerais
        WaterConsumptionSensor(coordinator, entry, "last_reading", "Última Leitura (Geral)", "m³", "mdi:gauge"),
        
        # Sensores de leituras MANUAIS
        WaterConsumptionSensor(coordinator, entry, "manual_last_reading", "Última Leitura Manual", "m³", "mdi:account-check"),
        WaterConsumptionSensor(coordinator, entry, "manual_average_daily", "Consumo Diário Manual", "m³/dia", "mdi:water"),
        WaterConsumptionSensor(coordinator, entry, "manual_monthly_projection", "Projeção Mensal Manual", "m³", "mdi:chart-line"),
        WaterProjection30DaysSensor(coordinator, entry, "manual"),
        
        # Sensores de leituras da CONCESSIONÁRIA
        WaterConsumptionSensor(coordinator, entry, "utility_last_reading", "Última Leitura Concessionária", "m³", "mdi:office-building"),
        WaterConsumptionSensor(coordinator, entry, "utility_average_daily", "Consumo Diário Concessionária", "m³/dia", "mdi:water-outline"),
        WaterConsumptionSensor(coordinator, entry, "utility_monthly_projection", "Projeção Mensal Concessionária", "m³", "mdi:chart-box-outline"),
        WaterProjection30DaysSensor(coordinator, entry, "concessionaria"),
        
        # Sensor de comparação
        WaterComparisonSensor(coordinator, entry),
        
        # Sensores de custo e histórico
        WaterCurrentMonthSensor(coordinator, entry),
        WaterMonthlyCostSensor(coordinator, entry),
        WaterMonthlyHistorySensor(coordinator, entry),
        WaterTariffTierSensor(coordinator, entry),
        WaterConsumptionByTierSensor(coordinator, entry),
    ]

    async_add_entities(sensors)


class WaterConsumptionSensor(CoordinatorEntity, SensorEntity):
    """Sensor básico de consumo de água."""

    def __init__(
        self,
        coordinator,
        entry: ConfigEntry,
        sensor_type: str,
        name: str,
        unit: str,
        icon: str,
    ):
        """Inicializar sensor."""
        super().__init__(coordinator)
        self._entry = entry
        self._sensor_type = sensor_type
        self._attr_name = f"Água - {name}"
        self._attr_unique_id = f"{entry.entry_id}_{sensor_type}"
        self._attr_native_unit_of_measurement = unit
        self._attr_icon = icon

    @property
    def native_value(self) -> float | None:
        """Retornar o valor do sensor."""
        if self.coordinator.data is None:
            return None
        return self.coordinator.data.get(self._sensor_type)

    @property
    def extra_state_attributes(self) -> Dict[str, Any]:
        """Retornar atributos adicionais."""
        if self.coordinator.data is None:
            return {}

        attrs = {}
        
        # Adicionar timestamp da última atualização se disponível
        # last_update_success é boolean, precisamos do timestamp correto
        if hasattr(self.coordinator, 'last_update_time'):
            attrs["last_update"] = self.coordinator.last_update_time.isoformat()

        # Adicionar dados específicos baseado no tipo
        if "manual" in self._sensor_type:
            attrs["type"] = "manual"
            attrs["last_reading_date"] = self.coordinator.data.get("manual_last_date")
            if "average_daily" in self._sensor_type:
                attrs["daily_consumption"] = self.coordinator.data.get("manual_daily_consumption", {})
                attrs["history"] = self.coordinator.data.get("manual_history", [])
        elif "utility" in self._sensor_type:
            attrs["type"] = "concessionaria"
            attrs["last_reading_date"] = self.coordinator.data.get("utility_last_date")
            if "average_daily" in self._sensor_type:
                attrs["daily_consumption"] = self.coordinator.data.get("utility_daily_consumption", {})
                attrs["history"] = self.coordinator.data.get("utility_history", [])
        else:
            # Sensor geral
            attrs["last_reading_date"] = self.coordinator.data.get("last_reading_date")
            attrs["reading_type"] = self.coordinator.data.get("last_reading_type")

        return attrs


class WaterProjection30DaysSensor(CoordinatorEntity, SensorEntity):
    """Sensor de projeção de 30 dias."""

    def __init__(self, coordinator, entry: ConfigEntry, reading_type: str):
        """Inicializar sensor."""
        super().__init__(coordinator)
        self._entry = entry
        self._reading_type = reading_type
        
        if reading_type == "manual":
            self._attr_name = "Água - Projeção 30 Dias (Manual)"
            self._attr_unique_id = f"{entry.entry_id}_manual_projection_30_days"
            self._attr_icon = "mdi:calendar-account"
        else:
            self._attr_name = "Água - Projeção 30 Dias (Concessionária)"
            self._attr_unique_id = f"{entry.entry_id}_utility_projection_30_days"
            self._attr_icon = "mdi:calendar-star"
        
        self._attr_native_unit_of_measurement = "m³"

    @property
    def native_value(self) -> float | None:
        """Retornar o valor do sensor."""
        if self.coordinator.data is None:
            return None
        
        if self._reading_type == "manual":
            projection = self.coordinator.data.get("manual_projection_30_days", {})
        else:
            projection = self.coordinator.data.get("utility_projection_30_days", {})
        
        return projection.get("projected_consumption")

    @property
    def extra_state_attributes(self) -> Dict[str, Any]:
        """Retornar atributos adicionais."""
        if self.coordinator.data is None:
            return {}

        if self._reading_type == "manual":
            projection = self.coordinator.data.get("manual_projection_30_days", {})
            history = self.coordinator.data.get("manual_history", [])
        else:
            projection = self.coordinator.data.get("utility_projection_30_days", {})
            history = self.coordinator.data.get("utility_history", [])
        
        attrs = {
            "start_date": projection.get("start_date"),
            "end_date": projection.get("end_date"),
            "start_reading": projection.get("start_reading"),
            "projected_end_reading": projection.get("projected_end_reading"),
            "daily_average": projection.get("daily_average"),
            "type": projection.get("type"),
            "history": history,
        }
        
        return attrs


class WaterComparisonSensor(CoordinatorEntity, SensorEntity):
    """Sensor de comparação entre manual e concessionária."""

    def __init__(self, coordinator, entry: ConfigEntry):
        """Inicializar sensor."""
        super().__init__(coordinator)
        self._entry = entry
        self._attr_name = "Água - Comparação Manual vs Concessionária"
        self._attr_unique_id = f"{entry.entry_id}_comparison"

    @property
    def native_value(self) -> str | None:
        """Retornar o status da comparação."""
        if self.coordinator.data is None:
            return None
        
        comparison = self.coordinator.data.get("comparison")
        
        if comparison is None:
            return "Sem dados"
        
        status = comparison.get("status", "desconhecido")
        
        status_map = {
            "ok": "OK - Conferem",
            "atencao": "Atenção",
            "divergente": "Divergente",
            "sem_dados_concessionaria": "Sem dados da concessionária",
            "sem_dados_manuais": "Sem dados manuais",
            "sem_comparacao": "Sem comparação possível",
        }
        
        return status_map.get(status, status)

    @property
    def extra_state_attributes(self) -> Dict[str, Any]:
        """Retornar atributos adicionais."""
        if self.coordinator.data is None:
            return {}

        comparison = self.coordinator.data.get("comparison")
        
        if comparison is None:
            return {"message": "Nenhuma comparação disponível"}

        return comparison

    @property
    def icon(self) -> str:
        """Retornar ícone baseado no status."""
        comparison = self.coordinator.data.get("comparison") if self.coordinator.data else None
        
        if comparison is None:
            return "mdi:help-circle"
        
        status = comparison.get("status")
        
        icon_map = {
            "ok": "mdi:check-circle",
            "atencao": "mdi:alert",
            "divergente": "mdi:alert-circle",
            "sem_dados_concessionaria": "mdi:help-circle-outline",
            "sem_dados_manuais": "mdi:help-circle-outline",
            "sem_comparacao": "mdi:help-circle-outline",
        }
        
        return icon_map.get(status, "mdi:help-circle")


class WaterCurrentMonthSensor(CoordinatorEntity, SensorEntity):
    """Sensor de dados do mês atual."""

    def __init__(self, coordinator, entry: ConfigEntry):
        """Inicializar sensor."""
        super().__init__(coordinator)
        self._entry = entry
        self._attr_name = "Água - Mês Atual"
        self._attr_unique_id = f"{entry.entry_id}_current_month"
        self._attr_native_unit_of_measurement = "m³"
        self._attr_icon = "mdi:calendar-month"

    @property
    def native_value(self) -> float | None:
        """Retornar o consumo atual do mês (não a projeção)."""
        if self.coordinator.data is None:
            return None
        
        current_month = self.coordinator.data.get("current_month_data", {})
        return current_month.get("consumption_so_far")

    @property
    def extra_state_attributes(self) -> Dict[str, Any]:
        """Retornar atributos adicionais."""
        if self.coordinator.data is None:
            return {}

        current_month = self.coordinator.data.get("current_month_data", {})
        
        if not current_month.get("has_data"):
            return {"message": "Sem dados para o mês atual"}

        return {
            "month": current_month.get("month"),
            "month_name": current_month.get("month_name"),
            "year": current_month.get("year"),
            "days_elapsed": current_month.get("days_elapsed"),
            "days_remaining": current_month.get("days_remaining"),
            "days_in_month": current_month.get("days_in_month"),
            "daily_average": current_month.get("daily_average"),
            "projected_consumption": current_month.get("projected_consumption"),
            "projected_cost": current_month.get("projected_cost", {}).get("total_cost"),
            "cost_breakdown": current_month.get("projected_cost", {}).get("breakdown_text"),
        }


class WaterMonthlyCostSensor(CoordinatorEntity, SensorEntity):
    """Sensor de custo mensal projetado."""

    def __init__(self, coordinator, entry: ConfigEntry):
        """Inicializar sensor."""
        super().__init__(coordinator)
        self._entry = entry
        self._attr_name = "Água - Custo Mensal"
        self._attr_unique_id = f"{entry.entry_id}_monthly_cost"
        self._attr_native_unit_of_measurement = "R$"
        self._attr_icon = "mdi:currency-brl"

    @property
    def native_value(self) -> float | None:
        """Retornar o custo baseado no consumo ATUAL do mês."""
        if self.coordinator.data is None:
            return None
        
        current_month = self.coordinator.data.get("current_month_data", {})
        if not current_month.get("has_data"):
            return None
        
        # Calcular custo do consumo ATUAL (não projeção)
        consumption_so_far = current_month.get("consumption_so_far", 0)
        
        if consumption_so_far > 0:
            try:
                from .tariff_calculator import TariffCalculator
                
                # Obter config de tarifas
                config = self.coordinator.entry.data
                tariff_config = {
                    "tariff_tier1_limit": config.get("tariff_tier1_limit", 10.0),
                    "tariff_tier1_price": config.get("tariff_tier1_price", 3.80),
                    "tariff_tier2_limit": config.get("tariff_tier2_limit", 20.0),
                    "tariff_tier2_price": config.get("tariff_tier2_price", 6.01),
                    "tariff_tier3_limit": config.get("tariff_tier3_limit", 50.0),
                    "tariff_tier3_price": config.get("tariff_tier3_price", 14.98),
                    "tariff_minimum_charge": config.get("tariff_minimum_charge", 37.96),
                    "sewage_multiplier": config.get("sewage_multiplier", 1.0),
                    "calculate_sewage": config.get("calculate_sewage", True),
                }
                
                calculator = TariffCalculator(tariff_config)
                cost_result = calculator.calculate_total_cost(consumption_so_far)
                return cost_result.get("total_cost")
            except Exception as e:
                _LOGGER.error(f"Erro ao calcular custo atual: {e}")
                return None
        
        return None

    @property
    def extra_state_attributes(self) -> Dict[str, Any]:
        """Retornar atributos adicionais."""
        if self.coordinator.data is None:
            return {}

        current_month = self.coordinator.data.get("current_month_data", {})
        if not current_month.get("has_data"):
            return {"message": "Sem dados para o mês atual"}
        
        consumption_so_far = current_month.get("consumption_so_far", 0)
        projected_consumption = current_month.get("projected_consumption", 0)
        
        # Custo do consumo atual
        current_cost = None
        if consumption_so_far > 0:
            try:
                from .tariff_calculator import TariffCalculator
                
                config = self.coordinator.entry.data
                tariff_config = {
                    "tariff_tier1_limit": config.get("tariff_tier1_limit", 10.0),
                    "tariff_tier1_price": config.get("tariff_tier1_price", 3.80),
                    "tariff_tier2_limit": config.get("tariff_tier2_limit", 20.0),
                    "tariff_tier2_price": config.get("tariff_tier2_price", 6.01),
                    "tariff_tier3_limit": config.get("tariff_tier3_limit", 50.0),
                    "tariff_tier3_price": config.get("tariff_tier3_price", 14.98),
                    "tariff_minimum_charge": config.get("tariff_minimum_charge", 37.96),
                    "sewage_multiplier": config.get("sewage_multiplier", 1.0),
                    "calculate_sewage": config.get("calculate_sewage", True),
                }
                
                calculator = TariffCalculator(tariff_config)
                current_cost = calculator.calculate_total_cost(consumption_so_far)
            except Exception as e:
                _LOGGER.error(f"Erro ao calcular custo atual: {e}")
        
        # Custo projetado
        projected_cost = current_month.get("projected_cost", {})

        return {
            "consumption_so_far": consumption_so_far,
            "projected_consumption": projected_consumption,
            "water_cost": current_cost.get("water", {}).get("total_water_cost") if current_cost else None,
            "sewage_cost": current_cost.get("sewage", {}).get("total_sewage_cost") if current_cost else None,
            "breakdown": current_cost.get("breakdown_text") if current_cost else None,
            "projected_total_cost": projected_cost.get("total_cost"),
            "projected_breakdown": projected_cost.get("breakdown_text"),
        }


class WaterMonthlyHistorySensor(CoordinatorEntity, SensorEntity):
    """Sensor de histórico mensal."""

    def __init__(self, coordinator, entry: ConfigEntry):
        """Inicializar sensor."""
        super().__init__(coordinator)
        self._entry = entry
        self._attr_name = "Água - Histórico Mensal"
        self._attr_unique_id = f"{entry.entry_id}_monthly_history"
        self._attr_icon = "mdi:chart-bar"

    @property
    def native_value(self) -> int | None:
        """Retornar número de meses com dados."""
        if self.coordinator.data is None:
            return None
        
        monthly_history = self.coordinator.data.get("monthly_history", {})
        return len(monthly_history)

    @property
    def extra_state_attributes(self) -> Dict[str, Any]:
        """Retornar atributos adicionais com histórico completo."""
        if self.coordinator.data is None:
            return {}

        monthly_history = self.coordinator.data.get("monthly_history", {})
        
        # monthly_history já está no formato correto: {"2025-05": {...}, "2025-06": {...}}
        # Apenas retornar diretamente
        return {
            "months_count": len(monthly_history),
            "monthly_history": monthly_history,
            "latest_month": max(monthly_history.keys()) if monthly_history else None,
        }


class WaterTariffTierSensor(CoordinatorEntity, SensorEntity):
    """Sensor de faixa tarifária atual."""

    def __init__(self, coordinator, entry: ConfigEntry):
        """Inicializar sensor."""
        super().__init__(coordinator)
        self._entry = entry
        self._attr_name = "Água - Faixa Tarifária"
        self._attr_unique_id = f"{entry.entry_id}_tariff_tier"
        self._attr_icon = "mdi:chart-timeline-variant"

    @property
    def native_value(self) -> int | None:
        """Retornar faixa tarifária baseada no consumo ATUAL (não projeção)."""
        if self.coordinator.data is None:
            return None
        
        # Obter consumo ATUAL do mês (não projeção)
        current_month = self.coordinator.data.get("current_month_data", {})
        consumption = current_month.get("consumption_so_far", 0)
        
        # Determinar faixa (valores padrão SABESP)
        tier1_limit = 10.0
        tier2_limit = 20.0
        
        if consumption <= tier1_limit:
            return 1
        elif consumption <= tier2_limit:
            return 2
        else:
            return 3

    @property
    def extra_state_attributes(self) -> Dict[str, Any]:
        """Retornar atributos adicionais."""
        if self.coordinator.data is None:
            return {}

        current_month = self.coordinator.data.get("current_month_data", {})
        consumption = current_month.get("consumption_so_far", 0)
        projected_consumption = current_month.get("projected_consumption", 0)
        
        # Valores das tarifas SABESP
        tier1_limit = 10.0
        tier1_price = 3.80
        tier2_limit = 20.0
        tier2_price = 6.01
        tier3_limit = 50.0
        tier3_price = 14.98
        
        # Determinar faixa atual e informações
        if consumption <= tier1_limit:
            tier = 1
            tier_desc = f"Faixa 1: 0 até {tier1_limit}m³"
            price = tier1_price
            next_tier_at = tier1_limit
            remaining_to_next = tier1_limit - consumption
        elif consumption <= tier2_limit:
            tier = 2
            tier_desc = f"Faixa 2: {tier1_limit} até {tier2_limit}m³"
            price = tier2_price
            next_tier_at = tier2_limit
            remaining_to_next = tier2_limit - consumption
        else:
            tier = 3
            tier_desc = f"Faixa 3: {tier2_limit} até {tier3_limit}m³"
            price = tier3_price
            next_tier_at = tier3_limit
            remaining_to_next = tier3_limit - consumption if consumption < tier3_limit else 0

        return {
            "tier": tier,
            "tier_description": tier_desc,
            "current_consumption": consumption,
            "projected_consumption": projected_consumption,
            "current_price_per_m3": price,
            "next_tier_at": next_tier_at,
            "remaining_to_next_tier": round(remaining_to_next, 2) if remaining_to_next > 0 else 0,
            "tier1_limit": tier1_limit,
            "tier1_price": tier1_price,
            "tier2_limit": tier2_limit,
            "tier2_price": tier2_price,
            "tier3_limit": tier3_limit,
            "tier3_price": tier3_price,
        }

    @property
    def icon(self) -> str:
        """Retornar ícone baseado na faixa."""
        tier = self.native_value
        
        if tier == 1:
            return "mdi:numeric-1-circle"
        elif tier == 2:
            return "mdi:numeric-2-circle"
        elif tier == 3:
            return "mdi:numeric-3-circle"
        
        return "mdi:help-circle"


class WaterConsumptionByTierSensor(CoordinatorEntity, SensorEntity):
    """Sensor de consumo detalhado por faixa tarifária."""

    def __init__(self, coordinator, entry: ConfigEntry):
        """Inicializar sensor."""
        super().__init__(coordinator)
        self._entry = entry
        self._attr_name = "Água - Consumo por Faixa"
        self._attr_unique_id = f"{entry.entry_id}_consumption_by_tier"
        self._attr_native_unit_of_measurement = "m³"
        self._attr_icon = "mdi:chart-bar-stacked"

    @property
    def native_value(self) -> float | None:
        """Retornar consumo total."""
        if self.coordinator.data is None:
            return None
        
        current_month = self.coordinator.data.get("current_month_data", {})
        return current_month.get("consumption_so_far", 0)

    @property
    def extra_state_attributes(self) -> Dict[str, Any]:
        """Retornar atributos com breakdown por faixa do consumo ATUAL."""
        if self.coordinator.data is None:
            return {}

        current_month = self.coordinator.data.get("current_month_data", {})
        consumption = current_month.get("consumption_so_far", 0)
        
        # Calcular breakdown manualmente
        tier1_limit = 10.0
        tier2_limit = 20.0
        tier3_limit = 50.0
        
        tier1_price = 3.80
        tier2_price = 6.01
        tier3_price = 14.98
        
        # Distribuir consumo pelas faixas
        tier1_consumption = min(consumption, tier1_limit)
        tier2_consumption = min(max(consumption - tier1_limit, 0), tier2_limit - tier1_limit)
        tier3_consumption = max(consumption - tier2_limit, 0)
        
        # Calcular custos
        tier1_cost = tier1_consumption * tier1_price
        tier2_cost = tier2_consumption * tier2_price
        tier3_cost = tier3_consumption * tier3_price
        
        # Custos de esgoto (100%)
        tier1_sewage = tier1_cost
        tier2_sewage = tier2_cost
        tier3_sewage = tier3_cost
        
        total_water = tier1_cost + tier2_cost + tier3_cost
        total_sewage = tier1_sewage + tier2_sewage + tier3_sewage
        total_cost = total_water + total_sewage
        
        # Calcular percentuais
        total_consumption = max(consumption, 0.01)
        tier1_percent = round((tier1_consumption / total_consumption) * 100, 1) if tier1_consumption > 0 else 0
        tier2_percent = round((tier2_consumption / total_consumption) * 100, 1) if tier2_consumption > 0 else 0
        tier3_percent = round((tier3_consumption / total_consumption) * 100, 1) if tier3_consumption > 0 else 0

        return {
            "total_consumption": round(consumption, 2),
            "water_cost": round(total_water, 2),
            "sewage_cost": round(total_sewage, 2),
            "total_cost": round(total_cost, 2),
            "breakdown": {
                "tier1": {
                    "consumption": round(tier1_consumption, 2),
                    "cost": round(tier1_cost + tier1_sewage, 2),
                    "percent": tier1_percent,
                    "price": tier1_price,
                },
                "tier2": {
                    "consumption": round(tier2_consumption, 2),
                    "cost": round(tier2_cost + tier2_sewage, 2),
                    "percent": tier2_percent,
                    "price": tier2_price,
                },
                "tier3": {
                    "consumption": round(tier3_consumption, 2),
                    "cost": round(tier3_cost + tier3_sewage, 2),
                    "percent": tier3_percent,
                    "price": tier3_price,
                },
            }
        }


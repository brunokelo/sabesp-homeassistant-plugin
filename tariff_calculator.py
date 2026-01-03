"""Tariff calculator for water consumption costs."""
import logging
from typing import Dict, Any, List

_LOGGER = logging.getLogger(__name__)


class TariffCalculator:
    """Calcula custos de água e esgoto baseado em faixas de consumo."""

    def __init__(self, config: Dict[str, Any]):
        """Inicializar calculador de tarifas."""
        # Faixa 1: 0 até limite 1
        self.tier1_limit = config.get("tariff_tier1_limit", 10.0)
        self.tier1_price = config.get("tariff_tier1_price", 3.80)
        
        # Faixa 2: limite 1 até limite 2
        self.tier2_limit = config.get("tariff_tier2_limit", 20.0)
        self.tier2_price = config.get("tariff_tier2_price", 6.01)
        
        # Faixa 3: limite 2 até limite 3
        self.tier3_limit = config.get("tariff_tier3_limit", 50.0)
        self.tier3_price = config.get("tariff_tier3_price", 14.98)
        
        # Tarifa mínima
        self.minimum_charge = config.get("tariff_minimum_charge", 37.96)
        
        # Multiplicador de esgoto (geralmente 100% = 1.0)
        self.sewage_multiplier = config.get("sewage_multiplier", 1.0)
        
        # Calcular esgoto separadamente
        self.calculate_sewage = config.get("calculate_sewage", True)

    def calculate_water_cost(self, consumption: float) -> Dict[str, Any]:
        """
        Calcular custo de água baseado no consumo.
        
        Retorna:
            dict com breakdown detalhado do custo
        """
        if consumption <= 0:
            return {
                "consumption": 0,
                "tier1_consumption": 0,
                "tier1_cost": 0,
                "tier2_consumption": 0,
                "tier2_cost": 0,
                "tier3_consumption": 0,
                "tier3_cost": 0,
                "total_water_cost": self.minimum_charge,
                "is_minimum": True,
            }

        # Inicializar breakdown
        breakdown = {
            "consumption": consumption,
            "tier1_consumption": 0,
            "tier1_cost": 0,
            "tier2_consumption": 0,
            "tier2_cost": 0,
            "tier3_consumption": 0,
            "tier3_cost": 0,
            "tier4_consumption": 0,
            "tier4_cost": 0,
            "is_minimum": False,
        }

        remaining = consumption

        # Faixa 1: 0 até tier1_limit
        if remaining > 0:
            tier1_qty = min(remaining, self.tier1_limit)
            breakdown["tier1_consumption"] = tier1_qty
            breakdown["tier1_cost"] = tier1_qty * self.tier1_price
            remaining -= tier1_qty

        # Faixa 2: tier1_limit até tier2_limit
        if remaining > 0:
            tier2_max = self.tier2_limit - self.tier1_limit
            tier2_qty = min(remaining, tier2_max)
            breakdown["tier2_consumption"] = tier2_qty
            breakdown["tier2_cost"] = tier2_qty * self.tier2_price
            remaining -= tier2_qty

        # Faixa 3: tier2_limit até tier3_limit
        if remaining > 0:
            tier3_max = self.tier3_limit - self.tier2_limit
            tier3_qty = min(remaining, tier3_max)
            breakdown["tier3_consumption"] = tier3_qty
            breakdown["tier3_cost"] = tier3_qty * self.tier3_price
            remaining -= tier3_qty

        # Faixa 4: acima de tier3_limit (usar o mesmo preço da faixa 3)
        if remaining > 0:
            breakdown["tier4_consumption"] = remaining
            breakdown["tier4_cost"] = remaining * self.tier3_price

        # Total de água
        total_water = (
            breakdown["tier1_cost"] +
            breakdown["tier2_cost"] +
            breakdown["tier3_cost"] +
            breakdown["tier4_cost"]
        )

        # Aplicar tarifa mínima se necessário
        if total_water < self.minimum_charge:
            total_water = self.minimum_charge
            breakdown["is_minimum"] = True

        breakdown["total_water_cost"] = round(total_water, 2)

        return breakdown

    def calculate_sewage_cost(self, water_cost_breakdown: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calcular custo de esgoto baseado no consumo de água.
        
        Args:
            water_cost_breakdown: Breakdown do custo de água
        
        Retorna:
            dict com breakdown do custo de esgoto
        """
        if not self.calculate_sewage:
            return {
                "consumption": 0,
                "total_sewage_cost": 0,
                "enabled": False,
            }

        # Esgoto = custo de água × sewage_multiplier
        # Importante: usar total_water_cost que JÁ inclui tarifa mínima
        total_water = water_cost_breakdown["total_water_cost"]
        total_sewage = total_water * self.sewage_multiplier
        
        consumption = water_cost_breakdown["consumption"]
        
        sewage_breakdown = {
            "consumption": consumption,
            "tier1_consumption": water_cost_breakdown["tier1_consumption"],
            "tier1_cost": water_cost_breakdown["tier1_cost"] * self.sewage_multiplier,
            "tier2_consumption": water_cost_breakdown["tier2_consumption"],
            "tier2_cost": water_cost_breakdown["tier2_cost"] * self.sewage_multiplier,
            "tier3_consumption": water_cost_breakdown["tier3_consumption"],
            "tier3_cost": water_cost_breakdown["tier3_cost"] * self.sewage_multiplier,
            "tier4_consumption": water_cost_breakdown.get("tier4_consumption", 0),
            "tier4_cost": water_cost_breakdown.get("tier4_cost", 0) * self.sewage_multiplier,
            "is_minimum": water_cost_breakdown["is_minimum"],
            "enabled": True,
            "total_sewage_cost": round(total_sewage, 2),
        }

        return sewage_breakdown

    def calculate_total_cost(self, consumption: float) -> Dict[str, Any]:
        """
        Calcular custo total (água + esgoto).
        
        Args:
            consumption: Consumo em m³
        
        Retorna:
            dict com breakdown completo
        """
        # Calcular água
        water = self.calculate_water_cost(consumption)
        
        # Calcular esgoto
        sewage = self.calculate_sewage_cost(water)
        
        # Total
        total = water["total_water_cost"] + sewage["total_sewage_cost"]

        return {
            "consumption": consumption,
            "water": water,
            "sewage": sewage,
            "total_cost": round(total, 2),
            "breakdown_text": self._format_breakdown(water, sewage, total),
        }

    def _format_breakdown(self, water: Dict, sewage: Dict, total: float) -> str:
        """Formatar breakdown em texto legível."""
        lines = ["💧 ÁGUA:"]
        
        if water["tier1_consumption"] > 0:
            lines.append(
                f"  0-{self.tier1_limit}m³: {water['tier1_consumption']:.2f}m³ "
                f"× R${self.tier1_price:.2f} = R${water['tier1_cost']:.2f}"
            )
        
        if water["tier2_consumption"] > 0:
            lines.append(
                f"  {self.tier1_limit}-{self.tier2_limit}m³: {water['tier2_consumption']:.2f}m³ "
                f"× R${self.tier2_price:.2f} = R${water['tier2_cost']:.2f}"
            )
        
        if water["tier3_consumption"] > 0:
            lines.append(
                f"  {self.tier2_limit}-{self.tier3_limit}m³: {water['tier3_consumption']:.2f}m³ "
                f"× R${self.tier3_price:.2f} = R${water['tier3_cost']:.2f}"
            )
        
        if water.get("tier4_consumption", 0) > 0:
            lines.append(
                f"  >{self.tier3_limit}m³: {water['tier4_consumption']:.2f}m³ "
                f"× R${self.tier3_price:.2f} = R${water['tier4_cost']:.2f}"
            )
        
        if water["is_minimum"]:
            lines.append(f"  (Tarifa mínima aplicada)")
        
        lines.append(f"  Subtotal Água: R${water['total_water_cost']:.2f}")

        if sewage["enabled"]:
            lines.append("")
            lines.append("🚰 ESGOTO:")
            lines.append(f"  Subtotal Esgoto: R${sewage['total_sewage_cost']:.2f}")

        lines.append("")
        lines.append(f"💰 TOTAL: R${total:.2f}")

        return "\n".join(lines)

    def calculate_monthly_costs(self, monthly_consumption: Dict[int, float]) -> Dict[int, Dict]:
        """
        Calcular custos mensais para cada mês.
        
        Args:
            monthly_consumption: Dict com {mês: consumo}
        
        Retorna:
            Dict com {mês: breakdown completo}
        """
        monthly_costs = {}
        
        for month, consumption in monthly_consumption.items():
            monthly_costs[month] = self.calculate_total_cost(consumption)

        return monthly_costs

    def get_tariff_info(self) -> Dict[str, Any]:
        """Retornar informações sobre as tarifas configuradas."""
        return {
            "tier1": {
                "limit": self.tier1_limit,
                "price": self.tier1_price,
                "description": f"0 até {self.tier1_limit}m³",
            },
            "tier2": {
                "limit": self.tier2_limit,
                "price": self.tier2_price,
                "description": f"{self.tier1_limit} até {self.tier2_limit}m³",
            },
            "tier3": {
                "limit": self.tier3_limit,
                "price": self.tier3_price,
                "description": f"{self.tier2_limit} até {self.tier3_limit}m³",
            },
            "minimum_charge": self.minimum_charge,
            "sewage_enabled": self.calculate_sewage,
            "sewage_multiplier": self.sewage_multiplier,
        }

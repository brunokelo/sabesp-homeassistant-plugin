"""Config flow for Water Consumption Monitor integration."""
import logging
from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResult
import homeassistant.helpers.config_validation as cv

from .const import (
    DOMAIN,
    CONF_SOURCE_TYPE,
    CONF_SPREADSHEET_ID,
    CONF_WORKSHEET_NAME,
    CONF_CREDENTIALS_JSON,
    CONF_FILE_PATH,
    SOURCE_TYPE_GOOGLE_SHEETS,
    SOURCE_TYPE_LOCAL_FILE,
    SOURCE_TYPE_DATABASE,
    CONF_TARIFF_TIER1_LIMIT,
    CONF_TARIFF_TIER1_PRICE,
    CONF_TARIFF_TIER2_LIMIT,
    CONF_TARIFF_TIER2_PRICE,
    CONF_TARIFF_TIER3_LIMIT,
    CONF_TARIFF_TIER3_PRICE,
    CONF_TARIFF_MINIMUM_CHARGE,
    CONF_SEWAGE_MULTIPLIER,
    CONF_CALCULATE_SEWAGE,
    DEFAULT_TARIFF_TIER1_LIMIT,
    DEFAULT_TARIFF_TIER1_PRICE,
    DEFAULT_TARIFF_TIER2_LIMIT,
    DEFAULT_TARIFF_TIER2_PRICE,
    DEFAULT_TARIFF_TIER3_LIMIT,
    DEFAULT_TARIFF_TIER3_PRICE,
    DEFAULT_TARIFF_MINIMUM_CHARGE,
    DEFAULT_SEWAGE_MULTIPLIER,
    DEFAULT_CALCULATE_SEWAGE,
)

_LOGGER = logging.getLogger(__name__)


class WaterConsumptionConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Water Consumption Monitor."""

    VERSION = 1

    @staticmethod
    def async_get_options_flow(config_entry):
        """Get the options flow for this handler."""
        return WaterConsumptionOptionsFlow(config_entry)

    def __init__(self):
        """Initialize the config flow."""
        self._preserved_data = {}

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle the initial step."""
        errors = {}

        if user_input is not None:
            return await self.async_step_source_type(user_input)

        data_schema = vol.Schema(
            {
                vol.Required(CONF_SOURCE_TYPE, default=SOURCE_TYPE_GOOGLE_SHEETS): vol.In(
                    {
                        SOURCE_TYPE_GOOGLE_SHEETS: "Google Sheets (Recomendado)",
                        SOURCE_TYPE_LOCAL_FILE: "Arquivo Local (Excel/CSV)",
                    }
                ),
            }
        )

        return self.async_show_form(
            step_id="user", data_schema=data_schema, errors=errors
        )

    async def async_step_source_type(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle source type configuration."""
        source_type = user_input.get(CONF_SOURCE_TYPE)

        if source_type == SOURCE_TYPE_GOOGLE_SHEETS:
            return await self.async_step_google_sheets(user_input)
        elif source_type == SOURCE_TYPE_LOCAL_FILE:
            return await self.async_step_local_file(user_input)

    async def async_step_google_sheets(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle Google Sheets configuration."""
        errors = {}

        if user_input is not None and CONF_SPREADSHEET_ID in user_input:
            # Validar configuração
            try:
                # Preservar source_type se existir
                if CONF_SOURCE_TYPE not in user_input:
                    user_input[CONF_SOURCE_TYPE] = SOURCE_TYPE_GOOGLE_SHEETS
                return await self.async_step_tariffs(user_input)
            except Exception as err:
                _LOGGER.error(f"Erro na configuração: {err}")
                errors["base"] = "cannot_connect"

        # Preservar source_type do step anterior
        if user_input and CONF_SOURCE_TYPE not in user_input:
            user_input = user_input.copy() if user_input else {}
            user_input[CONF_SOURCE_TYPE] = SOURCE_TYPE_GOOGLE_SHEETS

        data_schema = vol.Schema(
            {
                vol.Required(CONF_SPREADSHEET_ID): cv.string,
                vol.Required(CONF_WORKSHEET_NAME, default="Leituras"): cv.string,
                vol.Required(CONF_CREDENTIALS_JSON): cv.string,
            }
        )

        return self.async_show_form(
            step_id="google_sheets",
            data_schema=data_schema,
            errors=errors,
            description_placeholders={
                "spreadsheet_id": "ID da planilha do Google (encontrado na URL)",
                "worksheet_name": "Nome da aba/worksheet",
                "credentials_json": "JSON com credenciais da API do Google",
            },
        )

    async def async_step_local_file(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle local file configuration."""
        errors = {}

        if user_input is not None and CONF_FILE_PATH in user_input:
            try:
                # Preservar source_type se existir
                if CONF_SOURCE_TYPE not in user_input:
                    user_input[CONF_SOURCE_TYPE] = SOURCE_TYPE_LOCAL_FILE
                return await self.async_step_tariffs(user_input)
            except Exception as err:
                _LOGGER.error(f"Erro na configuração: {err}")
                errors["base"] = "invalid_file"

        # Preservar source_type do step anterior
        if user_input and CONF_SOURCE_TYPE not in user_input:
            user_input = user_input.copy() if user_input else {}
            user_input[CONF_SOURCE_TYPE] = SOURCE_TYPE_LOCAL_FILE

        data_schema = vol.Schema(
            {
                vol.Required(CONF_FILE_PATH): cv.string,
            }
        )

        return self.async_show_form(
            step_id="local_file",
            data_schema=data_schema,
            errors=errors,
            description_placeholders={
                "file_path": "Caminho completo para o arquivo Excel ou CSV",
            },
        )

    async def async_step_tariffs(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle tariff configuration."""
        errors = {}

        # Se recebeu dados de tarifa, finalizar configuração
        if user_input is not None and CONF_TARIFF_TIER1_PRICE in user_input:
            # Mesclar dados preservados com dados de tarifa
            final_data = {**self._preserved_data, **user_input}
            
            # Criar entrada com todos os dados acumulados
            return self.async_create_entry(
                title="Monitor de Consumo de Água",
                data=final_data,
            )

        # Preservar dados anteriores (source_type, spreadsheet_id, etc)
        if user_input:
            self._preserved_data = {k: v for k, v in user_input.items() if k not in [
                CONF_TARIFF_TIER1_LIMIT, CONF_TARIFF_TIER1_PRICE,
                CONF_TARIFF_TIER2_LIMIT, CONF_TARIFF_TIER2_PRICE,
                CONF_TARIFF_TIER3_LIMIT, CONF_TARIFF_TIER3_PRICE,
                CONF_TARIFF_MINIMUM_CHARGE, CONF_CALCULATE_SEWAGE, CONF_SEWAGE_MULTIPLIER
            ]}

        data_schema = vol.Schema(
            {
                vol.Required(CONF_TARIFF_TIER1_LIMIT, default=DEFAULT_TARIFF_TIER1_LIMIT): vol.Coerce(float),
                vol.Required(CONF_TARIFF_TIER1_PRICE, default=DEFAULT_TARIFF_TIER1_PRICE): vol.Coerce(float),
                vol.Required(CONF_TARIFF_TIER2_LIMIT, default=DEFAULT_TARIFF_TIER2_LIMIT): vol.Coerce(float),
                vol.Required(CONF_TARIFF_TIER2_PRICE, default=DEFAULT_TARIFF_TIER2_PRICE): vol.Coerce(float),
                vol.Required(CONF_TARIFF_TIER3_LIMIT, default=DEFAULT_TARIFF_TIER3_LIMIT): vol.Coerce(float),
                vol.Required(CONF_TARIFF_TIER3_PRICE, default=DEFAULT_TARIFF_TIER3_PRICE): vol.Coerce(float),
                vol.Required(CONF_TARIFF_MINIMUM_CHARGE, default=DEFAULT_TARIFF_MINIMUM_CHARGE): vol.Coerce(float),
                vol.Required(CONF_CALCULATE_SEWAGE, default=DEFAULT_CALCULATE_SEWAGE): cv.boolean,
                vol.Required(CONF_SEWAGE_MULTIPLIER, default=DEFAULT_SEWAGE_MULTIPLIER): vol.Coerce(float),
            }
        )

        return self.async_show_form(
            step_id="tariffs",
            data_schema=data_schema,
            errors=errors,
            description_placeholders={
                "tier1_limit": "Limite da faixa 1 em m³",
                "tier1_price": "Preço por m³ na faixa 1",
                "tier2_limit": "Limite da faixa 2 em m³",
                "tier2_price": "Preço por m³ na faixa 2",
                "tier3_limit": "Limite da faixa 3 em m³",
                "tier3_price": "Preço por m³ na faixa 3",
                "minimum_charge": "Tarifa mínima mensal",
                "calculate_sewage": "Calcular esgoto separadamente",
                "sewage_multiplier": "Multiplicador de esgoto (geralmente 1.0 = 100%)",
            },
        )


class WaterConsumptionOptionsFlow(config_entries.OptionsFlow):
    """Handle options for Water Consumption Monitor."""

    def __init__(self, config_entry: config_entries.ConfigEntry):
        """Initialize options flow."""
        self.config_entry = config_entry

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Manage the options."""
        if user_input is not None:
            # Atualizar configuração
            return self.async_create_entry(title="", data=user_input)

        # Obter valores atuais
        current = self.config_entry.data

        data_schema = vol.Schema(
            {
                vol.Required(
                    CONF_TARIFF_TIER1_LIMIT,
                    default=current.get(CONF_TARIFF_TIER1_LIMIT, DEFAULT_TARIFF_TIER1_LIMIT)
                ): vol.Coerce(float),
                vol.Required(
                    CONF_TARIFF_TIER1_PRICE,
                    default=current.get(CONF_TARIFF_TIER1_PRICE, DEFAULT_TARIFF_TIER1_PRICE)
                ): vol.Coerce(float),
                vol.Required(
                    CONF_TARIFF_TIER2_LIMIT,
                    default=current.get(CONF_TARIFF_TIER2_LIMIT, DEFAULT_TARIFF_TIER2_LIMIT)
                ): vol.Coerce(float),
                vol.Required(
                    CONF_TARIFF_TIER2_PRICE,
                    default=current.get(CONF_TARIFF_TIER2_PRICE, DEFAULT_TARIFF_TIER2_PRICE)
                ): vol.Coerce(float),
                vol.Required(
                    CONF_TARIFF_TIER3_LIMIT,
                    default=current.get(CONF_TARIFF_TIER3_LIMIT, DEFAULT_TARIFF_TIER3_LIMIT)
                ): vol.Coerce(float),
                vol.Required(
                    CONF_TARIFF_TIER3_PRICE,
                    default=current.get(CONF_TARIFF_TIER3_PRICE, DEFAULT_TARIFF_TIER3_PRICE)
                ): vol.Coerce(float),
                vol.Required(
                    CONF_TARIFF_MINIMUM_CHARGE,
                    default=current.get(CONF_TARIFF_MINIMUM_CHARGE, DEFAULT_TARIFF_MINIMUM_CHARGE)
                ): vol.Coerce(float),
                vol.Required(
                    CONF_CALCULATE_SEWAGE,
                    default=current.get(CONF_CALCULATE_SEWAGE, DEFAULT_CALCULATE_SEWAGE)
                ): cv.boolean,
                vol.Required(
                    CONF_SEWAGE_MULTIPLIER,
                    default=current.get(CONF_SEWAGE_MULTIPLIER, DEFAULT_SEWAGE_MULTIPLIER)
                ): vol.Coerce(float),
            }
        )

        return self.async_show_form(
            step_id="init",
            data_schema=data_schema,
            description_placeholders={
                "info": "Configure as tarifas de água e esgoto da sua região"
            },
        )

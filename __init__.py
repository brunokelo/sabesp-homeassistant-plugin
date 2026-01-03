"""Water Consumption Monitor Integration for Home Assistant."""
import logging
from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import DOMAIN, PLATFORMS

_LOGGER = logging.getLogger(__name__)


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Set up the Water Consumption Monitor component."""
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Water Consumption Monitor from a config entry."""
    hass.data.setdefault(DOMAIN, {})

    # Criar o coordinator que gerencia a atualização dos dados
    coordinator = WaterConsumptionCoordinator(hass, entry)
    
    await coordinator.async_config_entry_first_refresh()

    hass.data[DOMAIN][entry.entry_id] = coordinator

    # Configurar as plataformas (sensores)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    
    # Registrar handler de opções
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))

    # Registrar apenas serviço de force_update
    async def handle_force_update(call):
        """Handle force_update service call."""
        await coordinator.async_request_refresh()
        _LOGGER.info("Atualização forçada dos dados")

    hass.services.async_register(DOMAIN, "force_update", handle_force_update)

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)

    return unload_ok


class WaterConsumptionCoordinator(DataUpdateCoordinator):
    """Coordenador para gerenciar atualizações de dados de consumo de água."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        """Inicializar o coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(hours=1),  # Atualiza a cada hora
        )
        self.entry = entry
        self._data_source = None

    async def _async_update_data(self):
        """Buscar dados da planilha e processar."""
        try:
            from .data_processor import WaterDataProcessor
            from .spreadsheet_reader import SpreadsheetReader
            from .database_handler import WaterDatabaseHandler
            from .const import SOURCE_TYPE_DATABASE

            config = self.entry.data
            source_type = config.get("source_type")
            
            _LOGGER.info(f"Atualizando dados de fonte: {source_type}")
            
            # Inicializar leitor de dados baseado no tipo de fonte
            if source_type == SOURCE_TYPE_DATABASE or source_type == "database":
                # Usar banco de dados interno
                if self._data_source is None:
                    self._data_source = WaterDatabaseHandler(self.hass)
                raw_data = await self._data_source.get_all_readings()
            else:
                # Usar planilha externa (Google Sheets ou arquivo local)
                if self._data_source is None:
                    self._data_source = SpreadsheetReader(
                        source_type=source_type,
                        config=config
                    )
                # Ler dados da planilha
                raw_data = await self.hass.async_add_executor_job(
                    self._data_source.read_data
                )

            # Processar dados com configuração de tarifas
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
            
            processor = WaterDataProcessor(raw_data, tariff_config)
            processed_data = processor.process()

            return processed_data

        except Exception as err:
            _LOGGER.error(f"Erro ao atualizar dados: {err}")
            import traceback
            _LOGGER.error(traceback.format_exc())
            raise UpdateFailed(f"Erro ao atualizar dados: {err}")


async def async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload config entry when options change."""
    await hass.config_entries.async_reload(entry.entry_id)

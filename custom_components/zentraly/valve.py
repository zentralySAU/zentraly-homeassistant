"""Set up Zentraly valve entities."""

from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .attribute_entities import add_attribute_entities
from .models import ZentralyConfigEntry

PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ZentralyConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add supported valve entities for the entry and its children."""
    add_attribute_entities(entry, "valve", async_add_entities)

from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers.entity import EntityCategory
from .entities import ClimateSummaryEntity
from .model import METRICS

class ClimateSummarySensor(ClimateSummaryEntity,SensorEntity):
    def __init__(self,engine,sid,metric):
        super().__init__(engine,sid,metric,"sensor")
        if metric in ("unavailable","unknown_action","availability_percentage"):
            self._attr_entity_category = EntityCategory.DIAGNOSTIC
        if metric == "availability_percentage":
            self._attr_native_unit_of_measurement = "%"

    @property
    def native_value(self):
        if not self.available:
            return None
        if self.metric == "status":
            return self.engine.view(self.sid)[0]
        return self.engine.data[self.sid][self.metric]

async def async_setup_entry(hass,entry,async_add_entities):
    engine = entry.runtime_data
    async_add_entities([ClimateSummarySensor(engine,sid,m) for sid in engine.systems for m in METRICS])

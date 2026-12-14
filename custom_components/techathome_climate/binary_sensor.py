from homeassistant.components.binary_sensor import BinarySensorEntity
from .entities import ClimateSummaryEntity

class ClimateActive(ClimateSummaryEntity,BinarySensorEntity):
    def __init__(self,engine,sid):
        super().__init__(engine,sid,"active","binary_sensor")

    @property
    def is_on(self):
        if not self.available:
            return None
        d = self.engine.data[self.sid]
        if d["active"]:
            return True
        if d["unknown_action"] or d["unavailable"] or self.engine.conflicts[self.sid] or self.engine.systems[self.sid]["label_id"] not in self.engine.labels:
            return None
        return False

async def async_setup_entry(hass,entry,async_add_entities):
    engine = entry.runtime_data
    async_add_entities([ClimateActive(engine,sid) for sid in engine.systems])

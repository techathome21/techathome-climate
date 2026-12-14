from homeassistant.helpers.entity import Entity, DeviceInfo
from . import DOMAIN, VERSION

class ClimateSummaryEntity(Entity):
    _attr_should_poll = False
    _attr_has_entity_name = True

    def __init__(self,engine,sid,metric,platform):
        self.engine,self.sid,self.metric = engine,sid,metric
        self._attr_unique_id = f"{sid}:{metric}"
        self.entity_id = f"{platform}.{DOMAIN}_{sid}_{metric}"
        self._attr_translation_key = metric
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN,sid)},name="Tech@Home Climate - "+engine.systems[sid]["name"],manufacturer="Tech@Home",sw_version=VERSION)

    @property
    def available(self):
        return self.sid in self.engine.data

    @property
    def extra_state_attributes(self):
        s = self.engine.systems[self.sid]
        return {"scope":"system:"+self.sid,"system_id":self.sid,"system_name":s["name"],
                "label_id":s["label_id"],"icon":s["icon"],"show_active_count":s["show_active_count"],
                "order":s["order"],"tone":self.engine.view(self.sid)[1] if self.available else "error",
                "label_missing":s["label_id"] not in self.engine.labels,
                "conflicts":self.engine.conflicts.get(self.sid,[]),
                "members":self.engine.rows.get(self.sid,[])}

    async def async_added_to_hass(self):
        self.engine.listeners.append(self.async_write_ha_state)
        self.async_on_remove(lambda: self.engine.listeners.remove(self.async_write_ha_state) if self.async_write_ha_state in self.engine.listeners else None)

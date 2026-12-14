"""Add integration once; manage persistent system IDs through options."""
from uuid import uuid4
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers import label_registry as lr
from homeassistant.helpers import selector
from . import DOMAIN

class ClimateConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        if user_input is not None:
            return self.async_create_entry(title="Tech@Home Climate", data={})
        return self.async_show_form(step_id="user", data_schema=vol.Schema({}))

    @staticmethod
    def async_get_options_flow(config_entry):
        return ClimateOptionsFlow(config_entry)

class ClimateOptionsFlow(config_entries.OptionsFlow):
    def __init__(self, entry):
        self.systems = [dict(s) for s in entry.options.get("systems", [])]
        self.selected = None

    async def async_step_init(self, user_input=None):
        options = ["add", "finish"]
        if self.systems:
            options = ["add", "edit", "remove", "finish"]
        return self.async_show_menu(step_id="init", menu_options=options)

    async def async_step_add(self, user_input=None):
        self.selected = None
        return await self.async_step_system(user_input)

    def _choice_schema(self):
        opts = [{"value":s["id"],"label":s["name"]} for s in self.systems]
        return vol.Schema({vol.Required("system"):selector.SelectSelector(
            selector.SelectSelectorConfig(options=opts, mode=selector.SelectSelectorMode.DROPDOWN))})

    async def async_step_edit(self, user_input=None):
        if user_input is not None:
            self.selected = user_input["system"]
            return await self.async_step_system()
        return self.async_show_form(step_id="edit", data_schema=self._choice_schema())

    async def async_step_remove(self, user_input=None):
        if user_input is not None:
            self.systems = [s for s in self.systems if s["id"] != user_input["system"]]
            return await self.async_step_init()
        return self.async_show_form(step_id="remove", data_schema=self._choice_schema())

    async def async_step_system(self, user_input=None):
        old = next((s for s in self.systems if s["id"] == self.selected), {})
        errors = {}
        labels = {l.label_id:l.name for l in lr.async_get(self.hass).async_list_labels()}
        choices = [{"value":k,"label":v} for k,v in sorted(labels.items(),key=lambda x:x[1].casefold())]
        if old.get("label_id") and old["label_id"] not in labels:
            choices.append({"value":old["label_id"],"label":old["label_id"]+" (missing)"})
        if user_input is not None:
            name = user_input["name"].strip()
            if not name:
                errors["name"] = "empty_name"
            elif user_input["label_id"] not in labels:
                errors["label_id"] = "missing_label"
            elif any(s["label_id"] == user_input["label_id"] and s["id"] != self.selected for s in self.systems):
                errors["label_id"] = "duplicate_label"
            elif any(s["name"].casefold() == name.casefold() and s["id"] != self.selected for s in self.systems):
                errors["name"] = "duplicate_name"
            else:
                item = dict(user_input, name=name, id=self.selected or uuid4().hex)
                self.systems = [item if s["id"] == item["id"] else s for s in self.systems] if self.selected else [*self.systems,item]
                return await self.async_step_init()
        defaults = user_input or old
        schema = {
            vol.Required("name", default=defaults.get("name","")):str,
            vol.Required("label_id", **({"default":defaults["label_id"]} if defaults.get("label_id") else {})):
                selector.SelectSelector(selector.SelectSelectorConfig(options=choices,mode=selector.SelectSelectorMode.DROPDOWN)),
            vol.Required("icon", default=defaults.get("icon","mdi:thermostat")):selector.IconSelector(),
            vol.Required("show_active_count", default=defaults.get("show_active_count",True)):bool,
            vol.Required("order", default=defaults.get("order",len(self.systems)+1)):vol.All(vol.Coerce(int),vol.Range(min=0,max=999)),
        }
        return self.async_show_form(step_id="system",data_schema=vol.Schema(schema),errors=errors)

    async def async_step_finish(self, user_input=None):
        return self.async_create_entry(title="",data={"systems":self.systems})

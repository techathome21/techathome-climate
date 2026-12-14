import importlib.util
from pathlib import Path
import unittest
spec=importlib.util.spec_from_file_location("model",Path(__file__).resolve().parents[1]/"custom_components/techathome_climate/model.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class ClimateTests(unittest.TestCase):
    def check(self,rows,expected,tone):
        d=m.summarize(rows)
        for k,v in expected.items():
            self.assertEqual(d[k],v,k)
        self.assertEqual(m.presentation(d)[1],tone)
        self.assertEqual(d["total"],d["enabled"]+d["off"]+d["unavailable"])
        self.assertEqual(d["enabled"],d["active"]+d["idle"]+d["unknown_action"])
        return d
    def test_empty(self):
        self.check([],{"total":0},"neutral")
    def test_heat(self):
        self.check([("heat","heating"),("heat","idle")],{"enabled":2,"active":1,"heating":1,"idle":1},"heat")
    def test_cool(self):
        self.check([("cool","cooling"),("off",None)],{"cooling":1,"off":1},"cool")
    def test_idle(self):
        d=self.check([("heat","idle")],{"active":0,"idle":1},"idle")
        self.assertEqual(m.presentation(d)[0],"Aquecimento em espera")
    def test_missing_action(self):
        self.check([("heat",None)],{"active":0,"unknown_action":1},"idle")
    def test_mixed(self):
        self.check([("heat","heating"),("cool","cooling")],{"mode":"mixed","active":2},"idle")
    def test_all_unavailable(self):
        self.check([("unavailable","heating"),("unknown",None)],{"active":0,"unavailable":2},"error")
    def test_partial(self):
        self.check([("heat","heating"),("unavailable",None)],{"availability_percentage":50},"heat")
    def test_off_stale_action(self):
        self.check([("off","heating")],{"active":0,"off":1},"neutral")
    def test_fan_dry(self):
        self.check([("fan_only","fan"),("dry","drying")],{"active":2,"fan":1,"drying":1},"idle")
    def test_defrost_preheat(self):
        self.check([("heat","defrosting"),("heat","preheating")],{"active":2,"defrosting":1,"preheating":1},"idle")
    def test_action_only_change(self):
        self.assertNotEqual(m.summarize([("heat","idle")]),m.summarize([("heat","heating")]))
if __name__=="__main__":
    unittest.main()

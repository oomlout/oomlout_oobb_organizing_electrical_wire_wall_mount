import unittest

from working_populate import definitions,identity,placements
from working_fit import wire_size
from working_scad import source
from working_assembly import notes


class WireCatalogue(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = definitions()

    def test_coverage(self):
        keys = [identity(p["oobb_details"]) for p in self.items]
        self.assertEqual(len(keys),68)
        self.assertEqual(len(set(keys)),68)
        self.assertFalse(any("[" in key for key in keys))

    def test_hardware(self):
        for item in self.items:
            d = item["oobb_details"]
            walls,locks = placements(d)
            recipe = item["assembly_details"]
            counts = recipe["hardware"]
            self.assertEqual(len(walls),counts.get("wall",{}).get("quantity",0))
            for key in ("nut","bolt"):
                self.assertEqual(len(locks),counts.get(key,{}).get("quantity",0))
            roles = list(counts)+[p["role"] for p in d["printed_pieces"]]
            self.assertCountEqual(roles,[key for s in recipe["steps"] for key in s["add"]])

    def test_insert_bores(self):
        glands = [p["oobb_details"] for p in self.items if p["name"]=="gland"]
        self.assertEqual(sorted(d["diameter"] for d in glands),[3,4,4.5,6])
        self.assertEqual(len({source(d) for d in glands}),4)

    def test_corner_and_overlap(self):
        checked = 0
        for p in self.items:
            d = p["oobb_details"]
            if d["kind"]=="corner":
                self.assertEqual((d["count"],d["pitch"],d["diameter"]),(5,7.5,5))
                self.assertEqual(len(placements(d)[1]),4)
            if d.get("count")==2 and d["diameter"]==8:
                self.assertLess(wire_size(d),d["pitch"])
                self.assertIn("overlap",notes(d))
                checked += 1
        self.assertEqual(checked,2)

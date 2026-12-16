import unittest
from display_topology import Display, classify

class TopologyTests(unittest.TestCase):
    mac=Display("mac",True,0,0,1728,1117)
    first=Display("ext1",False,-3440,0,3440,1440)
    second=Display("ext2",False,-6880,0,3440,1440)
    def test_solo(self):
        t=classify((self.mac,))
        self.assertEqual((t.mode,t.primary,t.control),("solo","mac","mac"))
    def test_single(self):
        t=classify((self.first,self.mac))
        self.assertEqual((t.mode,t.primary,t.control),("single_uw","ext1","mac"))
    def test_dual_order_independent(self):
        t=classify((self.second,self.mac,self.first))
        self.assertEqual((t.mode,t.primary,t.secondary,t.control),("dual_uw","ext1","ext2","mac"))
    def test_wrong_arrangement(self):
        self.assertEqual(classify((self.mac,Display("x",False,1728,0,3440,1440))).mode,"blocked")
    def test_vertical(self):
        self.assertEqual(classify((self.mac,Display("x",False,0,-1440,3440,1440))).mode,"blocked")
    def test_closed_lid(self):
        self.assertEqual(classify((self.first,)).mode,"blocked")
    def test_mirror(self):
        self.assertEqual(classify((self.mac,Display("x",False,-3440,0,3440,1440,True))).mode,"blocked")
    def test_duplicate(self):
        self.assertEqual(classify((self.mac,self.first,self.first)).mode,"blocked")
    def test_non_uw(self):
        self.assertEqual(classify((self.mac,Display("x",False,-1920,0,1920,1080))).mode,"blocked")

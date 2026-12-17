import unittest
from dataclasses import replace
from workspace_planner import Window,Slot,plan

class PlannerTests(unittest.TestCase):
    main=Slot("main","uw","work",1800,1000,100)
    side=Slot("side","uw","reference",1000,1000,20)
    w=Window("a","p","work",80,600,400,focused=True,current_display="uw")
    r=Window("b","p","reference",40,600,400,current_display="uw")
    def p(self,ws,slots=None,stable=True):
        return plan(tuple(ws),tuple(slots or (self.main,self.side)),"p","focus",stable)
    def test_focus(self):
        p=self.p([self.r,self.w]); self.assertEqual(dict(p.assignments),{"a":"main","b":"side"}); self.assertTrue(p.auto_eligible)
    def test_global_fit(self):
        wide=replace(self.r,min_w=1500)
        p=self.p([self.w,wide]); self.assertEqual(dict(p.assignments),{"a":"side","b":"main"})
    def test_pin(self):
        p=self.p([replace(self.w,pinned=True,current_slot="side"),self.r]); self.assertEqual(dict(p.assignments)["a"],"side")
    def test_unknown(self):
        p=self.p([self.w,replace(self.r,project=None)]); self.assertFalse(p.auto_eligible); self.assertIn("b",p.deferred)
    def test_overflow(self):
        p=self.p([self.w,self.r,replace(self.r,id="c")]); self.assertEqual(len(p.deferred),1); self.assertFalse(p.auto_eligible)
    def test_protected_pin_reserves(self):
        p=self.p([replace(self.w,pinned=True,protected=True,current_slot="main"),self.r]); self.assertNotIn("main",dict(p.assignments).values()); self.assertFalse(p.auto_eligible)
    def test_cross_display(self):
        p=self.p([replace(self.w,current_display="mac")]); self.assertFalse(p.auto_eligible)
    def test_inactive(self):
        self.assertFalse(self.p([replace(self.w,project="q")]).auto_eligible)
    def test_unstable(self):
        self.assertFalse(self.p([self.w],stable=False).auto_eligible)
    def test_order_independent(self):
        self.assertEqual(self.p([self.w,self.r]),self.p([self.r,self.w],(self.side,self.main)))
    def test_control_isolation(self):
        p=self.p([replace(self.w,role="control")]); self.assertIn("a",p.deferred)
    def test_conflicting_pin(self):
        with self.assertRaises(ValueError):
            self.p([replace(self.w,pinned=True,current_slot="main"),replace(self.r,pinned=True,current_slot="main")])

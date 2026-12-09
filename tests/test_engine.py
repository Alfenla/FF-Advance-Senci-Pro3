import unittest
from engine import generate_sensitivity,calibrate_sensitivity
class EngineTests(unittest.TestCase):
 def test_generate_deterministic_bounded(self):
  d={"device":{"ram_gb":6,"dpi":420,"screen_inches":6.5,"touch_hz":120,"target_fps":60,"performance":"mid"},"play_style":"balanced","control":"two_finger"}
  a=generate_sensitivity(d);self.assertEqual(a,generate_sensitivity(d));self.assertTrue(all(0<=v<=200 for v in a["settings"].values()))
 def test_invalid_dpi(self):
  with self.assertRaises(ValueError):generate_sensitivity({"device":{"dpi":5000}})
 def test_calibrate(self):
  r=calibrate_sensitivity({"settings":{"general":150,"red_dot":150,"2x":150,"4x":150,"sniper":90,"free_look":120},"overshoot":30,"undershoot":10,"tracking_score":40,"stability_score":50})
  self.assertIn("applied_delta",r["calibration"]);self.assertTrue(all(0<=v<=200 for v in r["settings"].values()))
if __name__=="__main__":unittest.main()

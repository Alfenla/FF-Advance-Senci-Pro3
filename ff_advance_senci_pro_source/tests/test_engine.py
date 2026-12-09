import unittest
from engine import generate_sensitivity, calibrate_sensitivity

class EngineTests(unittest.TestCase):
    def test_generator_is_deterministic_and_bounded(self):
        data={"device":{"ram_gb":6,"dpi":420,"screen_inches":6.5,"performance":"mid"},"play_style":"balanced","control":"two_finger"}
        result=generate_sensitivity(data)
        self.assertEqual(result,generate_sensitivity(data))
        self.assertTrue(all(0<=v<=200 for v in result["settings"].values()))
    def test_calibration(self):
        result=calibrate_sensitivity({"settings":{"general":150,"red_dot":150,"2x":150,"4x":150,"sniper":90,"free_look":120},"overshoot":40,"undershoot":10,"tracking_score":45})
        self.assertIn("general",result["settings"])

if __name__=="__main__": unittest.main()
"""Synthetic-only unit tests. No actual producer claim or input native."""
import copy,json,tempfile,unittest
from pathlib import Path
from verify_exact_silent_video_clock import check_probe,ClockMismatch
from prepare_F7_quarantined_derived import check_allowed_directory,safe_json
class ClockTests(unittest.TestCase):
    def probe(self):
        return {"streams":[{"codec_type":"video","width":270,"height":480,"r_frame_rate":"120/2","time_base":"2/120000","tags":{"format":"synthetic"},"disposition":{"default":1}}],"frames":[{"media_type":"video","best_effort_timestamp":i*1000} for i in range(3)]}
    def validate(self,p):return check_probe(p,270,480,60,"1/60000",3,1000)
    def test_incidental_metadata_and_rational_equality(self):self.assertEqual(self.validate(self.probe())["actual_frame_count"],3)
    def test_audio_stream_rejected(self):
        p=self.probe();p["streams"].append({"codec_type":"audio"})
        with self.assertRaises(ClockMismatch):self.validate(p)
    def test_wrong_dimension_rejected(self):
        p=self.probe();p["streams"][0]["width"]=271
        with self.assertRaises(ClockMismatch):self.validate(p)
    def test_wrong_fps_rejected(self):
        p=self.probe();p["streams"][0]["r_frame_rate"]="59/1"
        with self.assertRaises(ClockMismatch):self.validate(p)
    def test_wrong_timebase_rejected(self):
        p=self.probe();p["streams"][0]["time_base"]="1/15360"
        with self.assertRaises(ClockMismatch):self.validate(p)
    def test_nonzero_first_pts_rejected(self):
        p=self.probe();p["frames"][0]["best_effort_timestamp"]=1
        with self.assertRaises(ClockMismatch):self.validate(p)
    def test_wrong_later_pts_rejected(self):
        p=self.probe();p["frames"][1]["best_effort_timestamp"]=1001
        with self.assertRaises(ClockMismatch):self.validate(p)
    def test_missing_frame_rejected(self):
        p=self.probe();p["frames"].pop()
        with self.assertRaises(ClockMismatch):self.validate(p)
    def test_frame_media_type_rejected(self):
        p=self.probe();p["frames"][0]["media_type"]="audio"
        with self.assertRaises(ClockMismatch):self.validate(p)
class QuarantineShapeTests(unittest.TestCase):
    def test_reject_extra_or_missing(self):
        with tempfile.TemporaryDirectory() as temp:
            d=Path(temp);(d/"synthetic.json").write_text("{}")
            check_allowed_directory(d,{"synthetic.json"})
            (d/"unexpected.blend").write_text("simulation fixture")
            with self.assertRaises(ValueError):check_allowed_directory(d,{"synthetic.json"})
            with self.assertRaises(ValueError):check_allowed_directory(d,{"synthetic.json","not-present.mp4"})
    def test_reject_symlink(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp);d=p/"output";d.mkdir();x=p/"fixture.json";x.write_text("{}");(d/"synthetic.json").symlink_to(x)
            with self.assertRaises(ValueError):check_allowed_directory(d,{"synthetic.json"})
    def test_reject_inline_binary_private_id(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)/"synthetic.json";p.write_text(json.dumps({"synthetic_safe":True}));self.assertEqual(safe_json(p),{"synthetic_safe":True})
            p.write_text(json.dumps({"synthetic":"lib"+"file_"+"X"*25}))
            with self.assertRaises(ValueError):safe_json(p)
if __name__=="__main__":unittest.main()

"""Generated synthetic proof fixture only; real historical source/native/receipts remain private."""
import copy,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image
import creative_v2_legacy_observed as v
from check_remote_native import Blocked,sha,digest,utc
H='a'*64;S='b'*64;R='c'*64
def t(s):return f"2020-01-01T00:00:{s:02d}Z"

class LegacyBoundsFixture(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.r=Path(self.tmp.name)
        self.native=self.r/'current.blend';self.native.write_text('SYNTHETIC NOT ACTUAL NATIVE')
        self.ns=sha(self.native);self.original_rows=[];self.rows=[];self.stamps=[]
        log=['Blender 4.3.2','Read blend: "'+str(self.native)+'"']
        for i in (0,1):
            p=self.r/f'f{i:04d}.png';Image.new('RGB',(360,640),(10+i,20,30)).save(p);ref=self.ref(p);rh=v.rgb(p)
            log += [f'ACTUAL_NATIVE_RENDER_START V2 {i} {self.ns}',f'Fra:{i} Rendering 20 / 20 samples',f"Saved: '{p}'",f'ACTUAL_NATIVE_RENDER_END V2 {i} {ref["sha256"]} 0.5']
            self.original_rows.append({'ordinal':i,'output_pts':256*i,'output_time_base':'1/15360','native_scene_sha256':self.ns,'actual_raw_frame':ref,'actual_raw_decoded_rgb_sha256':rh})
            self.rows.append({'ordinal':i,'pts':1000*i,'historical_output_pts':256*i,'historical_output_time_base':'1/15360','canonical_output_time_base':'1/60000','native_sha256':self.ns,'actual_raw_frame':ref,'raw_rgb_sha256':rh,'actual_saved_log_path':str(p)})
            self.stamps.append({'ordinal':i,'actual_raw_mtime_utc':t(i+3),'actual_raw_sha256':ref['sha256'],'actual_raw_rgb_sha256':rh})
        log += [f'ACTUAL_NATIVE_RENDER_BATCH_COMPLETE V2 [0, 1] {self.ns}','Blender quit'];self.log=self.r/'old.log';self.log.write_text('\n'.join(log)+'\n')
        self.old=self.dump('old.json',{'status':'ACTUAL_CURRENT_LOCAL_SCENE01_V2_NATIVE_CHUNK','scene_id':'SCENE01','version':'V2','provider':'ACTUAL_CURRENT_LOCAL_SCENE01_V2_CREATIVE','native_scene_sha256':self.ns,'original_source_event_reference':S,'raw_current_native_only':True,'creative_output_clock':True,'final_scene_qa_or_cold_pass':False,'actual_render_log':self.ref(self.log),'actual_recorded_utc':t(6),'rows':self.original_rows})
        self.mock=patch.multiple(v,SCENE_NATIVE=self.ns,SOURCE=S,ACTUAL_PR_R3={self.old['sha256']:(sha(self.log),[0,1])});self.mock.start();self.addCleanup(self.mock.stop)
        self.obs={'schema':'jax-creative-v2-pr-r3-historical-bounds-observation/1','actual_original_receipt_sha256':self.old['sha256'],'actual_native_sha256':self.ns,'actual_log_sha256':sha(self.log),'actual_source_sha256':S,'actual_observed_producer_process_exit_code':0,
          'observation_type':'ACTUAL_FILESYSTEM_AND_GENUINE_PRODUCER_EXIT_REPORT_NOT_EXACT_HISTORICAL_RUNTIME','actual_known_blender_version':'4.3.2','actual_known_engine':'BLENDER_EEVEE_NEXT','actual_known_samples':20,'actual_known_threads_from_observed_command':2,'actual_known_dimensions':[360,640],'actual_known_fps':'60','actual_unknown_fields':list(v.UNKNOWN),'actual_historical_gpu_device_backend_driver':None,'actual_exact_start_utc':None,'actual_exact_end_utc':None,'actual_old_receipt_recorded_utc':t(6),'actual_original_scope_not_new_approval':True,'actual_observer_role':'COORDINATOR_DIRECT_FILE_CHECK_AND_PRODUCER_EXIT_REPORT','actual_launch_interval_utc':[t(2),t(3)],'actual_completion_interval_utc':[t(4),t(6)],'actual_log_birth_utc':t(2),'actual_log_mtime_utc':t(5),'actual_raw_saved_mtime_observations':self.stamps,'actual_observed_utc':t(7)}
        self.runtime={'history_mode':'CURRENT_NATIVE_BOUNDED_LEGACY_PR_R3','historical_unknown_fields':list(v.UNKNOWN),'historical_gpu_device_backend_driver':None,'historical_exact_process_times':None,'does_not_assert_historical_driver_equivalence':True,'actual_blender_version':'Blender 4.3.2','actual_render_engine':'BLENDER_EEVEE_NEXT','samples':20,'threads':2,'dimensions':[360,640],'fps':'60'}
        self.chunk={'schema':v.SCHEMA,'provider':'ACTUAL_LOCAL_CREATIVE_V2','native_sha256':self.ns,'actual_clean_reopened_native_sha256':self.ns,'actual_render_runtime_sha256':R,'historical_exact_start_utc':None,'historical_exact_end_utc':None,'historical_gpu_device_backend_driver':None,'historical_unknown_fields':list(v.UNKNOWN),'no_historical_metadata_invented':True,'actual_original_receipt':self.old,'actual_render_log':self.ref(self.log),'actual_historical_observation_receipt':self.dump('observation.json',self.obs),'actual_launch_interval_utc':[t(2),t(3)],'actual_completion_interval_utc':[t(4),t(6)],'actual_loaded_native_log_path':str(self.native),'rows':self.rows}
        self.plan=self.dump('creative-plan.json',{'target_range':[0,213],'target_fps':'60','target_time_base':'1/60000','target_first_pts':0});self.packet={'creative_plan':self.plan,'episode':'PRINCIPAL','scene_id':'SCENE01','source':{'video':{'sha256':S}},'candidate':{'native_scene':self.ref(self.native),'actual_render_runtime_sha256':R}}
    def ref(self,p):return {'path':str(p.relative_to(self.r)),'sha256':sha(p),'bytes':p.stat().st_size}
    def dump(self,n,x):p=self.r/n;p.write_text(json.dumps(x));return self.ref(p)
    def check(self):return v.validate_legacy_pr_chunk(self.packet,self.r,self.chunk,self.ns,utc(t(1)),self.runtime)
    def test_actual_shaped_synthetic_bounds_only(self):
        self.assertEqual(self.check(),utc(t(6)))
    def test_reject_invented_old_driver_or_exact_time(self):
        self.chunk['historical_exact_end_utc']=t(4)
        with self.assertRaisesRegex(Blocked,'explicitly preserve actual unknown'):self.check()
        self.chunk['historical_exact_end_utc']=None;self.runtime['historical_gpu_device_backend_driver']='pretend current GPU'
        with self.assertRaisesRegex(Blocked,'silently upgraded'):self.check()
    def test_reject_unpinned_original_wrong_saved_and_bounds(self):
        real=self.chunk['actual_original_receipt'];self.chunk['actual_original_receipt']=self.ref(self.log)
        with self.assertRaisesRegex(Blocked,'not specifically known'):self.check()
        self.chunk['actual_original_receipt']=real;self.rows[0]['actual_saved_log_path']='/fake/f0000.png'
        with self.assertRaisesRegex(Blocked,'raw/native/PTS'):self.check()
        self.rows[0]['actual_saved_log_path']=str(self.r/'f0000.png');self.obs['actual_completion_interval_utc']=[t(4),t(3)];self.chunk['actual_historical_observation_receipt']=self.dump('observation.json',self.obs);self.chunk['actual_completion_interval_utc']=[t(4),t(3)]
        with self.assertRaisesRegex(Blocked,'interval bounds invalid'):self.check()
    def test_exact_rational_clock_conversion_not_old_integer_parity(self):
        self.assertEqual(self.check(),utc(t(6)))
        self.rows[1]['pts']=256
        with self.assertRaisesRegex(Blocked,'raw/native/PTS'):self.check()
        self.rows[1]['pts']=1000;self.rows[1]['historical_output_pts']=1000
        with self.assertRaisesRegex(Blocked,'raw/native/PTS'):self.check()
        self.rows[1]['historical_output_pts']=256;self.rows[1]['canonical_output_time_base']='1/15360'
        with self.assertRaisesRegex(Blocked,'raw/native/PTS'):self.check()
        self.rows[1]['canonical_output_time_base']='1/60000'
        self.packet['creative_plan']=self.dump('wrong-plan.json',{'target_range':[0,213],'target_fps':'60','target_time_base':'1/15360','target_first_pts':0})
        with self.assertRaisesRegex(Blocked,'authorized current creative target clock'):self.check()
    def test_reject_later_exact_runtime_mismatch_or_missing(self):
        with self.assertRaisesRegex(Blocked,'missing actual runtime marker'):v.check_exact_pr_runtime_log(self.chunk,self.r,self.runtime,self.ns,'SYNTHETIC no logged runtime')
if __name__=='__main__':unittest.main()

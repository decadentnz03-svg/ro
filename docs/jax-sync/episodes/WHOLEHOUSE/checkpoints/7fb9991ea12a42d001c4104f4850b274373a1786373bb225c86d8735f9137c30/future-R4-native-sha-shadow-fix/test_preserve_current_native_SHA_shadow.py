"""Synthetic unit fixture only: no real CI identity, authority, render or output publication."""
import json,os,tempfile,unittest,hashlib
from pathlib import Path
from unittest.mock import patch
from PIL import Image
import verify_creative_R4_three_anchor_derived as v
from safe_generated_png_package import package_generated_png,sha

def put(path,value):
    path.write_text(json.dumps(value,indent=2)+"\n")
    return path

class NativeIdentityRegression(unittest.TestCase):
    def test_envelope_returns_true_sha_and_not_last_frame_ordinal(self):
        # Deliberate isolated synthetic mock not representing any real run.
        with tempfile.TemporaryDirectory(prefix="SYNTHETIC-NATIVE-IDENTITY-UNIT-ONLY-") as t:
            p=Path(t);d=p/"derived";d.mkdir();docs=p/"creative";docs.mkdir();base_docs=p/"base";base_docs.mkdir()
            gh={"GITHUB_RUN_ID":"999999999999","GITHUB_RUN_ATTEMPT":"999","GITHUB_SHA":"d"*40,"GITHUB_WORKFLOW":"SYNTHETIC UNIT TEST ONLY"}
            native="a"*64;base="b"*64;workflow=p/"synthetic-workflow.txt";workflow.write_text("synthetic test only\n")
            put(docs/"inventory.json",{"unit":True});put(base_docs/"inventory.json",{"synthetic":True})
            auth=put(p/"synthetic-scope.json",{"status":"ROOT_AUTHORIZED_ONE_WHOLEHOUSE_CREATIVE_R4_THREE_ANCHOR_TECHNICAL_PROBE","actual_ordinals":v.ORD,"standard_runner_count":1,"no_full_render_or_formal_scene_pass":True,"workflow_sha256":sha(workflow),"creative_inventory_sha256":sha(docs/"inventory.json"),"base_F7_inventory_sha256":sha(base_docs/"inventory.json"),"actual_current_creative_numeric_sha256":v.NUMERIC,"creative_anchor_witness_sha256":v.CONTACT,"actual_current_cloud_native_sha256":v.NATIVE})
            b={"actual_github":gh,"actual_current_public_numeric_sha256":v.NUMERIC,"actual_current_hosted_fresh_native_sha256":native,"exact_public_base_raw_native_sha256":base,"actual_current_cloud_native_sha256":v.NATIVE,"actual_same_native_binary_claim":False}
            f={"actual_github":gh,"actual_new_transient_native_sha256":base,"actual_clean_reopened_native_sha256":base,"no_native_or_source_artifact":True,"formal_scene_pass":False,"whole_scene_technical_only":True}
            rows=[];original=[]
            for ordinal in v.ORD:
                name=f"Agent4-WHOLEHOUSE-Creative-R4-technical-f{ordinal:04}.png";raw=p/name
                Image.new("RGB",(360,640),(ordinal%255,9,11)).save(raw)
                row=package_generated_png(raw,d/name,360,640)
                rows.append({"ordinal":ordinal,"actual_image_name":name,"pts":ordinal*1000,"time_base":"1/60000",**row})
                original.append({"ordinal":ordinal,"actual_image_name":name,"pts":ordinal*1000,"actual_current_hosted_native_sha256":native,"actual_raw_png_sha256":row["actual_transient_raw_sha256"]})
            r={"actual_github":gh,"actual_current_public_numeric_sha256":v.NUMERIC,"actual_anchor_expected_contact_sha256":v.CONTACT,"actual_new_transient_clean_native_build":b,"actual_current_hosted_native_sha256":native,"actual_current_cloud_native_sha256":v.NATIVE,"actual_same_binary_claim":False,"actual_no_caption_or_audio":True,"rows":original}
            put(d/v.BASE,f);put(d/v.BUILD,b);put(d/v.RENDER,r)
            m={"actual_github":gh,"actual_public_auth_pin_sha256":sha(auth),"actual_authorized_workflow_sha256":sha(workflow),"actual_creative_inventory_sha256":sha(docs/"inventory.json"),"actual_base_F7_inventory_sha256":sha(base_docs/"inventory.json"),"actual_current_creative_numeric_sha256":v.NUMERIC,"actual_anchor_expected_contact_sha256":v.CONTACT,"actual_current_hosted_native_sha256":native,"actual_fresh_public_F7_scaffold_sha256":base,"actual_current_cloud_native_sha256":v.NATIVE,"no_native_source_or_audio_artifact":True,"no_old_F7_pixels":True,"actual_source_cold_and_scene_PASS":False,"actual_frames":rows,"actual_output_sha256":{k:sha(d/k) for k in v.NAMES-{v.PACKAGE}}}
            put(d/v.PACKAGE,m)
            # Test env is synthetic and only exists inside this unit test, never a real hosted observation.
            with patch.dict(os.environ,{"GITHUB_ACTIONS":"true",**gh},clear=False):
                observed=v.envelope(d,docs,base_docs,workflow,auth)[-1]
                self.assertEqual(observed,native)
                self.assertIsInstance(observed,str)
                self.assertTrue(v.hex64(observed))
                self.assertNotEqual(observed,v.ORD[-1])
                # Fail closed even when a malicious output summary tries an integer identity.
                m["actual_current_hosted_native_sha256"]=v.ORD[-1];put(d/v.PACKAGE,m)
                with self.assertRaises(ValueError):v.envelope(d,docs,base_docs,workflow,auth)

if __name__=="__main__":unittest.main()

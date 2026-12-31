"""Only synthetic PNG/metadata and native-structure fixtures; no source or real Blender/GitHub job."""
import ast,copy,hashlib,io,struct,zlib,unittest
from pathlib import Path
from PIL import Image,PngImagePlugin
from check_remote_native import Blocked,digest
from compare_R5d_material_diagnostic import compare,validate_diagnostic
S=lambda n:f"{n:064x}"
src=Path(__file__).with_name('diagnose_scene001_R5d_material_state.py').read_text()
fun=next(x for x in ast.parse(src).body if isinstance(x,ast.FunctionDef) and x.name=='packed_container_descriptors')
ns={'hashlib':hashlib,'struct':struct,'zlib':zlib};exec(compile(ast.Module(body=[fun],type_ignores=[]),'<synthetic-PNG-only-test>','exec'),ns)
describe=ns['packed_container_descriptors']
def png(note,color=(8,16,24,255)):
    im=Image.new('RGBA',(4,4),color);out=io.BytesIO();info=PngImagePlugin.PngInfo();info.add_text('test-only',note)
    im.save(out,format='PNG',pnginfo=info);return out.getvalue()
def fixture(packed,token,semantic_delta=False):
    p=describe(packed);rgba=Image.open(io.BytesIO(packed)).convert('RGBA').tobytes()
    actual_sem={'source':'FILE','size':[4,4],'color_space':'sRGB','alpha_mode':'STRAIGHT','decoded_float32_RGBA_sha256':S(100 if not semantic_delta else 101),'decoded_RGBA8_sha256':hashlib.sha256(rgba).hexdigest(),'decoded_available':True,'finite':True,'is_float':False,'channels':4,'depth':32,'use_view_as_render':False}
    legacy_img={'source':'FILE','size':[4,4],'fake_user':True,'packed_sha256':p['sha256']}
    img={'legacy_static_image_row':legacy_img,'actual_packed_container':p,'decoded_semantic_identity':actual_sem}
    legacy=[{'material':'synthetic','nodes':[{'name':'Texture','type':'ShaderNodeTexImage','inputs':{},'actual_image_pixels':{'rgba8_sha256':actual_sem['decoded_RGBA8_sha256'],'packed_sha256':p['sha256'],'size':[4,4]}}],'links':[]}]
    sem=copy.deepcopy(legacy);sem[0]['nodes'][0]['actual_image_pixels']=actual_sem;sem[0]['explicit_material_render_properties']={'roughness':.5}
    meshes={'fake_mesh_hash_only':S(2)};acts={};objects={};noncash={'synthetic':{'nodes':[],'links':[]}};images={'synthetic image':legacy_img}
    components={'all_meshes_and_UV':digest(meshes),'exact_cash_mesh_UV':S(7),'existing_packed_images':digest(images),'noncash_materials':digest(noncash),'other_action_channels':digest(acts),'world':S(8),'objects_static':digest(objects),'settings':{}}
    static={'phase':'SYNTHETIC_TEST_ONLY','actual_legacy_components':components,'actual_legacy_image_rows':images,'actual_mesh_UV_id_hashes':meshes,'actual_action_channel_hashes':acts,'actual_non_cash_material_rows':noncash,'actual_objects_static_records':objects}
    agg=digest({'locked_noncash_native_static_inputs':components,'actual_cash_mesh_UV':S(7),'actual_cash_print_packed_sha256':S(9),'original_rig_sha256':S(10),'original_misc_sha256':S(11)})
    states=[]
    for f in (48,77,90,93):
        w={'lighting':{'material_state_sha256':digest(legacy)},'synthetic_semantics_only':f}
        states.append({'ordinal':f,'source_pts':f*512,'actual_legacy_material_state_sha256':digest(legacy),'actual_legacy_material_rows':legacy,
          'actual_legacy_material_id_hashes':{'synthetic':digest(legacy[0])},'actual_semantic_diagnostic_only_rows':sem,'actual_semantic_diagnostic_only_sha256':digest(sem),
          'actual_semantic_diagnostic_only_material_id_hashes':{'synthetic':digest(sem[0])},'actual_material_image_binding_names':{'synthetic/Texture':'synthetic image'},
          'actual_normalized_world_row':{'ordinal':f,'source_pts':f*512,'fresh_native_sha256':S(token),'evaluated_world':w,'world_sha256':digest(w)}})
    return {'status':'ACTUAL_NATIVE_MATERIAL_DIAGNOSTIC_ONLY_NO_RENDER_NO_STITCH_NO_SOURCE_QA','actual_render_call_count':0,'renderer_never_invoked':True,
        'actual_source_media_accessed':False,'actual_source_qa_pass':False,'no_raw_pixels_native_or_rig_artifact':True,'clean_reopen_actual':True,
        'fresh_native_sha256':S(token),'actual_clean_reopened_native_sha256':S(token),'actual_all16_original_rig_fingerprint_equal':True,
        'original_rig_sha256':S(10),'original_misc_sha256':S(11),'legacy_static_world_sha256':agg,'actual_dependency_audit_sha256':S(12),
        'actual_cash_source_variant_packed_sha256':S(9),'actual_cash_geometry_UV_sha256':S(7),
        'legacy_static_inputs':{'fresh_native_sha256':S(token),'rows':[static,static]},'actual_material_images_after_clean_reopen':{'synthetic image':img},'actual_material_states':states}

class SyntheticDiagnostic(unittest.TestCase):
    def test_png_text_metadata_change_identified_no_pixels(self):
        x,y=png('one'),png('two')
        self.assertNotEqual(hashlib.sha256(x).digest(),hashlib.sha256(y).digest())
        self.assertEqual(Image.open(io.BytesIO(x)).tobytes(),Image.open(io.BytesIO(y)).tobytes())
        a,b=describe(x),describe(y);self.assertEqual(a['IDAT_combined_sha256'],b['IDAT_combined_sha256'])
        self.assertEqual([c['type'] for c,z in zip(a['chunks'],b['chunks']) if c['payload_sha256']!=z['payload_sha256']],['tEXt'])
        self.assertNotIn('payload',a['chunks'][0])
    def test_corrupt_png_crc_rejected(self):
        x=bytearray(png('one'));x[29]^=1
        with self.assertRaises(AssertionError):describe(bytes(x))
    def test_non_png_metadata_hash_only(self):self.assertEqual(describe(b'not PNG')['format'],'OTHER_OR_UNKNOWN')
    def test_metadata_only_new_diagnostic_does_not_retroactively_stitch(self):
        r=compare(fixture(png('one'),50),fixture(png('two'),51))
        self.assertTrue(r['actual_render_relevant_material_and_world_witnesses_equal_in_new_no_render_diagnostics'])
        self.assertTrue(r['only_legacy_packed_images_component_differs'])
        self.assertFalse(r['historical_pilot_stitch_authorized'])
    def test_decoded_real_color_difference_not_semantic_equivalence(self):
        r=compare(fixture(png('one'),50),fixture(png('two',(90,16,24,255)),51,True))
        self.assertFalse(r['actual_render_relevant_material_and_world_witnesses_equal_in_new_no_render_diagnostics'])
    def test_false_material_state_digest_rejected(self):
        a=fixture(png('one'),50);a['actual_material_states'][0]['actual_legacy_material_state_sha256']=S(99)
        with self.assertRaisesRegex(Blocked,'state digest differs'):validate_diagnostic(a)
    def test_nonimage_property_cannot_be_dropped(self):
        a=fixture(png('one'),50);row=a['actual_material_states'][0];row['actual_semantic_diagnostic_only_rows'][0]['nodes'][0]['inputs']['unapproved_property']=3
        row['actual_semantic_diagnostic_only_sha256']=digest(row['actual_semantic_diagnostic_only_rows'])
        row['actual_semantic_diagnostic_only_material_id_hashes']['synthetic']=digest(row['actual_semantic_diagnostic_only_rows'][0])
        with self.assertRaisesRegex(Blocked,'semantic material mapping changed'):validate_diagnostic(a)
    def test_render_claim_rejected(self):
        a=fixture(png('one'),50);a['actual_render_call_count']=1
        with self.assertRaisesRegex(Blocked,'no-render clean reopen identity'):validate_diagnostic(a)

if __name__=='__main__':unittest.main()

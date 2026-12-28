import { SceneEngine } from 'upstream-engine';
import { createSceneFromPreset } from 'upstream-presets';

// The upstream native SceneEngine, geometry, textures, animation and lighting
// are unchanged. Only the camera composition, frame time and seed are ours.
const shots = {
  '01-town-avenue': {preset:'city', eye:[10,8.6,21], at:[0,3,-4], t:2.15},
  '02-obby-plaza': {preset:'roblox_obby', eye:[7.3,4.9,12.4], at:[-.35,1,-1.8], t:1.15},
  '03-sunset-valley': {preset:'voxel_sunset_valley', eye:[3.8,3.6,10.2], at:[0,2.25,-4.1], t:1.70}
};
window.takeWildcraftShot = async (id) => {
  const s = shots[id];
  if(!s) throw Error('Unknown shot');
  let state=102132;
  Math.random=()=>((state=(Math.imul(state,1664525)+1013904223)>>>0)/4294967296);
  const engine=new SceneEngine(document.getElementById('stage'),{});
  const scene=createSceneFromPreset(s.preset,s.preset,s.preset);
  scene.camera.mode='fixed';
  engine.syncScene(scene,null,'translate',false,false,false,s.t);
  engine.setCameraPose(s.eye,s.at);
  await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
  engine.renderer.render(engine.scene,engine.activeCamera);
  const gl=engine.renderer.getContext(); gl.finish();
  const data=engine.renderer.domElement.toDataURL('image/png');
  return {id,preset:s.preset,frameSeconds:s.t,camera:{eye:s.eye,target:s.at},objectCount:scene.objects.length,
    triangles:engine.renderer.info.render.triangles,width:engine.renderer.domElement.width,height:engine.renderer.domElement.height,data};
};
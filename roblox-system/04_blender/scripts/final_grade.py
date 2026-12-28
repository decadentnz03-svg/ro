"""Kreelux finishing nodes; apply only after approval and 5–10 look-change stills."""
import bpy
def apply_grade(scene):
 scene.use_nodes=True;t=scene.node_tree;t.nodes.clear();n=t.nodes;l=t.links
 r=n.new('CompositorNodeRLayers')
 balance=n.new('CompositorNodeColorBalance');balance.correction_method='LIFT_GAMMA_GAIN';balance.lift=(1.008,1.0,.992);balance.gamma=(1.018,1.0,.986);balance.gain=(1.025,1.0,.97)
 bloom=n.new('CompositorNodeGlare');bloom.glare_type='FOG_GLOW';bloom.quality='HIGH';bloom.threshold=1.;bloom.size=8;bloom.mix=0.
 mix=n.new('CompositorNodeMixRGB');mix.blend_type='MIX';mix.inputs[0].default_value=.45
 l.new(r.outputs['Image'],balance.inputs['Image']);l.new(balance.outputs[0],bloom.inputs[0]);l.new(balance.outputs[0],mix.inputs[1]);l.new(bloom.outputs[0],mix.inputs[2])
 # Blender 4.3 scene compositor output. In Blender 5 the compositor uses Group Output; fail explicitly if absent.
 c=n.new('CompositorNodeComposite');l.new(mix.outputs[0],c.inputs['Image'])
 return t

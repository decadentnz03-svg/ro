#!/usr/bin/env python3
"""Read-only exact historical static scope regression, no current clip/final review claim.
Run with private original current candidate and original canonical checker.
"""
import argparse,copy,pathlib
import pr_scene2_source_context_rehydration as w
p=argparse.ArgumentParser();p.add_argument('--project-root',type=pathlib.Path,required=True);p.add_argument('--ledger',type=pathlib.Path,required=True);p.add_argument('--canonical-dir',type=pathlib.Path,required=True);z=p.parse_args()
root=z.project_root.resolve();c=w.prior.load_canonical(z.canonical_dir);l=w.prior.load(z.ledger);scene=l['scenes'][1]
args=[c,l,scene,w.load_ref(root,w.SHEET),w.load_ref(root,w.EQUIV),w.load_ref(root,w.HISTORIC),w.load_ref(root,w.SCOPE),w.load_ref(root,w.START),root]
expected=w.scope_identity(*args);new=w.rehydrated_sheet(args[3],expected)
assert args[3]['source_context']==expected and new['source_context']['normal_silent_clip']==w.NEW_NORMAL and new['source_context']['slow_silent_clip']==w.NEW_SLOW and new['source_context']['frames']==expected['frames']
def blocked(idx,mutate):
 a=args.copy();a[idx]=copy.deepcopy(a[idx]);mutate(a[idx])
 try:w.scope_identity(*a)
 except (ValueError,KeyError):return
 raise AssertionError('Incorrect source scope accepted')
blocked(1,lambda x:x.update(episode='OTHER'))
blocked(2,lambda x:x['intent_sheet'].update(sha256='0'*64))
blocked(3,lambda x:x['source_context']['normal_silent_clip'].update(sha256='0'*64))
blocked(4,lambda x:x['actual_current_rehydrated_source_clips']['exact_silent_quarter']['actual_pts'].__setitem__(50,0))
blocked(5,lambda x:x['exact_silent_normal'].update(sha256='a'*64))
blocked(6,lambda x:x['remote_predecessor_bridge'].update(sha256='b'*64))
blocked(7,lambda x:x.update(attempt_started_utc='2026-12-31T00:00:00Z'))
print('Exact original historical scope static PASS; 7/7 wrong-scope mutations blocked; no current media or scene PASS asserted.')

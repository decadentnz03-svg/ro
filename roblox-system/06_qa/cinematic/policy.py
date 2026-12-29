"""Numerical acceptance defaults. Guide-derived versus team-derived thresholds are explicit.
No reference images or source video are embedded in this module.
"""
VERSION='cinematic-gate/1.0'
COLLISION_METHOD='evaluated-volume-frustum-v2'
FPS=24
PREVIEW=(270,480)
PLAYER={'fov':[55,70],'height_studs':[7,13],'pitch':[-30,-15],'distance_studs':[9,16]}
# Composition categories are the *measured* thresholds in pipeline.md 142–145.
# Ratios are camera_and_shots.md 59–60, with a two-percentage-point quantization tolerance.
COMPOSITION={'wide_full':(.45,.55),'medium':(.30,.40),'close':(.10,.15),'insert':(.05,.10),'people_2plus':(.40,.60)}
RATIO_TOL=.02
MIN_PLAYER=.60
SAME_PLACE_DISTANCE=30.0
CUT_MIN_ANGLE=30.0
CUT_MIN_SCALE=1.5
PUNCH_MIN_SCALE=1.6
SOURCE_RANGES={'BAO':{'strong_events_per_min':[43,52],'median_segment':[1.13,1.30]},'MUC':{'strong_events_per_min':[35,40],'median_segment':[1.42,1.50]},'DOI':{'strong_events_per_min':[36,48],'median_segment':[1.25,1.50]}}
# These are project QA tripwires calibrated from actual 3 private references and EP2/EP3 errors.
# They are not quoted source mandates and can be scoped by a reviewed narrative exception.
MAX_MEDIAN_SEGMENT=2.6
MAX_FAMILY_SHARE=.45
MAX_REPEATED_COMPOSITION=.15
MIN_INTRASHOT_MAD=.012
MAX_NEAR_STATIC=.12
CUT_MAD=.10
DUPLICATE_MAD=.03
MIN_CUT_DETECTION=.90

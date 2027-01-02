# Actual hosted WHOLEHOUSE F7 full369: preserve completed derived media before ephemeral runner cleanup

Actual standard runner workflow 53053778032 job 164282152399 at immutable head dbab8ffea15412519d3febb13820955170eb29f5 saved 369 actual distinct ordinal/raw SHA rows, 31 complete contiguous batches, one fresh native SHA-256 82d95ea72919a722500321f21413314f11689a4f90cebb90bd361c4ae3ad6808. Actual final Saved event f368 at 2027-01-01T01:03:21Z. Step5 successfully packaged and logged actual all369 decoded lossless RGB/PTS and preview verification, lossless SHA-256 6c347b969da9dbc4e675cd40243984a2bb8915c48b7f9f0422c66149eaee3927, compact SHA-256 95317c1cd30bfa3400ce553b874627a1e25fe241c2e48f6c14b1820514327994. Independent step6 failed its literal whole-dictionary FFprobe assert at line56, before upload; there is **no actual server artifact**, no downloadable video from this run, and no independent remote technical/source PASS. The actual previous official cloud Scene01 remains distinct and approved. No duplicate full rerender authorized.

The actual failed line compared the entire first FFprobe stream dictionary to five literal required fields, coupled with exact frame PTS. The successful packager checked required fields individually and all 369 exact PTS; its decoded RGB proof also succeeded. The failed runner did not print the observed failing component, so do not invent that specific emitted dictionary. Actual reproducible local FFprobe 7.1.6 on two real short 12-frame synthetic 270x480@60 videos with the same lossless/compact encoding and the same FFprobe queries produced the correct five required stream fields and every exact integer PTS, but also emitted incidental disposition and tags. Whole-dictionary equality failed on both. Fieldwise actual rational resolution, FPS and exact timebase/PTS passed. This concretely reproduces the metadata-shape failure mode, not an artistic or real clock defect in the lost artifact.

Future optional repair (no dispatch):
- `verify_F7_uniform_full369_derived.py` SHA-256 df774f4ac6a41ba8d44b6b809d7f1c98ac2d26935f25246b1470a8dd5185545e preserves every original native/physical and exact RGB/preview comparison. Only the FFprobe metadata assertion is replaced by the explicit rational helper.
- `verify_exact_silent_video_clock.py` SHA-256 e04d525d445e953a0e1fff2a5769dba100c0fe708f4e3e9c27bf81758765d096 requires exactly one video stream, no audio/subtitle/other stream, exact resolution and rational FPS/timebase, exact frame type/count and each actual integer display PTS. Reports the first mismatching required field and actual observed required fields without requiring an exact unrelated metadata-key schema.
- `prepare_F7_quarantined_derived.py` SHA-256 035dc57cada48042b89b74e27c3bda42066bb73ff422500745d204a9b020a290 is an optional strictly separate generated-only failure quarantine. It never authorizes a rerun, never changes the failing job status, verifies actual generated package run/head/attempt/native/frame+media hash receipts, exact original five file allowlist and actual video-only streams, blocks inline binary/private IDs/credential strings, creates a fresh exact quarantine directory and a conspicuous **independent verification failed / no approval** marker. No raw PNG, native or source file, no technical verification or visual PASS.

Suggested future workflow conditional wiring (illustrative, not a dispatched workflow): assign IDs `render_package` and `independent_verify` to the separately approved real steps. Keep the existing normal upload gate strictly conditional on success of independent verification. If render/package succeeded and independent verification failed, run quarantine with the actual verifier outcome and fresh generated-only output directory, then upload only that directory with the pinned upload action; preserve original verifier failure. Never use continue-on-error to turn failure green.

```yaml
- name: Retain generated-only technical quarantine after independent failure
  id: quarantine
  if: ${{ always() && steps.render_package.outcome == 'success' && steps.independent_verify.outcome == 'failure' }}
  run: |
    python scripts/prepare_F7_quarantined_derived.py \
      --output derived-F7-full369 --quarantine quarantine-F7-generated-only \
      --failed-verifier-outcome "${{ steps.independent_verify.outcome }}"
- uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02
  if: ${{ always() && steps.render_package.outcome == 'success' && steps.independent_verify.outcome == 'failure' && steps.quarantine.outcome == 'success' }}
  with:
    name: WHOLEHOUSE-F7-QUARANTINED-TECHNICAL-NOT-PASS
    path: quarantine-F7-generated-only/
    if-no-files-found: error
    retention-days: 3
```

For expensive ephemeral jobs consider a separately authorized generated-only checkpoint earlier than a long independent verifier, with the same quarantine labeling and strict privacy allowlist. Conditional failure upload does not rescue a destroyed or canceled runner; test its control flow on cheap synthetic work before relying on it. A quarantine is never a final, never a source or cold PASS; verify actual downloaded server/run proof and correct source/visual approval before any user-facing output.

Actual local tests: 12/12 synthetic unit tests, including invalid dimensions/FPS/timebase/type/PTS/count, extra stream rejection, rational equality, metadata key tolerance, extra files/symlinks and private ID rejection. Actual 12-frame two-video FFprobe test passed required fields/PTS with disposition and tags; extra silent audio stream rejected by quarantine's real FFprobe. No episode rerender or full live new artifact is claimed.

Independent QA5 technical-only review accepted the exact four code files after verifying the one-predicate diff and strict actual media/native/physical/privacy gates. The optional future workflow must retain original independent verification failure and explicitly bind actual packager success and verifier failure in both conditional steps. No actual workflow was launched.

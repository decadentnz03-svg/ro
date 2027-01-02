# Future-only native SHA identity regression fix

The actual previous three-anchor hosted job completed its real strict technical checks and uploaded
an exact artifact. Independent download found that its final runner identity summary field was
integer 380, because the original verifier reused the native hash variable as a frame ordinal loop
variable. The original actual package/build/render proofs all agree on one full native SHA and
the current native physical and decoded RGB checks passed on independent readback. The historical
artifact and erroneous summary are unchanged and are NOT replaced by this patch. Future-only code
uses a distinct native SHA variable and asserts it is a 64-hex digest before constructing the
independent summary. No other envelope/physics or upload policy changes. The synthetic regression
fills a temporary unit-test package, not actual hosted evidence, and makes the original code fail
and corrected code pass. No launch or creative/source/cold/full-scene approval is implied.

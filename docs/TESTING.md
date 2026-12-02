# Testing the core headlessly

Extract the text between `//CORE_START` and `//CORE_END` from `public/app/index.html`, append a script that builds a flat gray image and a rectangular mask, run `roughen`, then check:
- no pixel outside the feathered mask changed
- mean brightness inside the mask is within about 1 of the original
- intensity 0.3 / 0.7 / 1.2 give a standard deviation of roughly 9 / 20 / 34 on a flat gray (subtle to extreme)
Run with `node`. For UI checks use Playwright with the local Chrome and a generated PNG.

## Core test (scripts/test-core.js)
Run `node scripts/test-core.js`. Checks, on flat images from 400px to 2400px: nothing changes outside the mask, mean brightness is preserved, local contrast is resolution independent and within range, no clipping or black pits, same seed is deterministic, different seed differs, feathered masks leave far pixels untouched. Concrete style was designed with an independent review: blurred white noise instead of lattice noise, power-law bug holes, pale aggregate flecks, non-stationary grain, and edge-preserving pattern removal so joints survive.

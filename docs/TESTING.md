# Testing the core headlessly

Extract the text between `//CORE_START` and `//CORE_END` from `public/app/index.html`, append a script that builds a flat gray image and a rectangular mask, run `roughen`, then check:
- no pixel outside the feathered mask changed
- mean brightness inside the mask is within about 1 of the original
- intensity 0.3 / 0.7 / 1.2 give a standard deviation of roughly 9 / 20 / 34 on a flat gray (subtle to extreme)
Run with `node`. For UI checks use Playwright with the local Chrome and a generated PNG.

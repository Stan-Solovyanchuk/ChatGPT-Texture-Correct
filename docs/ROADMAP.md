# Roadmap

**Goal:** a tool that makes AI-generated images completely realistic and gives the user real control over them. Today: surface texture on selected areas. Everything below serves that goal.

## Tool quality
- [ ] Test on real AI images (flooded rooms, drywall, concrete, wood) and tune presets from the results
- [ ] Optional AI inpainting pass on top of the procedural texture (hybrid approach)
- [ ] Texture synthesis from the user's own sampled patch (pick a source area)
- [ ] Per-selection settings kept as layers, editable after applying
- [ ] Web Worker for the full-resolution apply so the page never freezes
- [ ] Touch and pen support check, mobile layout

## SEO and growth
- [ ] Add og.png (1200x630) and verify the share card
- [ ] Submit sitemap in Google Search Console and Bing Webmaster Tools
- [ ] One page per material: concrete, drywall, plaster, wood, brick, stone, asphalt, water damage. Each needs real guidance, not boilerplate
- [ ] Pages for problem searches: "ChatGPT image looks fake", "AI generated concrete texture", "make AI images look like real photos"
- [ ] Real before/after example with a user-supplied or self-generated photo
- [ ] Core Web Vitals check (Lighthouse), image sizes, font loading
- [ ] Custom domain with the main keyword if available

## Housekeeping
- [ ] Automated headless test in CI

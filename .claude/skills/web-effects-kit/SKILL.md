---
name: web-effects-kit
description: Working starter kit for four web visual effects, tested together - ShaderGradient (moving 3D gradient backgrounds), React Three Fiber (3D scenes in React), Liquid Glass buttons (Apple-style refraction) and Liquid Metal logos (chrome logo shader). Use when the owner wants a gradient hero, 3D scene, glass UI, liquid/chrome logo, or "that effect from the reel" on a client page, dashboard or reel graphic.
---

# Web effects kit

`template/` is a Vite + React page that runs all four effects at once. It was built and
screenshot-tested on 2026-12-04 and published as the "Four Web Effects" artifact.

## Use it
1. Copy `template/` to the project (or the scratchpad), then `npm install`.
2. `npx vite build`. To publish as an artifact, publish every file in `dist/` with
   `publish_files` (a page may only load its own files plus the CDNs the artifact guide lists).
3. Remove the sections you don't need from `src/main.jsx`. Add `#sg`, `#r3f`, `#glass` or `#lm`
   to the URL to show one section only, which helps when debugging.

## Versions that work together (don't upgrade one alone)
- `three` **0.169.0**. three 0.187 breaks ShaderGradient (`cube_uv_reflection_fragment` shader error).
- `@react-three/fiber` 8 + `@react-three/drei` 9 + React 18. On Next 15 App Router, use fiber 9 + React 19 instead.
- `@shadergradient/react` 2.4.x needs `three-stdlib` and `camera-controls`. Tune the look at
  shadergradient.co/customize and copy the settings into the props.

## Gotchas
- **Liquid Glass** (`dashersw/liquid-glass-js`, MIT) is not on npm. The kit ships `container.js`,
  `button.js`, `glass.css` and html2canvas in `public/vendor/`. Its classes are not on `window`,
  so `index.html` sets `window.GlassButton = Button`. Without `glass.css` you only see the text.
- The kit's `container.js` is **patched** to skip `<canvas>` elements when it photographs the page.
  Without the patch, html2canvas grabs the WebGL canvases first and the 3D sections crash
  ("Canvas has an existing context of a different type").
- Glass photographs the page **once**, so put it over CSS or image backgrounds, not over moving canvases.
- Each effect uses a WebGL context. Keep it to about 4 to 6 per page, because phones drop the extras.
- **Liquid logo**: the `paper-design/liquid-logo` app is PolyForm Shield, so don't copy its code.
  The kit uses `@paper-design/shaders-react` `LiquidMetal` (Apache-2.0, same effect). For a quick
  logo with no code, use liquid.paper.design. Only use logos the owner owns or a client supplied.
- Cap pixel density (`dpr`/`pixelDensity` <= 1.75) and stop motion when `prefers-reduced-motion` is set. The kit does both.

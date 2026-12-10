# EneaCraft

A 3D voxel sandbox game built with HTML5, WebGL, and Three.js, hosted on GitHub Pages at `https://mfo78.github.io/EneaCraft/`.

## PWA Architecture

- `manifest.webmanifest`: Web App Manifest scoped to `/EneaCraft/` with standalone display mode.
- `sw.js`: Service worker (`eneacraft-v2`) with offline precaching for local assets and runtime caching for Three.js CDN and Google Fonts.
- `pwa-install.js`: Registers `./sw.js`, handles `beforeinstallprompt`, injects an accessible install button on `#start-screen`, and provides iOS Safari guidance.
- `pwa-a11y.css`: Adds `:focus-visible` keyboard outlines, `prefers-reduced-motion` support, and standalone safe-area padding.
- `icons/icon.svg`: Vector maskable app icon (512x512 viewBox).

## Final Setup Steps

1. Add the PNG icons (`icons/apple-touch-icon.png`, `icons/icon-192.png`, `icons/icon-512.png`) to the `icons/` directory and list the 192x192 and 512x512 entries in `manifest.webmanifest`.
2. Link the manifest, icons, `pwa-a11y.css`, and `pwa-install.js` inside `<head>` of `index.html`, and remove `maximum-scale=1.0, user-scalable=no` from `<meta name="viewport">`.
3. Verify installability in Chrome DevTools (Application > Manifest & Service Workers) and run a Lighthouse PWA audit.

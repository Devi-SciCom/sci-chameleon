# Sci-Chameleon

Source for [sci-chameleon.com](https://sci-chameleon.com): independent coverage of research from Indian institutions.

- `public/` — the website (static files served by a Cloudflare Worker)
- `wrangler.jsonc` — Cloudflare Worker configuration

Every push to `main` is built and deployed automatically by Cloudflare Workers Builds.

Deployment: Cloudflare Worker `sci-chameleon`, connected to this repository (branch `main`).

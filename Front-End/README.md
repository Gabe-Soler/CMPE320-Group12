# Front-End

Vite + React 19 (TypeScript) + Tailwind CSS v4.

## Setup

```bash
cd Front-End
npm install
```

## Scripts

| Command | What it does |
| --- | --- |
| `npm run dev` | Dev server with HMR at http://localhost:5173 |
| `npm run build` | Type-check (`tsc -b`) then build to `dist/` |
| `npm run preview` | Serve the production build locally |
| `npm run lint` | Lint with oxlint |
| `npm test` | Run the unit tests with Vitest |

## Talking to the C++ back-end

`vite.config.ts` proxies `/api/*` to `http://127.0.0.1:8080`, so client code can
call the back-end with a relative path and no CORS configuration:

```ts
const res = await fetch('/api/health')
```

Set `API_PROXY` if the C++ server is somewhere else:

```bash
API_PROXY=http://127.0.0.1:9000 npm run dev
```

On Windows, the dev server first looks for a back-end running inside WSL.

## Tailwind

Tailwind v4 is wired through the `@tailwindcss/vite` plugin. There is no
`tailwind.config.js` — the single `@import "tailwindcss";` in `src/index.css`
is the whole setup, and theme customization goes in that file under `@theme`.

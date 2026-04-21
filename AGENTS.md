# AGENTS.md

## Repository Overview

Onboarding Diary Microservices — a microservices-based application for tracking new hire onboarding progress.

## Client (React Frontend)

- **Location**: `client/`
- **Stack**: React 18, TypeScript, Vite, Tailwind CSS v3, React Router v6, Recharts, Lucide React
- **Build**: `cd client && npm run build` (runs `tsc && vite build`)
- **Lint/Typecheck**: `cd client && npm run lint` (runs `tsc --noEmit`)
- **Dev server**: `cd client && npm run dev` (port 3000, proxies `/api` to `http://localhost:8000`)

### Conventions

- API calls go through `src/lib/api.ts` which prepends `/api` to all endpoints
- Authentication tokens stored in localStorage via `AuthContext`
- Dark mode uses Tailwind's `class` strategy with `ThemeContext`
- Role-based access: `ProtectedRoute` component checks user roles
- All pages follow a consistent pattern: state + load function + CRUD modal
- Tailwind CSS used throughout; indigo/blue primary color scheme

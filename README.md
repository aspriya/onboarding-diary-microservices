# onboarding-diary-microservices

Microservices architecture for the Onboarding Diary Application

## Project Structure

```
├── client/          # React SPA frontend
├── ...              # Backend microservices (TBD)
```

## Client (React Frontend)

The `client/` directory contains a React 18 + TypeScript SPA built with Vite that communicates with the API Gateway at `/api/*`.

### Tech Stack

- React 18 + TypeScript + Vite
- Tailwind CSS v3 (dark mode via `class` strategy)
- React Router DOM v6
- Recharts (analytics charts)
- Lucide React (icons)

### Getting Started

```bash
cd client
npm install
npm run dev      # starts dev server on http://localhost:3000
npm run build    # production build
npm run lint     # TypeScript type check
```

### Pages

| Route           | Page             | Access          |
|-----------------|------------------|-----------------|
| `/login`        | LoginPage        | Public          |
| `/register`     | RegisterPage     | Public          |
| `/dashboard`    | DashboardPage    | Authenticated   |
| `/tasks`        | TasksPage        | Authenticated   |
| `/issues`       | IssuesPage       | Authenticated   |
| `/feedback`     | FeedbackPage     | Authenticated   |
| `/notes`        | NotesPage        | Authenticated   |
| `/search`       | SearchPage       | Authenticated   |
| `/checklist`    | ChecklistPage    | Authenticated   |
| `/analytics`    | ChartsPage       | Authenticated   |
| `/reports`      | ReportsPage      | Authenticated   |
| `/manager`      | ManagerPage      | Manager/Admin   |
| `/settings`     | SettingsPage     | Authenticated   |
| `/admin/users`  | AdminUsersPage   | Admin only      |

### Docker

```bash
# Build from repo root
docker build -f client/Dockerfile -t onboarding-diary-client .
```

The nginx config proxies `/api/` requests to the gateway service at `http://gateway:8000`.

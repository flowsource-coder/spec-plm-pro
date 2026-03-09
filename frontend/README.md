# Frontend Setup (Planned)

This directory will hold the React application.

## Recommended Stack
- **Framework:** React + Vite
- **UI Library:** Tailwind CSS + Shadcn UI
- **State Management:** React Query
- **Editor:** Tiptap or Quill

## Integration
The frontend will communicate with the backend at `http://localhost:8000`.

## Next Steps
1. Run `npm create vite@latest frontend -- --template react-ts`
2. Install dependencies: `npm install axios react-query tailwindcss ...`
3. Configure `vite.config.ts` proxy to backend.

# Agent Instructions

## Start here

- Read [ARCHITECTURE.md](ARCHITECTURE.md) for the product and module map, but treat the implementation in `backend/app/` and `frontend/src/` as authoritative for existing behavior.
- The repository is an authenticated React/Flask CAD studio: `frontend/` is the client and `backend/` exposes HTTP and Socket.IO APIs plus CadQuery generation.
- Keep changes scoped; do not refactor unrelated modules or introduce a migration framework, ORM database, or new build stack unless requested.

## Commands

### Backend

- Python is required to be `>=3.12,<3.13`.
- Setup: `cd backend && python3.12 -m venv .venv && source .venv/bin/activate && python -m pip install -e ".[test]"`.
- Start locally: `cd backend && source .venv/bin/activate && python run.py` (port `5000`).
- Test all: `cd backend && .venv/bin/python -m pytest -q`.
- Test a target: `cd backend && .venv/bin/python -m pytest -q tests/unit/services/test_catalog.py`.
- Copy `backend/.env.example` to `backend/.env` before local startup that requires application secrets.

### Frontend

- Setup/use Node 22: `cd frontend && npm ci`.
- Development: `cd frontend && npm run dev` (port `5173`).
- Validation: `cd frontend && npm test && npm run build`.
- There is no lint script; `tsc -b` is the TypeScript/build type check.
- Vite proxies `/api` to `http://localhost:5000` by default.

## Backend conventions

- Use the Flask app factory `create_app(test_config=None)` in `backend/app/__init__.py` and Blueprint routes under `backend/app/api/routes/`.
- Keep HTTP parsing, authentication, and stable JSON error responses in routes; keep domain behavior in `backend/app/services/`.
- Preserve the envelope shape `{"error":{"code":"...","message":"...","fields":{...}}}` and route-specific stable codes.
- Use `get_session()` from `backend/app/db/database.py`; include `user_id` in every user-owned database query and roll back failed mutations.
- Import models through `backend/app/models/__init__.py` before `Base.metadata.create_all(...)`. SQLite is the only supported configured database.
- JWT sessions use an HttpOnly cookie; never move credentials to localStorage or remove session revocation behavior.
- Put catalog validation in `backend/app/schemas/catalog.py`, registry metadata in `backend/app/services/catalog/`, and geometry in `backend/app/cadquery/` or shared helpers—not directly in routes.
- Preserve model IDs, cache keys, and generator versions unless the change intentionally updates cache invalidation and dependent exports.
- Socket.IO is mounted at `/api/socket.io`, namespace `/preview`; preserve `protocol_version`, `request_id`, and `revision` semantics.
- 3MF/OBJ/STL exporters and cache behavior are sensitive; validate real bytes and cache reuse after exporter, resolution, or CAD changes.

## Frontend conventions

- Organize implementation by feature in `frontend/src/features/<feature>/`; keep shared UI primitives in `frontend/src/components/shared/`.
- Use `apiRequest<T>()` from `frontend/src/api/client.ts` for JSON requests and preserve `ApiError.status/code/fields/message` handling.
- Use feature-local state or Context for cross-cutting concerns such as auth. Do not assume `src/stores/` or `src/hooks/` infrastructure exists; it is largely empty.
- Preserve route guards and lazy loading patterns in `frontend/src/app/App.tsx`.
- Catalog categories require coordinated backend metadata/registry and frontend `CATEGORY_EDITORS`/category component updates.
- Debounce catalog previews and ignore stale Socket.IO events/revisions. Preserve `/preview` namespace and `/api/socket.io` path behavior.
- Dispose Three.js resources when geometry changes or components unmount. Do not casually change CAD coordinate/axis conversions in `ViewerCanvas.tsx`.
- Use existing `studio-*`, `button-*`, `input-control`, `notice-*`, `eyebrow`, and `spinner` CSS conventions instead of introducing a separate design system.
- Add accessible labels and `role="alert"` / `role="status"` for relevant form and request states.

## Testing and validation

- Add backend HTTP tests under `backend/tests/integration/api/`, WebSocket tests under `backend/tests/integration/websocket/`, and unit tests under `backend/tests/unit/`.
- Backend fixtures use in-memory SQLite and testing secrets; do not test against the persistent application database.
- Frontend tests live under `frontend/tests/unit/` and `frontend/tests/integration/`; Vitest is the test runner.
- For CAD, export, cache, auth, or preview changes, run the smallest relevant test first, then the affected subsystem suite and a build where applicable.

## Change guardrails

- Do not put generated meshes, STL/3MF exports, uploads, SQLite databases, or secrets in source patches.
- Treat ARCHITECTURE.md as an implementation map with historical/planned sections, not as proof that a planned feature exists.
- Projects, collections, presets, multicolor, Docker/Compose deployment, and most pattern/texture mesh effects may be incomplete despite directory structure.
- CAD estimates are geometry estimates, not slicer measurements; preserve finite/dimension validation and approved-font/SVG constraints.

# Path of Jewel – web UI

Plain HTML, CSS and JavaScript, no build step. The backend serves it at `/ui` (files under `/static/`).

To host it elsewhere, set `window.PATH_OF_JEWEL_API = "https://your-api"` before `app.js` loads, and add your site to `CORS_ORIGINS` on the backend.

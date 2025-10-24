This frontend is a minimal Vite + React + Tailwind project intended to provide the Vehicles page UI.

Quick start:

1. cd frontend
2. npm install
3. npm run dev

Build for production:

npm run build

The build script is configured to output files into `../fleet/static/frontend` so Django can serve them as static files. After `npm run build`, run `python manage.py collectstatic` (if you use collectstatic) and restart your Django server.

Notes:
- The component `src/components/VehicleList.jsx` contains a sample implementation matching the Tailwind design requirements you provided.
- To integrate into existing templates, add the built JS and CSS files (in `fleet/static/frontend`) to your `base.html`.

# RiseVille

RiseVille is a Django bookshop with a browsable catalog, book ratings, a cart, and order requests.

## Local development

1. Copy `.env.example` to `.env` and adjust local settings as needed.
2. Install Python dependencies with `python -m pip install -r requirements.txt`.
3. Install Tailwind and build the stylesheet with `npm ci --include=dev` and `npm run css:build`.
4. Run `python manage.py migrate` and `python manage.py runserver`.

See [DEPLOYMENT.md](DEPLOYMENT.md) for Render and production setup.

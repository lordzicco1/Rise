# Deployment

RiseVille is a WSGI Django application. The repository includes a Procfile for hosts that use one, but the commands below can be used on other platforms too.

## Build, release, and start

Build command:

```sh
npm ci --include=dev
npm run css:build
python -m pip install -r requirements.txt
python manage.py collectstatic --noinput
```

Run database migrations once for each release, using the host's release/pre-deploy command:

```sh
python manage.py migrate --noinput
```

Start command:

```sh
gunicorn config.wsgi:application --bind 0.0.0.0:$PORT --workers 2 --access-logfile - --error-logfile -
```

Configure `/healthz/` as the host's liveness check. It confirms that Django is serving requests; it does not check database connectivity.

## Required production environment

- `DEBUG=False`
- `SECRET_KEY`: a newly generated, private Django key
- `ALLOWED_HOSTS`: comma-separated hostnames, without schemes
- `CSRF_TRUSTED_ORIGINS`: comma-separated origins, including `https://`
- `DATABASE_URL`: PostgreSQL connection URL
- `TIME_ZONE`: defaults to `Africa/Accra`

Generate a key locally with:

```sh
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Set `SECURE_SSL_REDIRECT=True` when the host serves HTTPS. Set `TRUST_PROXY_SSL=True` only when the trusted proxy overwrites `X-Forwarded-Proto` with the actual client scheme. After verifying HTTPS, set `SECURE_HSTS_SECONDS=31536000`. Add `SECURE_HSTS_INCLUDE_SUBDOMAINS=True` only when every subdomain is HTTPS-only. Add `SECURE_HSTS_PRELOAD=True` only if you also intend to submit the domain to browser preload lists. Keep HSTS at `0` until HTTPS is verified.

Run this before release:

```sh
python manage.py check --deploy
```

## Uploaded book covers

For production uploads, configure S3 or an S3-compatible bucket using `AWS_STORAGE_BUCKET_NAME`, `AWS_S3_REGION_NAME`, `AWS_ACCESS_KEY_ID`, and `AWS_SECRET_ACCESS_KEY`. `AWS_S3_ENDPOINT_URL` is optional for compatible providers. When the bucket setting is absent, Django uses local `MEDIA_ROOT`; that directory must be persistent and served at `MEDIA_URL` by the host. Do not rely on an ephemeral application filesystem for uploaded covers.

## Admin and operational notes

After migrations, create the first administrator with `python manage.py createsuperuser`. Keep database backups and uploaded media backups enabled at the hosting provider.

The current checkout creates pending order requests. It does not collect online payments; choose and configure a payment provider before advertising card or mobile-money checkout.

## Render Blueprint

`render.yaml` provisions a Frankfurt web service, PostgreSQL database, and a 1 GB persistent disk for uploaded book covers. The disk preserves uploads across deploys, and Render's persistent disks disable zero-downtime deploys. An S3-compatible bucket can replace the disk if uninterrupted deploys are required.

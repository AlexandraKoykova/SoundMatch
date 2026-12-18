# SoundMatch – Smart Artist Booking Platform

SoundMatch is an original Django web application for discovering musical artists,
exploring genres, submitting booking requests and sharing reviews. It is the
Advanced continuation of Alexandra Koykova's Django project.

> Educational demonstration: the supplied artist profiles, images and prices
> are sample catalog data. They are not verified offers, and the platform does
> not take payments or make real-world reservations.

## Features

- Public home page, artist catalog, search, genre and price filtering, artist
  details, genres, reviews and a paginated read-only REST API.
- Custom user model, registration, login and POST-only logout.
- Private account page, personal favorites, booking management and review
  management. No public endpoint exposes booking contacts or other users' favorites.
- Two permission groups: **Artists** manage their own artist profiles and
  requests for those profiles; **Clients** submit bookings, manage their own
  pending requests, save favorites and manage their own reviews.
- Booking states: pending, confirmed and rejected. Unavailable artists cannot
  receive new requests. A database constraint prevents two confirmed bookings
  for the same artist on the same day. Existing bookings protect artists from
  deletion, with a friendly error instead of a server error.
- Validation in models/forms, disabled artist fields in booking edit/status
  forms, confirmation pages for deletion, custom template filter, reusable
  navigation and footer, responsive CSS and custom 403/404/500 pages.
- A persistent asynchronous booking acknowledgment queue, separate worker,
  retries with backoff and an administration view for notification state.
- SQLite by default, PostgreSQL support, production security settings and
  cloud deployment configuration.

## Local setup (Windows PowerShell)

Use Python 3.12 or newer supported by Django 6.1. The repository root is the
directory **containing `manage.py`**. Open a terminal there.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open <http://127.0.0.1:8000/>. The root URL must display the landing page.
The development configuration works without a `.env` file, credentials or a
separate database server. The first migration creates several genres; the optional
`seed_demo` command loads six example artists without overwriting existing ones.
Do not use the example profiles for actual transactions.

To access the Django admin, create your own account:

```powershell
python manage.py createsuperuser
```

Then visit <http://127.0.0.1:8000/admin/>. No fixed accounts or passwords are
included in the project.

### Try the workflow

1. Register an account with the Artist role, log in, select **Artists**, and
   create a profile with one or more genres. The profile belongs to that account.
2. Log out and register a different account with the Client role.
3. Find the profile, add it to Favorites, and submit a future booking.
4. Sign in as its artist owner, open Bookings, and confirm or reject it.
5. Sign in as the client to see the new status, leave a review and edit/delete
   your own review. A second client cannot view or modify your private bookings.
6. In the admin page, inspect Booking notifications or run the worker below.

## Background notification worker

A booking is saved together with its queue entry inside a transaction. The
HTTP response does not send an email. Run a second terminal at the project
root with the same environment:

```powershell
.\.venv\Scripts\Activate.ps1
python manage.py process_booking_notifications
```

To drain all currently ready jobs and exit, use
`python manage.py process_booking_notifications --once`.

The database-backed queue atomically claims jobs, retries failed deliveries up
to three attempts, and recovers expired claims. There is one notification per
booking. Simulated and sent are distinct states. In local development the
console mailer prints the example acknowledgment; in a deployed demo without
email credentials the demo mailer records a simulated result without exposing
contact data in logs. Neither mode sends a real email. Configure SMTP or Resend
HTTPS to send actual messages. Network failures are retried; as with many task
queues, a crash after a provider accepts an email but before the database marks
it sent can result in duplicate delivery.

## Environment variables

Copy `.env.example` to `.env` only if you want to configure settings locally.
Never commit `.env` or credentials.

```powershell
Copy-Item .env.example .env
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Put the generated value in `SECRET_KEY` in your local file. Without one and
with DEBUG enabled, a random temporary key is generated; restarts may
invalidate existing login sessions. Production requires a secret.

| Variable | Local default / purpose |
| --- | --- |
| DEBUG | True locally; set False on a public host |
| SECRET_KEY | Random temporary development value; required in production |
| ALLOWED_HOSTS | localhost,127.0.0.1,[::1]; specify deployed hostname if not on Render |
| CSRF_TRUSTED_ORIGINS | Comma-separated HTTPS origins, e.g. https://your-app.example |
| DATABASE_URL | SQLite if empty; PostgreSQL connection URL otherwise |
| MEDIA_ROOT | `media/` by default; absolute persistent disk path if configured |
| DEFAULT_FROM_EMAIL | Example address; use a verified sender for real delivery |
| SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD | Optional SMTP credentials |
| SMTP_USE_TLS, SMTP_USE_SSL | True/False; mutually exclusive |
| RESEND_API_KEY | Optional HTTPS email provider credential (takes priority over SMTP) |
| TRUST_PROXY_HTTPS | False by default; enable only behind a trusted HTTPS proxy |
| SEED_DEMO | Set True to seed the catalog when the cloud process starts |

### PostgreSQL locally (optional)

Create an empty PostgreSQL database and user, and set this in your private
`.env` file:

```dotenv
DATABASE_URL=postgresql://YOUR_USER:YOUR_PASSWORD@localhost:5432/soundmatch
```

Use URL-encoded credentials if they contain special characters. Run
`python manage.py migrate` and `python manage.py seed_demo`. The app uses Django's
ORM with parameterized database queries. The production blueprint below supplies
the database URL from its managed PostgreSQL instance.

## REST API

API endpoints do not take up space in the main user navigation. They are
documented here and can be called from a browser or API client.

| Method and URL | Access / purpose |
| --- | --- |
| GET `/api/artists/` | Public paginated artist catalog |
| GET `/api/artists/<id>/` | Public single artist |
| GET `/api/favorites/` | Authenticated Client, only their favorites |

The list supports `?search=Pop`, `?available=true`,
`?ordering=-booking_price` and `?page=2`. Serializers expose public artist
information, not internal ownership identifiers or real names. Write operations
are handled by the protected HTML forms; the API is deliberately read-only.

## Deploy on Render

The included `render.yaml` describes a Python web service and managed PostgreSQL
database. It is configured for a small free educational demonstration. Review
plan availability and costs in the dashboard before accepting the Blueprint.

1. Make sure the final commit is pushed to the public GitHub repository
   (with `manage.py` and `render.yaml` at the repository root).
2. Sign in at <https://dashboard.render.com/> and connect GitHub.
3. Select **New → Blueprint**, select the SoundMatch repository and ensure the
   branch is `main`. Review the detected web service and database, then deploy.
4. Render installs dependencies and collects static assets. On startup,
   `start_server.py` migrates the database, optionally seeds the demo catalog
   and starts Gunicorn plus a separate queue-worker process. Render provides
   the public hostname and port, generates the secret key and connects PostgreSQL.
5. Wait for the deployment to become live, open the assigned HTTPS URL, and
   test the landing page, images, registration, permissions, booking,
   notification and API before submitting the URL.

Render documentation: <https://render.com/docs/deploy-django> and
<https://render.com/docs/free>.

**Demo hosting limitations:** free web instances may sleep, have ephemeral local
files, and free PostgreSQL databases have a limited lifetime; check the current
dashboard information and ensure the app remains available for evaluation.
Bundled demo pictures are included in Git. New uploaded pictures on a free
instance can be lost when it restarts/redeploys. For durable uploads, upgrade to
a plan supporting a persistent disk, mount it (for example at `/var/data`)
and set `MEDIA_ROOT=/var/data/media`. The seed command copies bundled pictures
to the configured storage where needed. Static assets are collected and served
by WhiteNoise; public artist images are served by a restricted image-only Django
view. For substantial traffic use dedicated object storage/CDN.

Free Render web services block common SMTP ports. To enable actual email on
free hosting, set a private `RESEND_API_KEY` and `DEFAULT_FROM_EMAIL` to a
sender verified with Resend. The included HTTPS mailer supports the booking
acknowledgments. Paid hosts that support SMTP may instead set the SMTP
variables. No provider account or sender verification is bundled. Never keep
production secrets in Git. Use test contact details on the demo.

For a larger deployment, use distinct web and worker services with the same
database: `gunicorn sound_match.wsgi:application` and
`python manage.py process_booking_notifications`.

## Tests

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

The test suite covers authentication/roles, homepage and error pages, protected
deletion, favorites, review ownership, private bookings, tampered fields,
duplicate confirmations, API permissions and filters, queue creation,
worker processing, simulated email and retry logic. External email requests
are mocked in the tests. For production checks, use the actual production
environment variables and run `python manage.py check --deploy`.

## Project structure

```
accounts/       custom user, registration, roles, private profile
artists/        artist CRUD, favorites, templates filters, REST API, demo seed
bookings/       booking CRUD, status changes, queue, email backends and worker
genres/         musical genres
reviews/        review CRUD
sound_match/    Django settings, root URL configuration, image view
templates/      inherited templates, reusable partials and custom error pages
static/         custom responsive styles
media/          bundled example artist images
render.yaml     cloud service and PostgreSQL declaration
start_server.py deployment process supervisor
```

## Requirements coverage

- Five Django applications with clearly distinct responsibilities.
- Artist, Booking, Genre, Review and AppUser are the five core models;
  BookingNotification adds a persistent job record. Artist genres and favorite
  artists are separate many-to-many relations; bookings, reviews and artist
  ownership supply many-to-one relations.
- Registration, login, artist, booking creation, booking editing, booking status,
  genre and review forms. The booking editing and status forms have disabled
  artist selectors.
- Class-based views, public/private functionality, three owner-managed CRUD
  models, reusable templates, lists and details, API, background jobs and tests.
- Deploy configuration and public repository workflow are included; a live
  deployment must still be completed and verified by the project owner.

Repository: <https://github.com/AlexandraKoykova/SoundMatch>

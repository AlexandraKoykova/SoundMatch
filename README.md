# SoundMatch – Smart Artist Booking Platform

SoundMatch is a Django web application for discovering musical artists,
exploring genres, making booking requests and sharing reviews.

Developed by Alexandra Koykova for the SoftUni Django Advanced course.

## Live Application

- [Live Website](https://soundmatch-e3i4.onrender.com/)
- [REST API](https://soundmatch-e3i4.onrender.com/api/artists/)
- [GitHub Repository](https://github.com/AlexandraKoykova/SoundMatch)

The application is deployed on Render using PostgreSQL.

## Features

- User registration, login and logout
- Custom user model
- Artist and Client roles with different permissions
- Artist, Booking and Review CRUD operations
- Artist search, filtering and sorting
- Favorite artists
- Booking approval and rejection
- Ownership-based permissions
- Form and model validation
- REST API using Django REST Framework
- Asynchronous booking notifications
- Custom 403, 404 and 500 pages
- Responsive design
- PostgreSQL database support
- Cloud deployment
- Automated tests

## Technologies

- Python
- Django
- Django REST Framework
- PostgreSQL
- SQLite
- HTML and CSS
- Gunicorn
- WhiteNoise
- Git and GitHub
- Render

## Local Installation

Clone the repository:

```bash
git clone https://github.com/AlexandraKoykova/SoundMatch.git
cd SoundMatch
```

Create and activate a virtual environment:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies and apply migrations:

```powershell
python -m pip install -r requirements.txt
python manage.py migrate
```

Load sample data:

```powershell
python manage.py seed_demo
```

Start the server:

```powershell
python manage.py runserver
```

Open http://127.0.0.1:8000/

## User Roles

### Client

- Browse and search artists
- Add artists to favorites
- Create booking requests
- Edit or delete pending bookings
- View booking status
- Create, edit and delete personal reviews

### Artist

- Create and manage owned artist profiles
- View booking requests for owned profiles
- Confirm or reject bookings

### Administrator

- Manage users and artist profiles
- Manage bookings and notification records
- Assign owners to artist profiles

To create an administrator:

```powershell
python manage.py createsuperuser
```

Admin panel: http://127.0.0.1:8000/admin/

## Demonstration Workflow

1. Register an account with the Artist role.
2. Create an artist profile.
3. Log out and register a different account with the Client role.
4. Find the newly created artist and add it to Favorites.
5. Submit a booking request.
6. Log in with the Artist account.
7. Open Bookings and confirm or reject the request.
8. Log in with the Client account to view the updated status.
9. Create, edit or delete a review.

The preloaded artists are demonstration profiles. They do not have
associated owner accounts by default. To test the complete booking
workflow, create a new artist profile using an Artist account.

No predefined accounts or passwords are required.

## Booking Management

Bookings have three possible statuses:

- Pending
- Confirmed
- Rejected

Only the owner of the artist profile can confirm or reject its bookings.
Clients can manage their own pending bookings.

Database constraints prevent multiple confirmed bookings for the same
artist on the same date.

Artists with existing bookings cannot be deleted.

## REST API

The application provides a read-only REST API.

| Endpoint | Description |
| --- | --- |
| `/api/artists/` | Public artist list |
| `/api/artists/<id>/` | Artist details |
| `/api/favorites/` | Authenticated client's favorite artists |

Example filtering and ordering:

```text
/api/artists/?search=Pop
/api/artists/?available=true
/api/artists/?ordering=-booking_price
```

Public API serializers do not expose private booking information.

## Asynchronous Notifications

Booking notifications are processed by a separate background worker
using a persistent database-backed queue.

Start the worker locally:

```powershell
python manage.py process_booking_notifications
```

Process pending notifications once:

```powershell
python manage.py process_booking_notifications --once
```

The worker supports notification states, retries and failure handling.

Without email provider credentials, notifications are simulated.
Real email delivery can be configured through SMTP or Resend.

## Environment Variables

The `.env.example` file contains the configuration template.

| Variable | Description |
| --- | --- |
| SECRET_KEY | Django secret key |
| DEBUG | Development or production mode |
| DATABASE_URL | PostgreSQL connection URL |
| ALLOWED_HOSTS | Allowed hostnames |
| CSRF_TRUSTED_ORIGINS | Trusted origins |
| MEDIA_ROOT | Optional media storage path |
| SMTP_HOST | Optional email server |
| SMTP_PORT | Optional SMTP port |
| SMTP_USER | Optional SMTP username |
| SMTP_PASSWORD | Optional SMTP password |
| SMTP_USE_TLS | SMTP TLS setting |
| SMTP_USE_SSL | SMTP SSL setting |
| DEFAULT_FROM_EMAIL | Email sender |
| RESEND_API_KEY | Optional email API credentials |
| TRUST_PROXY_HTTPS | Trusted proxy HTTPS setting |
| SEED_DEMO | Enable sample data loading |

The local application runs with SQLite by default.
Production uses PostgreSQL.

Environment credentials must never be committed to GitHub.

## Project Structure

```text
SoundMatch/
├── accounts/
├── artists/
├── bookings/
├── genres/
├── reviews/
├── sound_match/
├── templates/
├── static/
├── media/
├── manage.py
├── requirements.txt
├── render.yaml
├── start_server.py
└── README.md
```

## Database and Relationships

The five main applications are Accounts, Artists, Bookings,
Genres and Reviews.

The main database models are:

- AppUser
- Artist
- Booking
- Genre
- Review

BookingNotification is an additional model used for asynchronous
notification processing.

The application implements one-to-many and many-to-many relationships,
database constraints and ownership-based access.

## Testing

The project includes 37 automated tests covering authentication,
permissions, CRUD operations, validation, bookings, favorites,
reviews, REST API and asynchronous notification processing.

Run the tests:

```powershell
python manage.py test
```

Check the project configuration:

```powershell
python manage.py check
```

Check for missing migrations:

```powershell
python manage.py makemigrations --check --dry-run
```

## Deployment

The application is deployed on Render.

Live URL: https://soundmatch-e3i4.onrender.com/

Production configuration includes:

- PostgreSQL
- Gunicorn
- WhiteNoise
- Environment variables
- HTTPS
- Automatic migrations
- Static file collection
- Background notification processing

The `render.yaml` file defines the web service and PostgreSQL database.

The free hosting instance may sleep after inactivity, so the first
request may take longer. Free database availability is time-limited,
and newly uploaded media files may not persist after redeployment.

The homepage, artist catalog, registration page and REST API have
been verified online. The complete booking workflow can be tested
using the demonstration instructions above.

## Disclaimer

SoundMatch is an educational project. Artist profiles, images and
booking prices are used as demonstration data and do not represent
verified commercial offers.

## Author

Alexandra Koykova

SoftUni – Django Advanced, 2026
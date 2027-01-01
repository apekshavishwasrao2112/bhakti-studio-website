# Bhakti Studio

Bhakti Studio is a Django-powered music production and studio-service booking platform. It gives customers a place to explore Hindi and Marathi work, send a studio booking request, and ask common questions. Staff can review bookings, manage demo records, and use a staff dashboard.

The project brings the customer journey (service discovery, demos, booking, and follow-up) together with database-backed staff tools. A booking starts as **Pending** and can be progressed by staff through the booking workflow documented below.

## 🧭 Project overview

Customers can open the home page, browse embedded YouTube demonstrations, choose a booking language, and submit their name, phone number, service, date, and time. The booking form sends its request asynchronously and shows a success dialog or an error without a full-page form submission.

Staff have two booking interfaces:

- The custom staff dashboard at `/bhakti-secure-admin-portal-84729/dashboard/` shows booking counts and a searchable booking table.
- Django administration at `/admin/` provides the database-backed Booking and Demo changelists. The Booking Actions column uses Fetch requests to update the booking row without reloading the changelist.

The booking form provides English, Marathi, and Hindi labels and saves the selected language. Public demo pages are organized into Hindi and Marathi categories. The customer chatbot is a small keyword-based responder; it is not connected to a language model and does not save conversations.

## ✨ Main features

- **Online booking:** accepts a customer name, 10-digit phone number, service, date, time, and language. The server rejects a phone number that is not exactly 10 digits and a booking date before the local current date.
- **Three booking-form languages:** English (`en`), Marathi (`mr`), and Hindi (`hi`).
- **Booking lifecycle:** Pending, Confirmed, Rejected, and Completed, with status-appropriate actions in Django administration.
- **Booking management:** staff can filter/search bookings, transition status, and delete rejected or completed bookings in the Django admin. The separate dashboard also presents status-based buttons and a client-side search.
- **Hindi and Marathi demos:** public category pages display demo records from the database, including a `NEW` badge when a record's `is_new` flag is set.
- **YouTube playback:** demo URLs are validated as supported YouTube URLs; pages use YouTube thumbnails and embed players.
- **Customer chatbot:** returns preset responses about booking, pricing, demos, and location. The conversation exists in the page only and is not persisted.
- **Staff sign-in:** a custom staff login/logout flow uses Django authentication; the built-in Django admin is also available to authorized staff.
- **Staff dashboard:** provides total, pending, confirmed, and completed booking counts, recent booking details, and links to the site's demo sections.
- **Staff assistant endpoint:** a rule-based staff assistant can report matching booking counts/lists and add or update a demo from a language, category, and YouTube URL payload. It is not an external AI integration.
- **WhatsApp click-to-chat:** confirm/reject actions can open a prefilled WhatsApp message for staff review. The site creates a link; it does not send WhatsApp messages automatically or use the WhatsApp Business API.
- **Seed demo data:** the `demos` migrations create the Demo table and seed initial Hindi and Marathi YouTube records.
- **Local and production database options:** SQLite is the default local database; MySQL can be selected with environment variables.

## 🗺️ Website pages and navigation

### Customer-facing pages

| Page | Route | Purpose |
|---|---|---|
| Welcome splash | `/welcome/` | Displays the branded video-background landing screen; selecting the logo opens the main page. |
| Root entry | `/` | Redirects visitors to `/welcome/`. |
| Main home | `/logo/`, `/wel2/` | Introduces the studio and links to booking and Hindi/Marathi demos. `/logo` and `/wel2` are also configured aliases. |
| Booking | `/booking/` | Lets customers select English, Marathi, or Hindi and submit a booking request. `/booking` is also configured. |
| Election demos | `/election/` | Shows Marathi election demos and records in the `general` category. |
| Campaign demos | `/campaign/` | Shows Marathi campaign demos. |
| Loudspeaker demos | `/loudspeaker/` | Shows Marathi loudspeaker demos. |
| Production demos | `/pro/` | Shows Marathi production demos. |
| Events demos | `/events/` | Shows Marathi event demos. |
| Dialogue demos | `/dia/` | Shows Marathi dialogue-category demos. |
| Social / about | `/social/`, `/about/` | Shows social, studio, and video content. `/about/` uses the same social view. |
| Hindi demos | `/hindi-demos/` | Shows Hindi demo records. |

Most demo pages inherit the shared demo layout and include the customer chatbot.

### Staff pages

| Page | Route | Purpose |
|---|---|---|
| Staff login | `/bhakti-secure-admin-portal-84729/login/` | Authenticates staff accounts. A successful staff login opens the dashboard. |
| Staff dashboard | `/bhakti-secure-admin-portal-84729/dashboard/` | Shows booking totals and a searchable table with status actions. |
| Staff assistant | `/bhakti-secure-admin-portal-84729/ai-assistant/` | Provides the rule-based booking query and demo-add assistant UI. |
| Website preview link | `/bhakti-secure-admin-portal-84729/website/` | Redirects to the main home page (`/logo/`). |
| Staff logout | `POST /bhakti-secure-admin-portal-84729/logout/` | Ends the staff session. Logout is a POST request. |

### Django administration

| Page | Route | Purpose |
|---|---|---|
| Django admin index | `/admin/` | Built-in Django administration; requires an authorized account. |
| Booking changelist | `/admin/bookings/booking/` | Lists, filters, searches, and manages bookings. |
| Demo changelist | `/admin/demos/demo/` | Creates, edits, searches, filters, and deletes demo records. |
| Booking action endpoints | `/admin/bookings/booking/<id>/confirm/`, `/reject/`, `/complete/`, `/delete/` | POST-only, permission-checked booking actions used by the Booking Actions column. |
| Booking status snapshot | `/admin/bookings/booking/statuses/?ids=...` | Returns current status and available actions for changelist rows. |

### JSON endpoints

| Method and route | Purpose |
|---|---|
| `POST /booking/` | Validates and saves a booking; returns JSON success or validation error. |
| `POST /chat/` | Returns a keyword-based customer chatbot reply. `/chat` is also configured. |
| `POST /admin-ai-chat` | Handles staff-assistant requests; requires an authenticated staff user. |
| `POST /update-status/<booking_id>/<status>/` | Legacy custom-dashboard status endpoint. The dashboard sends a Fetch request and reloads after success. A no-trailing-slash alias is also configured. |
| `POST /delete-booking/<booking_id>/` | Legacy custom-dashboard delete endpoint. A no-trailing-slash alias is also configured. |

The legacy dashboard endpoints are separate from the permission-checked Django admin action endpoints described in the booking workflow.

## 🧰 Technology stack

| Technology | Use in this project |
|---|---|
| Python | Application language. |
| Django 6.0.7 | Web framework, ORM, forms, authentication, admin, migrations, and URL routing. |
| HTML and Django Template Language | Page markup and server-rendered views in `templates/`. |
| CSS | Local page, booking, dashboard, and admin styling under `static/css/`. |
| Bootstrap 5.3.2 | CDN-loaded styles and bundle on the demo pages and related public content. |
| JavaScript | Browser interactions, language selection, video playback, chatbot requests, and staff actions. |
| Fetch API | Asynchronous booking submissions, staff assistant requests, and booking status/actions. |
| SQLite | Default local database at the project root (`db.sqlite3`). |
| MySQL and `mysqlclient` | Optional production database backend when `USE_SQLITE=false`. |
| YouTube | External thumbnails and embedded demo playback. |
| WhatsApp click-to-chat | Opens prefilled staff-reviewed booking messages; no automatic sending. |
| Gunicorn | WSGI server specified in the `Procfile`. |
| WhiteNoise | Serves collected static files when production/MySQL mode is configured. |
| Railway | Deployment target described by the Procfile and environment-based settings; deployment state is not verified here. |
| Git and GitHub | Source control and the hosted repository. |

The templates also load Font Awesome, Google Fonts, and AOS from CDNs on pages that reference them.

## 🏗️ Project architecture

The project uses Django's Model-View-Template (MVT) pattern:

1. **Models** in `bookings/models.py` and `demos/models.py` define the records stored through Django's ORM.
2. **Forms** validate customer booking input and staff demo input.
3. **Views** process requests, query or update models, and return rendered templates or JSON responses.
4. **URL configurations** in each application map routes to views; `config/urls.py` combines them. The root route redirects to `/welcome/`.
5. **Templates** render HTML pages and provide the browser-side interaction hooks.
6. **Static assets** provide CSS, JavaScript, images, video, and audio. Fetch-based JavaScript communicates with JSON endpoints where implemented.
7. **Django migrations** create or change schema and, for demos, seed initial content.

`config/settings.py` chooses the database from environment variables, loads templates from the root `templates/` directory, and configures static-file handling.

## 📁 Project folder structure

The tree below shows the project source and important local/deployment files. `.venv`, Python caches, generated `staticfiles/`, and other build output are omitted. `.env` and `db.sqlite3` are local/ignored files and may not be present in a fresh clone.

```text
bhakti-studio-website/
├── accounts/
│   ├── migrations/
│   │   └── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── bookings/
│   ├── migrations/
│   │   ├── 0001_initial.py
│   │   └── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── chatbot/
│   ├── migrations/
│   │   ├── 0001_initial.py
│   │   ├── 0002_delete_chathistory.py
│   │   └── __init__.py
│   ├── apps.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── config/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── demos/
│   ├── migrations/
│   │   ├── 0001_initial.py
│   │   ├── 0002_seed_demo_videos.py
│   │   └── __init__.py
│   ├── static/demos/admin/
│   │   └── demo_form_v2.js
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── studio/
│   ├── migrations/
│   │   └── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── static/
│   ├── audio/
│   │   └── welcome.wav
│   ├── css/
│   │   ├── admin_dashboard.css
│   │   ├── admin_filters.css
│   │   ├── admin_login.css
│   │   ├── booking.css
│   │   ├── client-dashboard.css
│   │   ├── dashboard.css
│   │   ├── hindi_demos.css
│   │   ├── wel2.css
│   │   └── welcome.css
│   ├── images/
│   │   ├── LogoBhakti.png
│   │   ├── avi1.jpeg ... avi5.jpeg
│   │   ├── favicon.ico.png
│   │   ├── welbg2.jpg
│   │   └── welimg.jpg
│   ├── js/
│   │   ├── booking_admin.js
│   │   └── script.js
│   └── videos/
│       ├── music.mp4
│       ├── v1.mp4 ... v4.mp4
├── templates/
│   ├── admin/
│   │   ├── bookings/whatsapp_redirect.html
│   │   └── base_site.html
│   ├── admin_ai_assistant.html
│   ├── admin_chatbot.html
│   ├── admin_dashboard.html
│   ├── admin_login.html
│   ├── booking.html
│   ├── campaign.html
│   ├── chatbot.html
│   ├── dashboard.html
│   ├── dialouge.html
│   ├── election.html
│   ├── events.html
│   ├── hindi_demos.html
│   ├── loudspeaker.html
│   ├── production.html
│   ├── socialMedia.html
│   ├── wel2.html
│   └── welcome.html
├── .env.example
├── .gitignore
├── Procfile
├── README.md
├── manage.py
└── requirements.txt
```

`templates/dashboard.html` and `templates/admin_chatbot.html` are present but are not rendered by the active URL/view configuration. The active staff dashboard is `admin_dashboard.html`; the standalone assistant is `admin_ai_assistant.html`.

## 🧩 Django applications

| App | Responsibility |
|---|---|
| `accounts` | Custom staff login and POST logout views. It defines no custom model; it authenticates Django user accounts and only logs in staff users. |
| `bookings` | `Booking` model, customer `BookingForm`, public booking endpoint, legacy custom-dashboard endpoints, and Django admin status actions. |
| `demos` | `Demo` model, YouTube URL validation and ID extraction, admin form/management, seeded demo migration, and public Hindi/Marathi category pages. |
| `chatbot` | Customer keyword-response endpoint and staff-assistant endpoint. It currently has no active model; a historical `ChatHistory` table is removed by migration `0002`. |
| `studio` | Welcome and main pages, staff dashboard, dashboard preview redirect, and staff assistant page. It defines no custom model. |

## 🗃️ Database design

### `Booking`

| Field | Type / behavior |
|---|---|
| `id` | Django-generated primary key. |
| `name` | Customer name, up to 255 characters. |
| `phone` | Phone string, up to 20 characters; the booking form validates exactly 10 digits. |
| `service` | Service label stored as text. The booking page currently offers song recording, video reel, and announcement. |
| `booking_date` | Date, indexed; the form disallows dates before the local current date. |
| `booking_time` | Time-slot string, up to 50 characters. |
| `language` | Language code, defaults to `en`; the form accepts `en`, `mr`, and `hi`, falling back to `en` for other submitted values. |
| `status` | Indexed text choice; defaults to `Pending`, with `Pending`, `Confirmed`, `Rejected`, and `Completed` values. |
| `created_at` | Automatically set creation timestamp. |

Bookings are ordered by creation time and have a composite index on status and booking date. There are no foreign-key relationships on this model.

### `Demo`

| Field | Type / behavior |
|---|---|
| `id` | Django-generated primary key. |
| `title` | Demo title, up to 255 characters. |
| `video_url` | URL up to 500 characters; validated to a supported YouTube host and video-ID format. |
| `language` | Language label, indexed (seed data uses `hindi` or `marathi`). |
| `category` | Category string, indexed; defaults to `general`. |
| `is_new` | Boolean used by public templates for the `NEW` badge; defaults to true. |
| `created_at` | Automatically set creation timestamp. |

The database has a composite index on language/category and a uniqueness constraint on `(video_url, language, category)`. `video_id` and `embed_url` are derived properties, not database columns.

### Other records and database modes

The project uses Django's built-in user, session, and authentication tables; `accounts` does not add a custom user model. `studio` has no model. There is no active chatbot history table: migration `0002_delete_chathistory.py` removes the historical model.

With `USE_SQLITE=true`, Django uses the root `db.sqlite3`. With `USE_SQLITE=false`, settings require MySQL host, database name, user, and password and use `mysqlclient`; `DB_PORT` defaults to `3306`. The MySQL configuration sets the connection character set to `utf8mb4`.

The active application tables are `bookings_booking` and `demos_demo`. Authentication uses Django's built-in `auth_user` table (there is no custom user model); standard auth, admin-log, content-type, migration, and session tables are managed by Django. The current chatbot has no model or persisted conversation table. Its historical `ChatHistory` model is removed by `chatbot.0002_delete_chathistory`.

### Separate legacy-table cleanup

The application source and migrations do not use the legacy tables named `admin`, `bookings`, or `chat_history`. The current Booking model uses `bookings_booking`; dropping the old `bookings` table removes its old rows rather than migrating them. The plain `admin` table is not Django's admin app; Django's admin log table is `django_admin_log`.

Cleanup is deliberately **not** part of application startup or regular migrations. After independently confirming the Railway service is connected to the intended existing MySQL database, use its service console:

```sh
# Read-only by default: displays the configured DB and counts in the exact legacy allowlist
python manage.py cleanup_legacy_tables

# Only after reviewing the dry-run output; replace the placeholder with its exact DB name
python manage.py cleanup_legacy_tables --apply --confirm-database <exact_DB_NAME>
```

The command refuses non-MySQL backends, requires an exact database-name confirmation for `--apply`, checks for foreign-key references, and only targets those three exact legacy table names. It does not touch Django tables or run `flush`. MySQL table drops are permanent and are not rolled back; take an approved database backup first. If the command reports foreign-key references, stop and review them rather than disabling constraint checks. Do not report cleanup complete until a fresh table listing confirms those legacy names are absent and Django tables/data remain.

## 🔄 Booking workflow

1. A customer submits `/booking/`. The page uses Fetch to send the form with its CSRF token to the booking view.
2. `BookingForm` validates the phone number, booking date, and language. A valid booking is saved with status **Pending**. The browser displays a success dialog; invalid submissions return JSON errors.
3. Staff can manage the record from either staff interface:
   - In Django admin, **Pending** offers **Confirm** and **Reject**; **Confirmed** offers **Complete**; **Rejected** and **Completed** offer **Delete**.
   - In the custom dashboard, buttons are displayed according to the same status categories. Its Fetch requests reload the dashboard after a successful operation.
4. Django admin status actions are POST requests with CSRF protection and permission checks. They enforce Pending → Confirmed/Rejected and Confirmed → Completed. The response includes the saved status and all available next actions; JavaScript replaces the status/actions in that row without reloading. On page restoration, a no-store status endpoint refreshes the visible rows from the database.
5. Deletion in Django admin is a POST request, asks for confirmation in the browser, and is restricted to Rejected or Completed bookings. On success, the row is removed.
6. Confirm and Reject can open a prefilled WhatsApp click-to-chat draft in the saved booking language when the phone number is a valid Indian mobile number. Staff still review and send the message in WhatsApp; status updates do not send a WhatsApp message automatically. Completing a booking does not generate a completion message in the current admin action implementation.

The custom dashboard's `/update-status/` and `/delete-booking/` routes are legacy endpoints distinct from the Django admin actions. The dashboard sends them via Fetch and reloads after a successful response.

## 💬 Chatbot functionality

### Customer chatbot

The chatbot UI is included on the demo pages. It sends a JSON message to `POST /chat` (also available at `/chat/`) and displays the returned `reply`. The Django view responds to keyword groups about pricing, announcements/demos, location, and booking; it does not call an external AI service. The browser sends a language field, while the current response logic chooses replies from the message text and is primarily Marathi. No conversation history is written to the database.

### Staff assistant

The staff assistant page is `/bhakti-secure-admin-portal-84729/ai-assistant/`; its browser sends POST JSON to `/admin-ai-chat` with a CSRF header. The endpoint checks that the requester is authenticated and is staff. It can return matching booking counts or a list of up to 50 matching bookings, and accepts language/category/YouTube URL data to add or update a demo. This is a rule-based endpoint rather than a model-backed AI integration.

## 🎬 Video demonstration management

`Demo` records store a title, YouTube URL, language, category, `is_new` flag, and creation timestamp. The model validator accepts supported YouTube watch, short, embed, live, or `/v/` URL formats and rejects non-YouTube hosts or malformed video IDs. Public templates build thumbnails and embedded players from the extracted YouTube ID.

The standard Django admin Demo form offers Hindi `general` and Marathi `election`, `campaign`, `loudspeaker`, `production`, and `events` categories. The public dialogue and social pages also query the `dialogue` and `social` categories seeded in the initial demo migration. The `NEW` badge is driven by `is_new`; the staff assistant marks existing records in a language/category as not new when it adds or updates a demo.

## 🔐 Security

- `SECRET_KEY` is required through environment configuration; secrets and database passwords should not be committed.
- Django authentication and staff checks protect the custom dashboard, assistant, and administration. The dashboard and assistant additionally check the relevant booking/demo model permissions. Django's built-in password handling is used; administrator accounts are created through Django commands.
- `CsrfViewMiddleware` is enabled. Booking submissions and staff state-changing requests use POST and CSRF protection. The customer chatbot endpoint is explicitly CSRF-exempt and is intended to return preset replies rather than modify records.
- Django admin actions check staff permissions and the relevant per-object permission. Booking deletion requires a terminal status and a confirmation in the browser.
- The staff assistant checks authentication and `is_staff`.
- Cookie `HttpOnly` and `SameSite=Lax` options are configured. `SECURE_COOKIES` controls the Secure attribute and defaults to false in SQLite mode and true in MySQL mode.
- `DJANGO_DEBUG` should be false in production; `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` should be set to the deployment's actual host/origin.
- Demo URL validation restricts stored playback URLs to supported YouTube domains.

These settings do not replace production review of host names, HTTPS, database access, secrets, and deployment configuration.

## 🪟 Local installation and setup (Windows PowerShell)

Run the following from the directory where you want the checkout:

```powershell
git clone https://github.com/apekshavishwasrao2112/bhakti-studio-website.git
Set-Location bhakti-studio-website

py -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -r requirements.txt

Copy-Item .env.example .env
notepad .env
```

In the editor, replace the `SECRET_KEY` placeholder with a private random secret and keep `USE_SQLITE=true` for local work. Then run:

```powershell
python manage.py check
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/`. Do not commit the resulting `.env` file.

## ⚙️ Environment variables

The settings load a root `.env` file with `python-dotenv`; environment variables supplied by the host can also configure the same settings. `.env.example` contains placeholders, not credentials.

| Variable | Required / default | Purpose |
|---|---|---|
| `SECRET_KEY` | Required | Django secret key. Keep private and use a deployment-specific value. |
| `DJANGO_DEBUG` | Defaults to `true` in SQLite mode and `false` in MySQL mode | Controls Django debug mode. Set `false` in production. |
| `USE_SQLITE` | Defaults to `true`; accepted values are `true` or `false` | Selects SQLite or MySQL. MySQL variables are ignored when SQLite is selected. |
| `ALLOWED_HOSTS` | Defaults to `localhost,127.0.0.1,testserver` | Comma-separated host names Django may serve. |
| `CSRF_TRUSTED_ORIGINS` | Defaults to empty | Comma-separated trusted origins, including scheme (for example `https://your-domain.example`). |
| `SECURE_COOKIES` | Defaults to `false` for SQLite and `true` for MySQL | Enables Secure session and CSRF cookies when set to `true`; production should use HTTPS. |
| `DB_HOST` | Required when `USE_SQLITE=false` | MySQL server host. |
| `DB_NAME` | Required when `USE_SQLITE=false` | MySQL database name. |
| `DB_USER` | Required when `USE_SQLITE=false` | MySQL username. |
| `DB_PASSWORD` | Required when `USE_SQLITE=false` | MySQL password. |
| `DB_PORT` | Optional; defaults to `3306` | MySQL server port. |
| `PORT` | Supplied by Railway at runtime | Port used by the `Procfile` Gunicorn command. |

Example local values (replace the secret placeholder; do not use it as a real key):

```dotenv
SECRET_KEY=replace-with-a-private-random-secret
DJANGO_DEBUG=True
USE_SQLITE=true
ALLOWED_HOSTS=localhost,127.0.0.1
CSRF_TRUSTED_ORIGINS=
SECURE_COOKIES=false
```

For MySQL, set `USE_SQLITE=false` and provide `DB_HOST`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, and optionally `DB_PORT`. When SQLite is selected, the project uses the root `db.sqlite3` file and does not require the MySQL variables.

## 🧱 Database and administrator commands

```powershell
# Apply all migrations, including the initial demo seed migration
python manage.py migrate

# Create an administrator interactively
python manage.py createsuperuser

# Change an existing user's password interactively
python manage.py changepassword username

# Create migration files after changing models
python manage.py makemigrations

# Show migration state
python manage.py showmigrations

# Inspect SQL for one app migration
python manage.py sqlmigrate bookings 0001
```

`migrate` applies existing migration files; `makemigrations` is for model changes and is not needed for a normal fresh setup.

## 🚆 Railway deployment

The repository includes a `Procfile` with this start command:

```text
web: python -m gunicorn --chdir . config.wsgi:application --bind 0.0.0.0:$PORT
```

Deployment outline:

1. Push the repository to GitHub and create or select a Railway project/service connected to that GitHub repository and deployment branch.
2. Configure Railway service variables: a private `SECRET_KEY`, `DJANGO_DEBUG=False`, `USE_SQLITE=false`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, and MySQL `DB_HOST`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, and optional `DB_PORT`. Railway provides the runtime `PORT`.
3. Use a MySQL service and copy its connection values into the web service's variables. Do not put database credentials in Git or `.env.example`.
4. Before serving the new release, apply migrations in the production environment:

   ```sh
   python manage.py migrate
   ```

5. Collect static files as part of the production release process:

   ```sh
   python manage.py collectstatic --noinput
   ```

   `STATIC_ROOT` is `staticfiles/`. Whenever `DJANGO_DEBUG=False`, settings add WhiteNoise middleware and the runserver static-file override, independent of whether the database is SQLite or MySQL. WhiteNoise uses compressed static-file storage.
6. Confirm the deployment logs and application health in Railway. The current Procfile starts Gunicorn; it does not itself run migrations or `collectstatic`.

The legacy-table cleanup command is a separate, manually reviewed operation described in [Separate legacy-table cleanup](#separate-legacy-table-cleanup); do not add it to the Procfile, build, release, or startup commands.

When Railway's GitHub connection and automatic deployment trigger are enabled, a push to the configured branch can trigger a deployment. Branch selection and trigger settings live in Railway; no Railway-specific configuration file or CI workflow is defined in this repository.

This README describes the Django source and its deployment configuration. The live URL below is included as requested, but the currently deployed application version has not been verified as this Django version.

## 🛠️ Useful Django commands

```powershell
# Validate settings and app configuration
python manage.py check

# Check whether model changes need migrations
python manage.py makemigrations --check --dry-run

# Apply pending migrations
python manage.py migrate

# Run the application test suite
python manage.py test

# Collect production static assets
python manage.py collectstatic --noinput

# Create a staff administrator
python manage.py createsuperuser

# Start the local development server
python manage.py runserver
```

## 🔗 Live project links

- **Live Website:** [https://bhakti-studio-website-production.up.railway.app/](https://bhakti-studio-website-production.up.railway.app/)
- **GitHub Repository:** [https://github.com/apekshavishwasrao2112/bhakti-studio-website](https://github.com/apekshavishwasrao2112/bhakti-studio-website)

The live website link is provided for reference; the deployed version has not been verified as the Django application documented here.

## 👩‍💻 Developer

**Developed and Deployed by Apeksha Vishwasrao**

- GitHub: [https://github.com/apekshavishwasrao2112](https://github.com/apekshavishwasrao2112)
- LinkedIn: [https://www.linkedin.com/in/apeksha-vishwasrao-10a5a1343/](https://www.linkedin.com/in/apeksha-vishwasrao-10a5a1343/)
- Email: [apekshavishwasrao2112@gmail.com](mailto:apekshavishwasrao2112@gmail.com)

<div align="center">

# 🚚 AA Fenrir

**Freight delivery system for [Alliance Auth](https://gitlab.com/allianceauth/allianceauth).**
Quote courier contracts, track them from your corporation's contracts and manage your routes in one place.

[![Release](https://img.shields.io/pypi/v/aa-fenrir?label=release)](https://pypi.org/project/aa-fenrir/)
[![Python](https://img.shields.io/pypi/pyversions/aa-fenrir)](https://pypi.org/project/aa-fenrir/)
[![Django](https://img.shields.io/pypi/frameworkversions/django/aa-fenrir.svg?label=django)](https://pypi.org/project/aa-fenrir/)
[![License](https://img.shields.io/github/license/geuthur/aa-fenrir)](LICENSE)
<br>
[![Checks](https://github.com/Geuthur/aa-fenrir/actions/workflows/autotester.yml/badge.svg)](https://github.com/Geuthur/aa-fenrir/actions/workflows/autotester.yml)
[![pre-commit.ci status](https://results.pre-commit.ci/badge/github/Geuthur/aa-fenrir/master.svg)](https://results.pre-commit.ci/latest/github/Geuthur/aa-fenrir/master)
[![Translation status](https://weblate.geuthur.de/widget/allianceauth/aa-fenrir/svg-badge.svg)](https://weblate.geuthur.de/engage/allianceauth/)

[Features](#-features) · [Installation](#-installation) · [Permissions](#-permissions) · [Settings](#%EF%B8%8F-settings) · [Updating](#-updating) · [Translations](#-translations)

</div>

______________________________________________________________________

## ✨ Features

|     | Area                | What you get                                                                                                                                  |
| :-: | :------------------ | :-------------------------------------------------------------------------------------------------------------------------------------------- |
| 🧮  | **Calculator**      | Freight quote from volume and collateral for a saved route or any two configured systems, with an itemized breakdown                          |
| 📦  | **Contracts Queue** | Courier contracts of the added corporations, synced from ESI, with status filter, search and totals for pending contracts, volume and rewards |
| 🛣️  | **Route Admin**     | Create, edit and delete route presets (fees, limits, service type) and the solar systems available for quotes, plus cyno waypoints per route  |
| 🏢  | **Administration**  | Sync status of every contract handler (corporation), manual update and removal of a handler                                                   |

**Everywhere**

- 📋 Paste cargo copied from the EVE client into the calculator to fill in volume and collateral
- ⛽ Fuel estimate for jump freighters, rush surcharge (+35 %) and alliance subsidy (-12 %) in the quote
- 🧾 Step-by-step contract assistant with copy buttons for the in-game contract
- ⭐ Up to 5 favorite routes as quick-select buttons
- 🔔 Notifications for new and changed contracts, switchable per user
- 🌍 Translated into several languages via Weblate

## 📦 Installation

> [!IMPORTANT]
> **Requirements:** Alliance Auth **5.5** or newer, Python 3.12 to 3.14.
> AA Fenrir uses [django-eveonline-sde](https://pypi.org/project/django-eveonline-sde/) for EVE static data; it is installed automatically.

### 1. Install the package

Activate the virtual environment of your Alliance Auth, then:

```shell
pip install aa-fenrir
```

### 2. Add the apps to `local.py`

```python
INSTALLED_APPS += [
    "eve_sde",  # skip if already installed
    "aafenrir",
]

# Required by eve_sde, skip if already present
INSTALLED_APPS = ["modeltranslation"] + INSTALLED_APPS
```

### 3. Add the scheduled tasks to `local.py`

```python
if "aafenrir" in INSTALLED_APPS:
    CELERYBEAT_SCHEDULE["AA Fenrir :: Update Freight Contracts"] = {
        "task": "aafenrir.tasks.aafenrir_task",
        "schedule": crontab(minute=0, hour="*/1"),  # every hour
    }

# Skip if you already have it
if "eve_sde" in INSTALLED_APPS:
    CELERYBEAT_SCHEDULE["EVE SDE :: Check for SDE Updates"] = {
        "task": "eve_sde.tasks.check_for_sde_updates",
        "schedule": crontab(minute="0", hour="12"),  # daily 12:00 UTC
    }
```

### 4. Migrate, load the SDE and collect static files

```shell
python manage.py migrate eve_sde   # skip if already migrated
python manage.py migrate aafenrir
python manage.py esde_load_sde   # once, skip if already loaded
python manage.py collectstatic --noinput
```

### 5. Restart Alliance Auth

Restart your supervisor services (or containers) so the workers pick up the new tasks.

### 6. Give permissions and add your corporation

Give your members `aafenrir.basic_access` (see [Permissions](#-permissions)). A user with `manage_access` adds the corporation under **Add Company**; the character used for it needs to grant the ESI scopes the app asks for (corporation contracts and structures).

<details>
<summary><b>Optional: own log file</b></summary>

Make sure Alliance Auth can write to the `log` folder.

```python
LOGGING["handlers"]["aafenrir_file"] = {
    "level": "INFO",
    "class": "logging.handlers.RotatingFileHandler",
    "filename": os.path.join(BASE_DIR, "log/aafenrir.log"),
    "formatter": "verbose",
    "maxBytes": 1024 * 1024 * 5,
    "backupCount": 5,
}
LOGGING["loggers"]["extensions.aafenrir"] = {
    "handlers": ["aafenrir_file"],
    "level": "DEBUG",
}
```

</details>

## 🔐 Permissions

| Permission      | Who should get it             | Grants                                                                                                    |
| :-------------- | :---------------------------- | :-------------------------------------------------------------------------------------------------------- |
| `basic_access`  | All members                   | Use the app: Calculator, Contracts Queue and Settings                                                     |
| `manage_access` | Logistics managers            | Route Admin and **Add Company** (add or update the contract handler of a corporation)                     |
| `full_access`   | Admins of the courier service | Everything of `manage_access` plus the Administration; also receives the notification about new contracts |

## ⚙️ Settings

All settings are optional and go into `local.py`.

| Setting                      | Default         | Description                                                                       |
| :--------------------------- | :-------------- | :-------------------------------------------------------------------------------- |
| `AA_FENRIR_APP_NAME`         | `"AA Fenrir"`   | Name of the app in the menu                                                       |
| `AA_FENRIR_MAX_VOLUME`       | `10000000`      | Upper limit of the cargo volume in m³ in the calculator when no route is selected |
| `AA_FENRIR_MAX_COLLATERAL`   | `1000000000000` | Upper limit of the collateral in ISK in the calculator when no route is selected  |
| `AA_FENRIR_TASKS_TIME_LIMIT` | `1200`          | Time in seconds after which a task times out                                      |
| `AA_FENRIR_BULK_BATCH_SIZE`  | `500`           | Reserved batch size for bulk database inserts; the app does not use it yet        |

## 🔄 Updating

```shell
pip install -U aa-fenrir
python manage.py migrate aafenrir
python manage.py collectstatic --noinput
```

Then restart Alliance Auth. Check the [CHANGELOG](CHANGELOG.md) for breaking changes first.

## 🌍 Translations

[![Translations](https://weblate.geuthur.de/widget/allianceauth/aa-fenrir/multi-auto.svg)](https://weblate.geuthur.de/engage/allianceauth/)

Help translate AA Fenrir into your language on [Weblate](https://weblate.geuthur.de/engage/allianceauth/).

## 🤝 Contributing

Bug reports and ideas are welcome in the [issues](https://github.com/Geuthur/aa-fenrir/issues). Before a pull request, please read the [contribution guidelines](CONTRIBUTING.md).

If you like the app, you can support it here:

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/W7W810Q5J4)

# Changelog

## [In Development] - Unreleased

<!--
> [!NOTE]
>

> [!TIP]
>

> [!IMPORTANT]
>

> [!WARNING]
>

> [!CAUTION]
>

Section Order:

### Added
### Fixed
### Changed
### Removed
-->

<!-- Your changes go here -->

### Fixed

- Development dependencies: `minimatch` 11.0.10 → 11.0.31 in the root lockfile (Dependabot alert GHSA-p9q2-3w37-w9wr, CPU DoS); the app itself is not affected

## [1.2.2] - 2026-12-27

### Changed

- ESI compatibility date raised to `2026-11-19`
- The translation scanner strips TypeScript with Vite; the unmaintained `i18next-scanner-typescript` is removed
- CI: pull requests test the required combinations and Python 3.14 (6 jobs instead of 17); all combinations, Alliance Auth 6 and the migration check run weekly, by hand and in release pull requests
- Ruff replaces flake8, isort, black, pyupgrade, yesqa, black-disable-checker, pygrep-hooks and the pre-commit hooks `check-ast`, `debug-statements` and `check-builtin-literals`; `.flake8` and `.isort.cfg` move to `.ruff.toml`; pylint runs on all CPU cores (`--jobs=0`)

## [1.2.1] - 2026-12-20

### Added

- Light version of all pages for the Flatly theme, Darkly looks as before

### Fixed

- Contract queue: the values in the table are readable in the light theme
- More contrast for small labels, active filters and buttons

### Changed

- No text below 12px, system font instead of a font that was never loaded
- Frontend: aa-geuthur-react 2.1.0, more contrast for small texts, tables can be sorted with the keyboard

## [1.2.0] - 2026-12-20

### Fixed

- Weblate project slug in `.make/config.ini` is `allianceauth` (was `alliance-auth`), so `Report-Msgid-Bugs-To` in the translation files points to the right Weblate page

### Changed

- Frontend: aa-geuthur-react 2.0.1, the language files are revalidated on every page load, so new translations show up without a hard reload

## [1.1.1] - 2026-12-13

### Fixed

- Contract sync no longer fails with an ESI error when the handler has no character or no valid token, it logs a warning and skips the update (`ContractHandler.token()` renamed to `get_token()`)

## [1.1.0] - 2026-12-09

### Added

- Test: the English translation template must not contain `_plural` keys or a plain key next to its `_one`/`_other` forms (Weblate reports them as duplicate strings)

### Fixed

- Security (dev only): `i18next-scanner` uses the app's i18next through `overrides` instead of its bundled i18next 23 (GHSA-6jcc-5g8w-32mx); new plural keys get `_one`/`_other` instead of `_plural`; minimatch 11.0.10 (GHSA-3924-r96c-gp9w)
- Translations: removed duplicate English keys that Weblate reported as duplicate strings (old non-plural key next to its `_one`/`_other` keys, unused `{{count}} Rows`)
- Log entries show the calling module again (e.g. `aafenrir.tasks:45`) instead of `aafenrir.providers` for every message: `AppLogger` names each entry after the module it comes from

### Changed

- Requires Alliance Auth 5.5 or newer and django-eveonline-sde 2.0 or newer
- README: new layout with feature table, step-by-step installation, permission and settings tables with current defaults and an update guide; the translation notes for developers moved to `CONTRIBUTING.md`
- Package description: "Freight delivery system for Alliance Auth" instead of the template placeholder
- **Permissions**: `GeneralManager.has_admin_access` is renamed to `has_full_access`, as in the app template. The API field `has_admin_access` of `user/`, permissions and behavior are unchanged.
- CI: checks run only on pull requests and pushes to `master`; the separate PyPI build test workflow is removed, `release.yml` builds the package on release
- Requires Python 3.12 or newer: CI tests run on 3.12 to 3.14 (and also against MySQL 9.7), pre-commit targets Python 3.12
- Tests: new tox environment `allianceauth-development` (`make tox-tests-development`) and non-blocking CI job "AA Development" test against Alliance Auth 6 / Django 6
- `Permission` and `Group` are imported from Alliance Auth instead of Django
- Frontend: aa-geuthur-react 2.0.0
- CI: non-blocking job "AA Migration" upgrades a MariaDB database from Alliance Auth 5 to Alliance Auth 6 and checks that the data is kept (`.github/scripts/aa6-migration-check.sh`, app-specific `aa6_migration_check.py`)
- Frontend: `tsconfig.app.json` loads the jest-dom types for Vitest, like the app template

### Removed

- Unused legacy bundles: `aa-fenrir.js`, `aa-fenrir.css` and the templates in `templates/aafenrir/bundles/`. React pages did not need them, and their `{% sri_static %}` fails under Alliance Auth 6 (django-sri 1.0).

## [1.0.0] - 2026-11-28

> [!IMPORTANT]
> A new **Administration** page is available for users with the `aafenrir.full_access` permission (no new permission was added). Users with only `manage_access` do not see it. Users with `full_access` now also see the *Route Admin* menu entry, as `full_access` already allowed editing routes.
>
> **Basic access is only granted by `aafenrir.basic_access`.** Users with `manage_access` or `full_access` but without `basic_access` lose access to the pages and the whole API. Give them `basic_access` as well.

### Added

- **Tests**: Added tests for `is_retryable_esi_error` and `ESI_RETRY_STATUS_CODES` (`tests/test_providers.py`) and for the image helpers incl. the `display_name` branches (`tests/test_helpers/test_eveonline.py`), taken from the aa-example template. No change for users.
- **Cyno Coverage in the Transit Routing Chain** (optional, requires [allianceauth-corptools](https://github.com/Solar-Helix-Independent-Transport/allianceauth-corp-tools)):
  - For users with `aafenrir.manage_access` or `aafenrir.full_access`, every waypoint system of the selected route in which a character of a route admin (user with `manage_access` or `full_access`) is currently located, according to corptools, is highlighted in green.
  - Users with `manage_access` only see their own characters. Users with `full_access` see the characters of all route admins, with their own characters listed separately.
  - Clicking a highlighted system opens a popover with the characters there: portrait, name, current station or system, ship and the time of the last location update from corptools.
  - New endpoint `GET /contract/preset/{preset_id}/coverage/` (`403` without manage access, `404` for an unknown route). Without corptools in `INSTALLED_APPS` it returns an empty list and the chain looks as before.
- **Administration**:
  - New page for contract handlers with sync status (synced, outdated, never synced, no character, token error), contract counters, filter and search.
  - Inspection view per handler with contract statistics per status (count, reward, collateral, volume), date range and recent customer notifications.
  - Update a single handler, delete a handler (including its contracts) and queue an update for all handlers (superuser only, as is `force_refresh`).
  - NPC corporations are never shown, their detail endpoints return `404`.
- **Cyno Chain Waypoint Manager (`CynoWaypointManager`)**:
  - Full cyno waypoint pipeline management for intermediate jump beacons in `CreateRouteModal` and `EditRouteModal`.
  - EVE SDE solar system search with debouncing and quick-select from configured route systems.
  - Waypoint reordering (Move Up / Move Down), removal, and visual jump chain visualization in the Calculator.
- **Available Systems DataTable (`RouteAdmin`)**:
  - Converted the available systems list to a TanStack `BaseTable` DataTable (`variant="fenrir"`).
  - Sortable columns for solar system name, security status (with color-coded badges for highsec, lowsec, and nullsec), and region.
  - Dynamic pagination (10, 25, 50, 100, Show All) with localized item count labels.
- **Enhanced Validations & Safety Warnings**:
  - Stargate safety warning when attempting to route Standard Freighters through Nullsec stargates (`Standard Freighters cannot safely transit Nullsec stargates! Please use Jump Freighter service.`).
- **Calculator Limits**: Volume and collateral stay within the limits of the active route. Without a route `AA_FENRIR_MAX_VOLUME` (default 10,000,000 m³) and `AA_FENRIR_MAX_COLLATERAL` (default 1,000,000,000,000 ISK) apply, both can be set in `local.py`.
- **Route Form Value Hints**: The number fields of the create and edit route modals show the entered value in a readable form, for example `15.00 B ISK`, `330,000 m³` or `1.5 h`.
- **Calculator Route Preset Hint**: If a route preset exists for the entered route but base rates are in use, a red pulsing exclamation mark appears next to the reward, and a green pulsing *Apply Route Preset* button next to *Copy ISK*.
- **Add Company**: The menu entry now adds or updates the contract handler in AA Fenrir itself, using the corporation of the selected ESI token character, and queues its contract update. NPC corporations are rejected. It requires `manage_access` or `full_access` and no longer depends on `aa-voicesofwar`.
- **Internationalization (i18n)**:
  - Added full German (`de/translation.json`) and English (`en/translation.json`) translations for new table pagination items, warnings, and cyno waypoint controls.

### Fixed

- **Discord webhook**: A message that `dhooks_lite` rejects (`ValueError` or `TypeError`, e.g. content over 2000 characters) is no longer retried and no longer fails the Celery task, because it is raised before any request is sent; only the type of the exception is logged, so the webhook URL stays out of the log record. `RequestException` and a rejected response are still retried.
- **Frontend**: React Query no longer retries 403, 404 and other 4xx answers three times, so the error shows at once instead of after about seven seconds: `Routing.tsx` uses `createQueryClient` of `aa-geuthur-react` (`^1.7.0`), which retries only network errors and 502/503/504.
- **API**: Every URL of the API now requires `aafenrir.basic_access`, checked centrally by `basic_access_required` (`aafenrir/api/auth.py`) around the API URLs; without it the answer is `403` `{"error": "Permission Denied"}`. Before, the route admin and Administration endpoints checked only `manage_access` or `full_access`, and `menu/` checked nothing.
- **Add Company** (`handler/add/`) now requires `aafenrir.basic_access` in addition to `manage_access` or `full_access`; the higher permissions do not include the basic access.
- The app page (`react_base`) now requires `aafenrir.basic_access` like the repository template. Before, every logged-in user got the page. The unused `character_id` route and context value are removed.
- **Notifications**: The user setting *Disable Notifications* is now respected. Users who disabled notifications no longer receive customer or pilot notifications, neither in Alliance Auth nor via Discord.
- **Administration**: A handler whose expired ESI token can not be deleted (for example because another app still references it) now shows *token error* instead of breaking the whole handler list with a server error.
- **ESI Retry**: The contract update task now retries itself when ESI is down or limited (HTTP 502, 503, 504, error limit, rate limit bucket, network errors and the daily downtime from 11:00 to 11:15 UTC), instead of failing. A structure that ESI cannot return because of such an error is no longer stored as *Unknown structure*; the task retries instead. The daily downtime check honors `DISABLE_DAILY_DOWNTIME_CHECK`.
- **Test Cache**: Tests no longer share the Redis cache with other processes. `testauth/settings/local.py` gives each test run its own random cache `KEY_PREFIX`. Before, ESI responses cached by a running testauth instance on the same Redis were returned instead of the pook responses. Redis stays the cache backend because Alliance Auth needs `django_redis`.
- **Unknown Structures**: A structure is only stored as *Unknown structure* when ESI denies access to it (HTTP 401, 403 or 404). Other errors, for example HTTP 429 or 500, are passed on instead, so the structure is fetched again on the next contract update and no longer stays *Unknown* for good.
- **User Settings**: Each user now has exactly one settings row (`UserSettings.user` is a `OneToOneField` instead of a nullable `ForeignKey`). Before, duplicate rows made loading or saving the settings fail with `MultipleObjectsReturned`. The migration keeps the newest row per user and removes rows without a user.
- **Translation Scanner**: `make react-translations` writes new keys in `en` with the key as value again (`defaultValue` was lost in a config cleanup), instead of an empty string.
- **Contract Sync**: A contract accepted by a corporation no longer aborts the sync of its contract handler. `EveEntity` now uses `eve_id` in `__repr__` and `icon_url` too.
- **Customer Notifications**: The title is now plain text instead of a Python tuple.
- **Contract Notifications**: Notifications for new pending contracts no longer fail because of a missing URL, which also stopped the customer notifications. The link now opens the *Contracts Queue*.
- **Contract Status**: The status choices now use the ESI values `outstanding` and `cancelled` instead of `pending` and `canceled`, and a migration converts stored contracts and customer notifications. New open contracts are counted as pending, are listed in the *Pending* tab, count towards in-transit cargo and trigger pilot notifications. Cancelled contracts count as completed. The names shown in the interface stay the same.
- **Contract Queue**: Pending contracts past their expiry date are listed as *Expired* under *Failed / Canceled* and no longer count towards pending contracts, active in-transit cargo or the rewards pool. The Administration page counts them as failed too. The stored status stays unchanged.
- **Calculator System Dropdowns**: The *Origin* and *Destination* system dropdowns are no longer cut off by the route container.
- **Calculator Input Fields**: Cargo volume, collateral, station, system search, corridor preset and paste fields stay readable when focused. Their colors now come from Bootstrap and follow the Dark and Light theme.
- **Route Edit Form**:
  - Cyno guarded routes show the correct danger level, and saving no longer stores the display text instead of the value.
  - Selecting no corporation now removes the assigned corporation.
  - The collateral percent is shown exactly, for example `7` instead of `7.000000000000001`.
  - The collateral percent stays within the model limit of 9.9999.
- **Calculator Number Fields**: The `m³` and `ISK` units are no longer covered by the spin buttons on hover and focus.
- **Calculator on Mobile**: The quick-select collateral buttons and card headers stay inside their container on small screens.
- **Smooth Modal Exit Transitions (`BaseModal`)**:
  - Resolved premature unmounting and content popping during modal fade-out by keeping the previous modal content in `BaseModal`.
- **Modal Form Spacing & Alignment**:
  - Removed excessive `mt-4` margins above *Service Type* and *Danger Rating* form controls.
  - Replaced Bootstrap `Form.Check` with a clean flexbox layout to ensure checkboxes align perfectly alongside labels without vertical offset.
- **TypeScript ColumnDef Contravariance**:
  - Fixed TypeScript compiler errors with TanStack Table column definitions by updating `BaseTableProps` to `ColumnDef<TData, TValue = any>[]` and explicitly typing `systemColumns`.
- Fixed `make coverage` exiting with 0 when tests failed. The reports are still created, and the target now exits with the status of the test run, or with the status of `coverage report` if the tests passed.
- **Menu Badges**: The pulsing menu and tab badges no longer scale with their number. Only the glow around the badge pulses now.
- **Alliance Auth Template**: AA Fenrir no longer changes the Alliance Auth layout around the app. Tailwind's Preflight reset is no longer loaded, because it changed headings, lists, images, form fields and the sidebar logo of the AA template. The thin scrollbar now applies only inside the app (`.aa-react`), not to the whole page. The app wrapper carries `aa-react` like the other AA apps, the button overrides stay limited to the Administration page and the modals. The look of AA Fenrir itself is unchanged.

### Changed

- **NPC stations**: Solar system and type of an NPC station come from the SDE (`eve_sde`), only its name still comes from ESI (`/universe/names`), as CCP removes the static ESI station route. A station missing in the SDE is not stored, the contract update fails until the SDE is up to date.

- **API error format**: Every error answer of the API (4xx) now has the body `{"error": "<message>"}` and is listed as `ErrorSchema` in the OpenAPI schema, every endpoint lists the `403` of the basic access check. The 404 answers of the route preset, route system and solar system endpoints used `detail` before. The interface shows the message of the API in front of its fixed text.

- Internal: The frontend API calls are split by area into `Api/calls/{routes,contracts,administration}.ts`, each with its own query keys, replacing `Api/ApiCalls.ts` and `Api/query.ts`.

- **Frontend on aa-geuthur-react 1.5.0**: `Main.tsx` calls `initI18n`, the settings (Settings page and the quick-select routes of the Calculator) use `useUserSettings` and read and save `settings/` instead of `user/`, `FilterButtonGroup` comes from the package, and `Styles/index.css` keeps only the tokens and values that differ from the package. Unused `validation.ts` and `getExampleColumns` are removed. No visible change.

- **Discord Notifications**: `thirdparty/discord.py` is aligned with the aa-example building block (embed colours in the module instead of `constants.py`); a failed webhook notification no longer logs the webhook URL with its token, also not through exception texts of `requests` and Celery; tests moved to `tests/test_discord.py`. No change for users.

- **Stylelint**: The pre-commit hook now checks the source CSS in `frontend/src/` (bundles stay excluded); findings fixed without visual change (hex colors as `rgb()`, kebab-case CSS module classes with `localsConvention: camelCaseOnly`).

- **Frontend Dependencies**: `eslint` `^10.15.0` (root and frontend), `typescript-eslint` `^8.72.2` and `zod` 4.6.7 fix the `minimatch` and `zod` security alerts; `aa-geuthur-react` raised to `^1.4.0`.

- **Permissions**: All permission checks go through `GeneralManager` (`aafenrir/managers/general.py`, `General.objects`: `has_basic_access`, `has_management_access`, `has_admin_access`, `users_with_management_access`). `General.Meta.permissions` is a plain tuple; `General.Permission`, the wrappers `get_perm`, `has_perm`, `has_any_perm` and the helper `aafenrir.helpers.permission` are removed. `managers.py` became the package `aafenrir/managers/`. The endpoints no longer check `basic_access` themselves, the API checks it centrally. Permissions and behavior are unchanged.

- **AppLogger**: The `AppLogger` is created only once in `aafenrir/providers.py`. `managers.py`, `models/fenrir.py`, `tasks.py` and `thirdparty/discord.py` import it with `from aafenrir.providers import logger` instead of building their own. `views.py` never used its logger, so it no longer creates one. Log records now carry the logger name `aafenrir.providers` instead of the module name; the `[Fenrir]` prefix is unchanged.

- **Translation Files**: The language files hold only real translations as Weblate writes them, missing keys fall back to English. The scanner maintains only `en`; empty placeholders were removed from the other languages.

- **Bundled Package Translations**: `aa-geuthur-react` raised to `^1.3.0`. The package bundles its own translations and registers them with i18next through `AaReactProvider`, so `Main.tsx` lists only the namespace `translation`, the copies under `aafenrir/static/aafenrir/i18n/<lng>/aa-geuthur-react.json` are removed and `make react-copy-translations` no longer copies them. Untranslated strings in `frontend/i18n/<lng>/translation.json` are empty instead of English (`i18next-scanner` writes the key as value only for `en`); `returnEmptyString: false` shows the English fallback at runtime. Translate on Weblate as before.

- **Page Width**: All pages share the width of the Administration page, like aa-ledger and aa-example: at least 640px, at most 1280px and centered (`.aa-react.container`). The Administration page uses the new class `aa-admin` instead of `container` for its button styles, its look is unchanged.

- **Tests**: The test base classes match the aa-example template, `pookx` replaces `pook`, and `test_contract_manager.py` runs through `update_corporation_contract` and the real ESI client with `pookx` instead of a rebuilt ESI response and patched `_identify_*` helpers. No change for users.

- **Modal Design**: Modals match the calculator view through Bootstrap overrides under `.modal-content.aa-react`, with cards, uppercase labels and a boxed title icon. They follow the Darkly and Flatly themes. The clipboard appraiser moved to `BaseModal`, `FenrirModal` is removed, and `CynoWaypointManager` moved from Tailwind to Bootstrap.

- **Calculator Layout**: Thin theme-coloured scrollbars on aa-fenrir pages. Collateral buttons and quick load presets wrap instead of scrolling or squeezing their text.

- **GitHub Workflows**: `autotester.yml` matches the aa-example template again (`actions-setup-redis` v1.60.0 instead of v1.58.0, no Python 3.10 in the matrix), and `tox.ini` no longer has its own `[testenv:react]` (the frontend tests run with `make react-test` and in the React CI job). `pypi.yml`, `release.yml` and `dependabot.yml` already matched.

- **Shared React Base**: The frontend now uses the npm package [`aa-geuthur-react`](https://github.com/Geuthur/aa-geuthur-react) 1.2.0 like the other AA apps (BaseTable stack, `BaseModal`, loaders, `BaseSectionHeader`, menu, `useMenu`, `useUserData`, `AuthBase`, `ErrorPage`, utils, `createApiClient`, `queryKeys`, styles, ESLint rule `import-headings`). The copies in `Components/Base/BaseTable`, `Components/Base/BaseModal`, `Components/Loader`, `Components/Sections`, `Menu`, `Utils` and `Styles/table.css` were removed. `Routing.tsx` wraps the app in `AaReactProvider` and `AuthBase` (with `fluidOnSmallScreens`, so the pages fit on phones narrower than 640px), `Main.tsx` loads the namespace `aa-geuthur-react` next to `translation`, and `Styles/index.css` imports `aa-geuthur-react/styles.css` first. `make react-copy-translations` also copies `aa-geuthur-react.json` of the package.

- **Frontend Structure**: `App.tsx` and `main.tsx` became `Routing.tsx` and `Main.tsx`, the app names live in `constants.ts`, the unit tests moved to `src/__tests__/` and run in jsdom (`setupTests.ts`).

- **Visible Differences**: The tables use the footer layout of the package (page size, status and paging side by side), the menu links keep their query parameters, the Administration menu entry is highlighted like in the other apps, and the page headers of the package are flat grey.

- **API `user/`**: The response follows the `UserData` contract of `aa-geuthur-react`: it now contains `corporation_id`, `corporation_name`, `alliance_id`, `alliance_name` and `is_admin` (the superuser flag, replacing `is_superuser`). `MenuLink` has the optional `badge` and `has_errors`. The additional fields `notification`, `quick_select_presets`, `has_manage_access`, `has_admin_access` and the calculator limits stay.

- **API `settings/`**: The user settings are served by `GET settings/` and `PUT settings/` (JSON, `403` without basic access). `PUT` changes only the sent fields `disable_notifications` and `quick_select_presets` (at most five presets).

- **Tables**: Migrated to `@tanstack/react-table` 9.

- **Modals and Forms**: Calculator, Route Admin and Administration modals now share `BaseModal` and `ConfirmDeleteModal`, and the route forms share `RouteForm`. They use Bootstrap instead of Tailwind and CSS modules.

- **Shared `BaseTable`**: Replaced the Fenrir-specific table with the shared `BaseTable` used in the other plugins (moved to `Components/Base/BaseTable`). The tables in *Route Admin* and *Contracts Queue* now use its default look. Formatting helpers moved to `Utils/format`.

- **Editable Origin & Destination Stations**:

  - Made *Origin Station / Structure Name* and *Destination Station / Structure Name* fully editable in both `CreateRouteModal` and `EditRouteModal`.

- **Consistent Danger Rating Styling**:

  - Standardized the `Cyno-Guarded` presentation in Route Admin cards to match the Calculator (Navigation icon with emerald green styling).

- **CSS Modularization**:

  - Extracted header action button styling (`Create New Route`, `Add System`) into `RouteAdminHeader.module.css`.

- **ESI Client**: The client now loads its spec from the bundled `aafenrir/openapi_2026-08-18.json` instead of fetching it at runtime. The ESI compatibility date moved from `2025-12-16` to `2026-08-18`. Added the `make update-compatibility-date` target.

- **Development**: Node 24 to Node 26 (CI and pre-commit), npm package updates (minor and patch, jsdom 31, jest-dom 8), and ESLint enforces the frontend import order (React, third party, `@/`, styles).

- i18next 27, react-i18next 18 and stylelint 18 (pre-commit hook with `--config-basedir`). A plural form left empty in a language (e.g. `_few` in pl, ru, uk) now shows that language's `_other` form instead of English.

### Removed

- Unused Django templates `aafenrir/base.html`, `aafenrir/navigation/navigation.html` and `aafenrir/navigation/administration.html`. No view rendered them, and the last one linked to the missing route `aafenrir:admin`.
- Unused `aafenrir/forms.py` (`UserSettingsForm`); nothing imported it.
- Unused `AccessQuerySet` and `AccessManager` (copied from Belt Radar); no model used them.
- **Python 3.10**: End of life. Removed from the CI matrix, the tox environments and the classifiers; `requires-python` is now `>=3.11`.
- **Tailwind**: Tailwind CSS (`tailwindcss`, `@tailwindcss/vite`) was removed from the frontend. The styles use Bootstrap utilities and CSS modules and look as before; the shared classes `fenrir-gradient`, `fenrir-border-500`, `fenrir-border-700` and `font-eve` moved to `Styles/index.css`.
- Endpoint `POST modify/user/settings/` (replaced by `PUT settings/`) and the field `is_superuser` of `user/` (replaced by `is_admin`).
- Own test helper module `testdata/utils.py` (`add_character_to_user` and others, identical to the ones in `aa-evesde-factory`); `aa-evesde-factory` provides it.
- Unused `BaseModal` component in `Components/Modals` (it was a copy of the table component).
- Removed the agent rules under `.agents/rules/`. The agent rules for this project now live in the Brain repository.

## [0.0.1] - 2024-08-xx

### Added

- Initial public release

<!-- Links -->

[0.0.1]: https://github.com/Geuthur/aa-fenrir/compare/v0.0.1...v0.0.1 "0.0.1"
[1.0.0]: https://github.com/Geuthur/aa-fenrir/compare/v0.0.1...v1.0.0 "v1.0.0"
[1.1.0]: https://github.com/Geuthur/aa-fenrir/compare/v1.0.0...v1.1.0 "v1.1.0"
[1.1.1]: https://github.com/Geuthur/aa-fenrir/compare/v1.1.0...v1.1.1 "v1.1.1"
[1.2.0]: https://github.com/Geuthur/aa-fenrir/compare/v1.1.1...v1.2.0 "v1.2.0"
[1.2.1]: https://github.com/Geuthur/aa-fenrir/compare/v1.2.0...v1.2.1 "v1.2.1"
[1.2.2]: https://github.com/Geuthur/aa-fenrir/compare/v1.2.1...v1.2.2 "v1.2.2"
[in development]: https://github.com/Geuthur/aa-fenrir/compare/v1.2.2...HEAD "In Development"

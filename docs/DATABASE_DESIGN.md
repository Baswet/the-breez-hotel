# Database design

Status, 2026-12-04: **no database is in use.** Website enquiries reach the hotel by WhatsApp or by email (`src/api/enquiry.php`), which needs no database and stores no guest details on the server.

A database becomes necessary only for the staff tools in the roadmap: an enquiry inbox staff can search and update, reservation records, and editing rooms, FAQs and photos without a developer. This document is the exact specification for that stage, so it can be created without further design work.

## What the owner creates in cPanel (one time)

The database user's password is chosen by the owner and never typed or seen by Claude.

1. cPanel → **Manage My Databases** → create database `breez` (cPanel shows it as `germaine_breez`).
2. Create user `breezapp` (shown as `germaine_breezapp`) with a generated password; keep it in a password manager.
3. Add the user to the database with **only** these privileges: SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX, REFERENCES. Not DROP, GRANT, FILE, SUPER or LOCK TABLES: the application never needs them, and migrations that remove tables are run by the owner through phpMyAdmin.
4. Create `/home2/germaine/breez-data/db.php` (outside the web root, permissions 600) in File Manager:

   ```php
   <?php return ['dsn' => 'mysql:host=localhost;dbname=germaine_breez;charset=utf8mb4', 'user' => 'germaine_breezapp', 'pass' => 'THE-PASSWORD'];
   ```

   Nothing from this file is committed to Git.

Engine: MySQL/MariaDB as provided by the host, InnoDB, `utf8mb4_unicode_ci`. All timestamps stored in UTC (`DATETIME`), shown in Africa/Nairobi.

## Tables

Only tables the first staff release needs. Rates, availability and inventory tables are deliberately absent until the hotel confirms room counts and booking rules (`docs/HOTEL_INFORMATION_TO_CONFIRM.md`); the system must not simulate availability.

| Table | Purpose | Key columns |
|---|---|---|
| `staff` | People who sign in | `id` PK, `email` UNIQUE, `name`, `password_hash` (PHP `password_hash`, Argon2id/bcrypt), `role` ENUM('admin','reservations','content'), `active` BOOL, `last_login_at`, `created_at`, `updated_at` |
| `login_attempts` | Throttling | `id` PK, `email_hash`, `ip_hash`, `attempted_at`, `succeeded` BOOL; index (`email_hash`,`attempted_at`), (`ip_hash`,`attempted_at`) |
| `enquiries` | Every website enquiry | `id` PK, `reference` UNIQUE (BRZ-YYMMDD-XXXX), `type` ENUM('booking','event','contact'), `status` ENUM('new','contacted','awaiting_guest','confirmed','declined','cancelled','closed') DEFAULT 'new', `guest_name`, `guest_phone`, `guest_email` NULL, `room_category_id` NULL FK, `arrive_on`/`leave_on` NULL DATE, `event_type` NULL, `event_on` NULL DATE, `party_size` NULL, `message` TEXT, `assigned_to` NULL FK staff, `created_at`, `updated_at`; index (`status`,`created_at`), (`type`,`created_at`) |
| `enquiry_notes` | Staff notes and status history | `id` PK, `enquiry_id` FK ON DELETE CASCADE, `staff_id` FK, `note` TEXT, `status_from`, `status_to`, `created_at` |
| `reservations` | A stay confirmed by staff | `id` PK, `enquiry_id` NULL FK, `room_category_id` FK, `guest_name`, `guest_phone`, `guest_email` NULL, `arrive_on`, `leave_on`, `guests`, `agreed_rate_kes` DECIMAL(10,2) NULL, `status` ENUM('confirmed','changed','cancelled','completed'), `handled_by` FK staff, `notes` TEXT, `created_at`, `updated_at`; CHECK `leave_on > arrive_on`; UNIQUE (`guest_phone`,`room_category_id`,`arrive_on`) to stop accidental double entry |
| `room_categories` | Rooms shown on the site | `id` PK, `slug` UNIQUE, `name`, `bed`, `sleeps`, `description`, `features` JSON, `rate_text` DEFAULT 'On request', `published` BOOL, `sort`, `updated_at` |
| `faqs` | Questions page | `id` PK, `topic`, `question`, `answer` TEXT, `published` BOOL, `sort`, `updated_at` |
| `activity_log` | Who changed what | `id` PK, `staff_id` NULL FK, `action`, `subject_type`, `subject_id`, `detail` JSON, `created_at`; index (`created_at`) |

Deletion policy: room categories are unpublished, never deleted, while a reservation refers to them (`ON DELETE RESTRICT`). Enquiries older than the retention period (proposed: 24 months, to be confirmed by the hotel) are deleted by a scheduled job, with their notes.

Migrations: numbered SQL files in `db/migrations/` (e.g. `001_init.sql`), applied in order and recorded in a `schema_migrations` table. Every migration is tested on a copy first; a cPanel backup (JetBackup) is taken before applying one to the live database.

## Permissions by role

| Action | admin | reservations | content |
|---|---|---|---|
| View and update enquiries, add notes | yes | yes | no |
| Create and edit reservations | yes | yes | no |
| Edit rooms, FAQs, photos | yes | no | yes |
| Manage staff accounts | yes | no | no |
| View activity log | yes | own actions | own actions |

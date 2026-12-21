# CareerOS

CareerOS is a personal Job Acquisition & Career Execution System built around six connected systems: **Market → Proof → Distribution → Relationships → Interviews → Conversion**.

It is designed to turn a 30/60/90-day software-career search strategy into a measurable daily operating system rather than a generic job tracker.

## Current build

The current repository contains a runnable browser-based CareerOS v1 with:

- Command Center dashboard
- Today / priority execution page
- Applications tracker
- Company intelligence tiers
- Networking CRM
- Interview pipeline and failure log
- Technical preparation tracker
- InsightOps recruiter-readiness tracker
- Weekly scorecard
- Funnel analytics and deterministic diagnostics
- 30/60/90 roadmap
- Unified activity feed
- Global search (`Ctrl/Cmd + K`)
- Quick-add flows
- Dark/light themes
- Responsive layout
- Supabase email/password authentication
- Cloud-backed workspace persistence through Supabase, with `localStorage` as the in-browser working cache
- Fictional demo data
- PostgreSQL migration schema

## Structure

```text
CareerOS/
├── index.html
├── README.md
├── serve.py
├── db/
│   └── schema.sql
└── src/
    ├── app.js
    ├── bootstrap.js
    ├── data.js
    ├── styles.css
    └── supabase.js
```

## Run locally

No package installation is required, but local use requires:

- Python 3.9 or later to run `serve.py` (the file-access guard uses `Path.is_relative_to`, introduced in Python 3.9), or another static web server
- Internet access so the browser can load the Supabase JavaScript client from jsDelivr
- Network access to the Supabase project configured in `src/supabase.js` for authentication and workspace sync

```bash
python serve.py
```

Then open:

```text
http://localhost:8765
```

Serve CareerOS over HTTP rather than opening `index.html` directly from the filesystem. The app boots through the ES module in `src/bootstrap.js`, and using a local web server avoids browser restrictions around module loading and authentication flows on `file://` pages.

Use `python serve.py` for local development: its handler disables directory listings and blocks direct requests for hidden paths such as `.git/`. A generic static server (including `python -m http.server`) does **not** provide these protections and may serve repository metadata or local files if their paths are known. If you choose another server, configure equivalent file-access restrictions and bind it to `127.0.0.1` so other devices cannot connect. The development server is not intended for production hosting.

### Run regression tests

From the repository root, run the local server regression suite:

```bash
python -m unittest test_serve -v
```

The tests use Python's standard library and temporary directories, without starting a listening server or contacting Supabase. Symlink tests are skipped on systems where symbolic links cannot be created.

### Supabase database setup

Before signing in for the first time, apply `db/schema.sql` to the Supabase project used by `src/supabase.js` (for example, through the Supabase SQL Editor). The schema creates the `workspace_state` table used by the browser client and enables Row Level Security policies so authenticated users can access only their own workspace row.

The other relational tables in `db/schema.sql` are scaffolding for a future production version, not the current browser persistence model. They do not yet define row-level security policies. Before exposing those tables through Supabase's Data API or storing real user data in them, restrict API grants and implement and test per-user access policies. The `workspace_state` policies do not protect other tables.

## Persistence

CareerOS authenticates users with Supabase and stores each signed-in user's workspace in the `workspace_state` table. The browser still uses the `careeros-state-v1` localStorage key as its working cache, and changes are mirrored back to Supabase for cross-device persistence.

### Sync limitations and troubleshooting

Workspace edits are saved to browser `localStorage` immediately, then sent to Supabase asynchronously. The current implementation skips cloud writes while another write is in progress, so rapid consecutive edits may remain only in the local cache until a later edit triggers another sync. It does not queue skipped writes or retry failed writes, and it logs sync failures to the browser developer console rather than showing an in-app warning. Avoid closing the tab immediately after important edits, and verify changes on another device before relying on them as backed up. If sync appears broken, check the browser console and confirm that the Supabase project is reachable and `db/schema.sql` has been applied.

The app loads the remote workspace when signing in, which replaces the browser's cached workspace. Simultaneous edits from multiple devices are not merged; the latest successful whole-workspace write can overwrite another device's changes. For now, edit from one device at a time when possible.

### Supabase client security

The publishable Supabase key used by the browser client is intentionally public-facing and should be treated as non-secret. Access control must be enforced with Supabase Row Level Security (RLS) policies. Never place a `service_role` key or other privileged credential in browser code or commit it to the repository.

For a fuller production version, likely next steps include:

1. Next.js / TypeScript application shell
2. Server-side validated CRUD
3. Stronger error handling and sync conflict handling
4. Deployment on Vercel
5. Expanded relational data modeling beyond the current workspace-state document

## Demo data

The included jobs, companies, people, and interview activity are fictional demonstration data. They are not presented as real personal history.

## Product model

CareerOS connects four weekly outputs:

- **Proof** — engineering work shipped
- **Reach** — relevant opportunities entered into the market
- **Relationships** — professional contacts, conversations and referrals
- **Readiness** — interview and technical preparation

Applications feed funnel analytics, contacts feed relationship metrics, project milestones update Proof, and interview stages drive conversion diagnostics.

## Production roadmap

The next major version can build on the existing Supabase authentication and cloud persistence by moving more application logic and validation server-side while keeping the same domain model and workflows. Later extensions can include job-description parsing, resume matching, calendar integrations, email workflows and LLM-assisted interview/job-search analysis.

# UX simplification plan

Goal: a mosque admin can set up and run the site without knowing Wagtail. Two public pages (`/`, `/prayer-times/`), one guided admin.

Each feature is implemented by one subagent, then reviewed by a second one. Findings are fixed before commit and push to master.

| # | Feature | Done when |
|---|---------|-----------|
| 1 | **Guided admin ("Mosque Setup")**: replace the default Wagtail dashboard with a setup checklist/landing page; group the settings menu into one "Mosque Setup" menu with plain names and descriptions; tidy tab order and help text across Mosque, Prayer Times Screen, Iqama, Jumu'ah, Home Page, Layout | Admin opens on the setup page; every setting reachable in 2 clicks; no Wagtail page-tree concepts visible |
| 2 | **Home page**: review and polish `/` (navbar, footer, sidebar, responsive, themed by admin colours); prayer-widget block = simple grid of 5 cards (athan + iqama) | Looks good at desktop and phone width; widget shows real times |
| 3 | **Defaults and first run**: sensible default colours, seeded home page content, `init_site` seeds everything so a fresh container looks complete | Fresh Docker container renders a good-looking home and prayer screen with no admin edits |
| 4 | **Remove legacy page models** (`PrayerTimesPage`, `GeneralPage`, old prayer inline, unused templates/panels/hooks) with a safe migration | No legacy models in code; existing DB migrates; tests pass |
| 5 | **Verify the earlier requirement list** (`prompt.md`): countdown label switch (athan/iqama), 12/24 toggle, image upload form (file + required expiry only, title = filename), date-range iqama + CSV import, ticker hides when empty, mobile themes 5 and 6 | Each item has a test or a documented browser check |
| 6 | **Final pass**: README, full Docker end-to-end test, deploy playbook check | All green, pushed |

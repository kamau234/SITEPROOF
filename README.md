# SiteProof

A mobile-first field operations and service assurance product for cleaning and facilities contractors.

## Prototype

This repository currently contains a responsive, installable browser prototype of the manager operations console. It includes overview metrics, site coverage, schedules, attendance review, task and inspection lists, issue management, report previews, workspace settings, and local demo record creation. Use the left navigation to explore the sections. The sample data and changes are stored in the browser's local storage; use **Settings & Audit → Reset demo data** to restore the seed data.

Open `index.html` directly for the core interface, or serve this directory over HTTP/HTTPS to enable the service worker and install prompt. No build step or external dependencies are required.

## Important prototype limitations

This is a front-end demonstration, not a production multi-tenant system. There is no backend, authentication, server-side authorisation, persistent shared database, real QR attendance, evidence upload, offline write queue, PDF generation, or audit service. Do not enter real employee, client, location, or other sensitive information. Browser-local storage is not a security boundary. The service worker caches the app shell only; it does not claim that operational data has synced.

## Suggested next implementation phase

Build the Django/PostgreSQL foundation described in the product blueprint: authenticated organisations and memberships, server-enforced tenant/site permissions, append-oriented audit and attendance records, then vertical workflows for scheduling, attendance, task evidence, inspection, issue resolution, and verified report generation. Add tests for organisation isolation, role boundaries, idempotency, and report filtering before connecting real customer data.

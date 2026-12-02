# Architecture decisions
- React + TypeScript + Vite: presentation and browser interactions.
- FastAPI: API, validation, authentication and authorisation.
- PostgreSQL: persistent records.
- SQLAlchemy 2: database access; Alembic: schema migrations.
- Engineering domains remain independent and deterministic.
- AI may explain validated outputs but must not replace calculation engines.

## Domain packages
Drilling, reservoir, production, cementing, petrophysics and general calculators.

## Required calculation contract
Typed inputs; unit validation; documented equations and assumptions; typed outputs;
intermediate steps; warnings; calculation-engine version; reference cases and boundary tests.

## Production hardening still required
HTTPS, secure token lifecycle, rate limiting, email verification, password reset,
role-based access control, audit logs, secret rotation, backups, monitoring and security review.

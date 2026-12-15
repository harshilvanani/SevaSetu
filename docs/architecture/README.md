# SevaSetu + SevaConnect — architecture pack for IT review

| File | What it is |
|---|---|
| `SevaSetu-architecture.drawio` | Editable diagrams (open at app.diagrams.net or in draw.io Desktop). 8 pages: AWS system, roles & access, 5 workflows, database ERD |
| `SevaSetu-IT-review.pptx` | 21-slide deck for the IT meeting, using the same diagrams |
| `previews/` | PNG/SVG image of each draw.io page |
| `tools/` | Scripts that regenerate everything (`diagrams.py` → `render.js` → `deck.js`) |

## Decisions this design assumes

- **One system.** SevaSetu is the base (working app, rules enforced in the database). SevaConnect's screens become the **Network console**, and its data ideas become new tables.
- **Organization structure:** national → province → region → centre (`geo_units`). Art of Living centres are organizations of kind `centre`. Outside organizations (kind `partner`) apply and are approved by an admin.
- **People:** a person type of `volunteer` or `teacher`. Organizer, coordinator (scoped to a geo unit) and platform admin are roles on top of that.
- **Past seva records** are imported from CSV into `seva_history` and linked to a person by email.
- **Donations are out of scope.** `org_payments`, `donation_campaigns`, `donations` and the Stripe functions are removed.
- **Hosting:** the organization's AWS account, region `ca-central-1`. The recommended option (A) runs the same open-source auth service and PostgREST on ECS Fargate in front of Amazon RDS for PostgreSQL. Because the API is unchanged, the apps need almost no code changes.
- **No single sign-on** for now.

## Open questions

1. Which hosting option does IT choose: A (open-source containers) or B (Cognito + API Gateway)?
2. Which AWS accounts and environments, and who runs day-to-day operations?
3. Which domains for the site and API, and which sender domain for email?
4. Retention rules for past seva records and LinkedIn data (PIPEDA / Québec Law 25)?
5. Will the Apple and Google developer accounts be in the organization's name?
6. Where do past seva records live today, and in what format?

## Regenerate

```bash
python3 docs/architecture/tools/diagrams.py   # .drawio + SVG previews
node docs/architecture/tools/render.js        # SVG → PNG (uses Playwright)
NODE_PATH=<dir with pptxgenjs> node docs/architecture/tools/deck.js
```

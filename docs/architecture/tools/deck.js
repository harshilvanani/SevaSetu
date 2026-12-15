// Builds docs/architecture/SevaSetu-IT-review.pptx from the diagram previews.
// Needs pptxgenjs (npm i pptxgenjs) and the previews: run diagrams.py and render.js first.
const path = require('path');
const pptxgen = require('pptxgenjs');

const ROOT = path.join(__dirname, '..');
const IMG = (f) => path.join(ROOT, 'previews', f);
const OUT = path.join(ROOT, 'SevaSetu-IT-review.pptx');
const APPLY_THEME = process.env.APPLY_THEME; // path to the pptx skill's apply_theme.js (optional)

const THEME = {
  name: 'SevaSetu Review',
  headFontFace: 'Cambria',
  bodyFontFace: 'Calibri',
  colors: {
    dk1: '1A1A1A', lt1: 'FFFFFF', dk2: '1F2A44', lt2: 'F3F5F9',
    accent1: 'D9731F', accent2: '2E7D6B', accent3: '5B7DB1', accent4: 'B8860B', accent5: '8E5A9B', accent6: '9AA3B5',
    hlink: '2E7D6B', folHlink: '5B7DB1',
  },
};

const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE'; // 13.33 x 7.5
pres.title = 'SevaSetu + SevaConnect: workflow, database and AWS plan';
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;
const W = 13.333;

// ---- Layouts --------------------------------------------------------------------------------
pres.defineSlideMaster({
  title: 'TITLE_DARK',
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: 'title', type: 'title', x: 0.8, y: 2.2, w: 11.7, h: 1.6, fontSize: 40, bold: true, color: C.background1, valign: 'bottom' }, text: '' } },
    { placeholder: { options: { name: 'body', type: 'body', x: 0.8, y: 3.95, w: 11.7, h: 1.2, fontSize: 18, color: 'DDE3EE', valign: 'top' }, text: '' } },
  ],
});
pres.defineSlideMaster({
  title: 'SECTION',
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: 'title', type: 'title', x: 0.8, y: 2.8, w: 11.7, h: 1.2, fontSize: 36, bold: true, color: C.background1 }, text: '' } },
    { placeholder: { options: { name: 'body', type: 'body', x: 0.8, y: 4.0, w: 11.7, h: 0.8, fontSize: 18, color: 'DDE3EE' }, text: '' } },
  ],
  slideNumber: { x: 12.3, y: 6.95, w: 0.6, h: 0.35, fontSize: 10, color: 'DDE3EE' },
});
pres.defineSlideMaster({
  title: 'CONTENT',
  background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: 'title', type: 'title', x: 0.5, y: 0.3, w: 12.3, h: 0.75, fontSize: 30, bold: true, color: C.text2, valign: 'middle' }, text: '' } },
    { text: { text: 'SevaSetu + SevaConnect · IT review', options: { x: 0.5, y: 7.0, w: 6, h: 0.3, fontSize: 10, color: '6B7280' } } },
  ],
  slideNumber: { x: 12.3, y: 7.0, w: 0.6, h: 0.3, fontSize: 10, color: '6B7280' },
});

let sec = '';
function section(title) { sec = title; pres.addSection({ title }); }
function content(title) {
  const s = pres.addSlide({ masterName: 'CONTENT', sectionTitle: sec });
  s.addText(title, { placeholder: 'title' });
  return s;
}
function text(s, t, o) { s.addText(t, { isTextBox: true, fontSize: 14, color: C.text1, valign: 'top', ...o }); }
function figure(s, file, pxW, pxH, box, name) {
  const [bx, by, bw, bh] = box;
  const r = Math.min(bw / pxW, bh / pxH);
  const w = pxW * r, h = pxH * r;
  s.addImage({ path: IMG(file), x: bx + (bw - w) / 2, y: by + (bh - h) / 2, w, h, altText: name, objectName: name });
}
function card(s, x, y, w, h, fill) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: fill }, line: { color: fill } });
}
function numDot(s, n, x, y, color) {
  s.addShape(pres.shapes.OVAL, { x, y, w: 0.5, h: 0.5, fill: { color }, line: { color } });
  s.addText(String(n), { isTextBox: true, x, y, w: 0.5, h: 0.5, align: 'center', valign: 'middle', fontSize: 16, bold: true, color: C.background1, margin: 0 });
}

// ---- 1. Title --------------------------------------------------------------------------------
section('Overview');
{
  const s = pres.addSlide({ masterName: 'TITLE_DARK', sectionTitle: sec });
  s.addText('SevaSetu + SevaConnect: one platform for seva', { placeholder: 'title' });
  s.addText('Workflows, database design and AWS hosting plan for IT review', { placeholder: 'body' });
  s.addNotes('Purpose: agree the target design so we can start building on the organization\'s AWS. Ask for decisions on the last slide.');
}

// ---- 2. Summary -------------------------------------------------------------------------------
{
  const s = content('The proposal in one slide');
  const items = [
    ['One system, not two', 'SevaSetu is the working base (real logins, rules in the database). SevaConnect\'s screens become its Network console.'],
    ['One database, one login', 'PostgreSQL with 27 tables: 19 from SevaSetu, 8 new ones carrying SevaConnect\'s ideas (geo hierarchy, teams, past seva …).'],
    ['Runs in the organization\'s AWS', 'Region ca-central-1 (Canada). Managed database, containers, Lambda, S3, SES. No Supabase cloud.'],
    ['Every platform from one codebase', 'iOS, Android, web app and Network console are built from the same Expo / React Native code.'],
  ];
  items.forEach(([h, b], i) => {
    const y = 1.35 + i * 1.35;
    numDot(s, i + 1, 0.6, y + 0.1, i % 2 ? C.accent2 : C.accent1);
    text(s, h, { x: 1.35, y, w: 11.2, h: 0.45, fontSize: 20, bold: true, color: C.text2, margin: 0 });
    text(s, b, { x: 1.35, y: y + 0.48, w: 11.2, h: 0.7, fontSize: 15, color: '374151', margin: 0 });
  });
  s.addNotes('Donations are out of scope, so the Stripe parts of SevaSetu are removed.');
}

// ---- 3. Two projects ---------------------------------------------------------------------------
{
  const s = content('What each project brings');
  const cols = [
    [C.accent3, 'SevaSetu', 'Working app — iOS, Android, web', [
      'Sign up with email, Google, Apple',
      'Discover and join seva; no overbooking',
      'Progress reports, organizer verification',
      'Verified hours and My Seva history',
      'Organizations with admin approval',
      'Private events, invitations, templates',
      'Push reminders, English / Hindi / French',
      'Admin console, audit log, demo mode']],
    [C.accent2, 'SevaConnect', 'Presentation prototype — web, sample data', [
      'Network dashboard and Volunteer 360',
      'Geo regions: province → region → centre',
      'Teachers vs volunteers (person type)',
      'Languages, LinkedIn with consent',
      '12 standard seva categories',
      'Teams per event with a lead',
      'Explainable match score',
      'Impact, data health and alerts']],
  ];
  cols.forEach(([color, name, sub, bullets], i) => {
    const x = 0.5 + i * 6.25;
    card(s, x, 1.3, 6.0, 5.4, C.background2);
    s.addShape(pres.shapes.OVAL, { x: x + 0.3, y: 1.55, w: 0.42, h: 0.42, fill: { color }, line: { color } });
    text(s, name, { x: x + 0.85, y: 1.45, w: 4.9, h: 0.5, fontSize: 22, bold: true, color: C.text2, margin: 0, valign: 'middle' });
    text(s, sub, { x: x + 0.85, y: 1.95, w: 4.9, h: 0.4, fontSize: 13, italic: true, color: '4B5563', margin: 0 });
    s.addText(bullets.map((b, j) => ({ text: b, options: { bullet: true, breakLine: j < bullets.length - 1 } })),
      { isTextBox: true, x: x + 0.3, y: 2.5, w: 5.5, h: 4.0, fontSize: 15, color: C.text1, paraSpaceAfter: 6, valign: 'top' });
  });
  s.addNotes('SevaConnect opens with no login and keeps edits in the browser only; its value is the coordinator view and the data model ideas.');
}

// ---- 4. Merge map ------------------------------------------------------------------------------
{
  const s = content('How the two are merged');
  const H = (t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text2 } } });
  const rows = [
    [H('Area'), H('Keep from SevaSetu'), H('Add from SevaConnect')],
    ['Profiles', 'skills, courses, availability, city', 'person type, languages, LinkedIn + consent, member code'],
    ['Places', 'city and map location', 'national → province → region → centre hierarchy'],
    ['Organizations', 'owner/organizer roles, admin approval', 'kind = centre or partner, linked to a geo unit'],
    ['Events & tasks', 'quantity/role tasks, capacity lock, private events', 'event type, seva categories, recurring, teams with a lead'],
    ['Hours', 'verified hours from reports', 'past seva records imported from old sources'],
    ['Oversight', 'admin console, audit log', 'Network console: dashboard, regions, impact, alerts'],
    ['Access', 'Row Level Security on every table', 'coordinator scopes by geo unit'],
  ];
  s.addTable(rows, { x: 0.5, y: 1.3, w: 12.3, colW: [2.2, 4.7, 5.4], fontSize: 14, color: C.text1,
    border: { type: 'solid', pt: 0.75, color: 'D1D5DB' }, rowH: 0.62, valign: 'middle', fill: { color: C.background1 } });
}

// ---- 5. Roles ------------------------------------------------------------------------------------
section('People and workflows');
{
  const s = pres.addSlide({ masterName: 'SECTION', sectionTitle: sec });
  s.addText('People and workflows', { placeholder: 'title' });
  s.addText('Who uses the system and how work moves through it', { placeholder: 'body' });
}
{
  const s = content('Who can do what');
  figure(s, '02-roles.png', 2600, 2052, [0.3, 1.05, 8.3, 5.95], 'Roles and access matrix');
  card(s, 8.7, 1.3, 4.15, 5.4, C.background2);
  text(s, [
    { text: 'One person, several hats', options: { bold: true, fontSize: 17, color: C.text2, breakLine: true } },
    { text: 'Everyone has a person type: volunteer or teacher.', options: { breakLine: true } },
    { text: ' ', options: { breakLine: true, fontSize: 6 } },
    { text: 'On top of that they can be an organizer in an organization, a coordinator for a geo area, or a platform admin.', options: { breakLine: true } },
    { text: ' ', options: { breakLine: true, fontSize: 6 } },
    { text: 'The database enforces these limits (Row Level Security), so the apps cannot show more than a person may see.' },
  ], { x: 8.95, y: 1.5, w: 3.7, h: 5.0, fontSize: 15 });
}
const flows = [
  ['Workflow 1 · Volunteer: sign up → join → verified hours', '03-wf_vol.png', 4600, 1520, 'Capacity is checked with a row lock, so two people can never take the last place. Organizers verify reports; hours count only after review.'],
  ['Workflow 2 · Organizations and centres', '04-wf_org.png', 4000, 1520, 'Art of Living centres are created by an admin inside the geo hierarchy. Outside organizations apply and wait for approval.'],
  ['Workflow 3 · Organizer / teacher: run an event', '05-wf_evt.png', 4300, 1520, 'Teams group an event\'s tasks under a lead. When a team is short, an alert prompts the organizer to find matched volunteers.'],
  ['Workflow 4 · Coordinator: watch the network', '06-wf_coord.png', 3300, 1240, 'These are SevaConnect\'s screens, now on live data and limited to the coordinator\'s own province, region or centre.'],
  ['Workflow 5 · Bringing in past seva records', '07-wf_imp.png', 4000, 1520, 'A one-time CSV import per centre. Records attach to a person by email, now or when they sign up later.'],
];
for (const [t, f, w, h, note] of flows) {
  const s = content(t);
  figure(s, f, w, h, [0.4, 1.2, 12.5, 4.75], t);
  text(s, note, { x: 0.6, y: 6.1, w: 12.1, h: 0.7, fontSize: 15, color: '374151' });
  s.addNotes('Full-size, editable version: SevaSetu-architecture.drawio, page "' + f.slice(3, -4) + '". Green steps are new, blue steps exist today.');
}

// ---- Database --------------------------------------------------------------------------------------
section('Database');
{
  const s = pres.addSlide({ masterName: 'SECTION', sectionTitle: sec });
  s.addText('Database', { placeholder: 'title' });
  s.addText('One PostgreSQL database: 27 tables in 6 areas', { placeholder: 'body' });
}
{
  const s = content('Six areas, 27 tables');
  const groups = [
    ['People & profiles', '4', 'users, profiles, availability, push tokens', C.accent3],
    ['Categories & past seva', '4', 'seva categories, preferences, seva history, import batches', C.accent2],
    ['Geography & organizations', '4', 'geo units, coordinator scopes, organizations, members', C.accent2],
    ['Events', '4', 'events, event categories, private details, access', C.accent3],
    ['Templates, teams & tasks', '4', 'templates, template tasks, teams, seva tasks', C.accent3],
    ['Volunteering, hours & platform', '7', 'invitations, assignments, reports, hours, notifications, audit, demo', C.accent3],
  ];
  groups.forEach(([h, n, b, color], i) => {
    const x = 0.5 + (i % 3) * 4.15, y = 1.3 + Math.floor(i / 3) * 2.15;
    card(s, x, y, 3.95, 1.95, C.background2);
    text(s, n, { x: x + 0.25, y: y + 0.2, w: 1.0, h: 0.8, fontSize: 40, bold: true, color, margin: 0, fontFace: THEME.headFontFace });
    text(s, h, { x: x + 1.2, y: y + 0.25, w: 2.6, h: 0.75, fontSize: 16, bold: true, color: C.text2, margin: 0, valign: 'middle' });
    text(s, b, { x: x + 0.25, y: y + 1.05, w: 3.5, h: 0.8, fontSize: 13, color: '374151', margin: 0 });
  });
  card(s, 0.5, 5.65, 12.3, 1.1, 'E8F3EF');
  text(s, [
    { text: '8 new tables', options: { bold: true, color: C.accent2 } },
    { text: ' carry SevaConnect\'s ideas: seva_categories, profile_seva_preferences, seva_history, import_batches, geo_units, coordinator_scopes, event_categories, teams. Donation tables (3) are removed. Dashboards read from views, so no data is stored twice.' },
  ], { x: 0.75, y: 5.75, w: 11.8, h: 0.9, fontSize: 14, valign: 'middle' });
}
{
  const s = content('Entity-relationship diagram');
  figure(s, '08-erd.png', 4420, 2360, [0.4, 1.1, 12.5, 5.8], 'Combined entity-relationship diagram');
  s.addNotes('Editable in draw.io, page "8. Database (ERD)". Green rows marked + are new columns; amber marked ~ are changed.');
}

// ---- AWS ------------------------------------------------------------------------------------------
section('Hosting on AWS');
{
  const s = pres.addSlide({ masterName: 'SECTION', sectionTitle: sec });
  s.addText('Hosting on AWS', { placeholder: 'title' });
  s.addText('Everything in the organization\'s account, region ca-central-1', { placeholder: 'body' });
}
{
  const s = content('System on AWS');
  figure(s, '01-aws.png', 3400, 2120, [0.4, 1.1, 12.5, 5.8], 'AWS architecture');
}
{
  const s = content('What changes when we leave Supabase');
  const H = (t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text2 } } });
  const rows = [
    [H('Today (Supabase)'), H('On AWS'), H('Effort')],
    ['PostgreSQL database, RLS, functions', 'Amazon RDS for PostgreSQL, Multi-AZ — same SQL migrations', 'Low'],
    ['Supabase Auth', 'Same open-source auth service, in a container on ECS Fargate', 'Low'],
    ['Supabase REST API (PostgREST)', 'Same open-source PostgREST, on ECS Fargate', 'Low'],
    ['Edge Function send-push', 'AWS Lambda', 'Low'],
    ['pg_cron + pg_net (reminders)', 'EventBridge Scheduler → Lambda', 'Medium'],
    ['Built-in email', 'Amazon SES with the organization\'s domain', 'Low'],
    ['Stripe functions (donations)', 'Removed — out of scope', '—'],
  ];
  s.addTable(rows, { x: 0.5, y: 1.3, w: 12.3, colW: [4.2, 6.6, 1.5], fontSize: 14, color: C.text1,
    border: { type: 'solid', pt: 0.75, color: 'D1D5DB' }, rowH: 0.6, valign: 'middle' });
  text(s, 'Because the API stays the same, the mobile and web apps only need new server addresses.',
    { x: 0.5, y: 6.35, w: 12.3, h: 0.5, fontSize: 15, italic: true, color: C.accent2 });
}
{
  const s = content('Two ways to run it — we recommend A');
  const opts = [
    [C.accent2, 'A · Open-source services on AWS (recommended)', [
      'Auth and data API run as containers (ECS Fargate)',
      'Database rules stay where they are (RLS, functions)',
      'Almost no app code changes; fastest path',
      'IT patches two container images']],
    [C.accent6, 'B · All-native AWS (Cognito + API Gateway + Lambda)', [
      'Fully managed AWS services only',
      'Login moves to Amazon Cognito',
      'Every data call is rewritten as an API',
      'Several months of extra work and testing']],
  ];
  opts.forEach(([color, h, b], i) => {
    const x = 0.5 + i * 6.25;
    card(s, x, 1.3, 6.0, 4.6, C.background2);
    s.addShape(pres.shapes.OVAL, { x: x + 0.3, y: 1.55, w: 0.42, h: 0.42, fill: { color }, line: { color } });
    text(s, h, { x: x + 0.85, y: 1.45, w: 5.0, h: 0.8, fontSize: 18, bold: true, color: C.text2, margin: 0, valign: 'middle' });
    s.addText(b.map((t, j) => ({ text: t, options: { bullet: true, breakLine: j < b.length - 1 } })),
      { isTextBox: true, x: x + 0.3, y: 2.5, w: 5.5, h: 3.2, fontSize: 16, color: C.text1, paraSpaceAfter: 8, valign: 'top' });
  });
  text(s, 'Either way the database design, workflows and apps are the same. The choice is how the login and API layer are run.',
    { x: 0.5, y: 6.15, w: 12.3, h: 0.6, fontSize: 15, color: '374151' });
}
{
  const s = content('Security and privacy');
  const items = [
    ['Data stays in Canada', 'All storage and backups in ca-central-1. Helps with PIPEDA and Québec Law 25.'],
    ['Least access by design', 'Row Level Security on every table; coordinators see only their geo area.'],
    ['Encrypted everywhere', 'TLS in transit; RDS, S3 and backups encrypted with KMS keys.'],
    ['Consent recorded', 'LinkedIn used for matching only with consent, stored with a timestamp.'],
    ['Full audit trail', 'Admin actions and report reviews keep who, when and why; CloudTrail for AWS.'],
    ['Recoverable', 'Daily backups, 35-day point-in-time restore, Multi-AZ failover.'],
  ];
  items.forEach(([h, b], i) => {
    const x = 0.5 + (i % 2) * 6.25, y = 1.3 + Math.floor(i / 2) * 1.8;
    card(s, x, y, 6.0, 1.6, C.background2);
    numDot(s, i + 1, x + 0.25, y + 0.25, C.accent2);
    text(s, h, { x: x + 0.95, y: y + 0.2, w: 4.85, h: 0.45, fontSize: 17, bold: true, color: C.text2, margin: 0 });
    text(s, b, { x: x + 0.95, y: y + 0.7, w: 4.85, h: 0.8, fontSize: 14, color: '374151', margin: 0 });
  });
}

// ---- Plan -------------------------------------------------------------------------------------------
section('Plan and decisions');
{
  const s = content('Delivery plan (estimate)');
  const phases = [
    ['0', 'AWS foundation', '~2 weeks', 'Accounts, VPC, RDS, ECS, CI/CD, domain, SES'],
    ['1', 'Move SevaSetu', '~3–4 weeks', 'Run today\'s app on AWS, remove donations, test with one centre'],
    ['2', 'SevaConnect model', '~4–6 weeks', 'Geo hierarchy, person type, categories, teams, scopes, Network console'],
    ['3', 'Past seva + pilot', '~2–3 weeks', 'CSV import, data health, pilot with one region'],
    ['4', 'Launch', 'ongoing', 'App Store / Play release, training, monitoring'],
  ];
  const y0 = 2.0, w = 2.35, gap = 0.14;
  s.addShape(pres.shapes.LINE, { x: 0.8, y: y0 + 0.25, w: 11.6, h: 0, line: { color: '9AA3B5', width: 2 } });
  phases.forEach(([n, h, d, b], i) => {
    const x = 0.5 + i * (w + gap);
    numDot(s, n, x + 0.1, y0, i === 4 ? C.accent1 : C.accent2);
    text(s, h, { x, y: y0 + 0.75, w, h: 0.5, fontSize: 17, bold: true, color: C.text2, margin: 0 });
    text(s, d, { x, y: y0 + 1.25, w, h: 0.4, fontSize: 14, italic: true, color: C.accent1, margin: 0 });
    text(s, b, { x, y: y0 + 1.7, w: w - 0.1, h: 1.6, fontSize: 14, color: '374151', margin: 0 });
  });
  card(s, 0.5, 5.6, 12.3, 1.1, C.background2);
  text(s, 'Durations assume one developer, with IT providing AWS access and reviews. Phases 0–1 can start as soon as the hosting option is agreed.',
    { x: 0.75, y: 5.7, w: 11.8, h: 0.9, fontSize: 15, valign: 'middle' });
}
{
  const s = content('Decisions needed from IT');
  const qs = [
    'Hosting option A (open-source auth + API containers) or B (Cognito + API Gateway)?',
    'AWS accounts and environments (dev / staging / prod), and who runs day-to-day operations?',
    'Domain names for the website and API, and the sender domain for email (SES)?',
    'Privacy review: retention rules for past seva records and LinkedIn data?',
    'Apple and Google developer accounts in the organization\'s name?',
    'Where past seva records live today, and who can export them?',
  ];
  qs.forEach((q, i) => {
    const y = 1.3 + i * 0.9;
    numDot(s, i + 1, 0.6, y + 0.05, C.accent1);
    text(s, q, { x: 1.35, y, w: 11.4, h: 0.6, fontSize: 17, color: C.text1, margin: 0, valign: 'middle' });
  });
}

(async () => {
  await pres.writeFile({ fileName: OUT });
  if (APPLY_THEME) await require(APPLY_THEME).applyTheme(OUT, THEME);
  console.log('wrote', OUT);
})();

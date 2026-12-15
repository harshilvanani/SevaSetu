"""Builds docs/architecture/SevaSetu-architecture.drawio and an SVG preview per page.

One model feeds both outputs, so the draw.io file and the slide images always match.
Run:  python3 docs/architecture/tools/diagrams.py
"""
from __future__ import annotations

import html
import os
from dataclasses import dataclass, field

OUT_DIR = os.path.join(os.path.dirname(__file__), "..")
FONT = "Helvetica"

# Palette: blue = exists in SevaSetu today, green = new (from SevaConnect), amber = changed, grey = platform/other.
C = {
    "blue": ("#DAE8FC", "#6C8EBF"),
    "green": ("#D5E8D4", "#82B366"),
    "amber": ("#FFF2CC", "#D6B656"),
    "grey": ("#F5F5F5", "#666666"),
    "purple": ("#E1D5E7", "#9673A6"),
    "red": ("#F8CECC", "#B85450"),
    "white": ("#FFFFFF", "#999999"),
    "aws": ("#FFFFFF", "#ED7100"),
    "navy": ("#1B2A4A", "#1B2A4A"),
}


@dataclass
class Node:
    id: str
    label: str
    x: float
    y: float
    w: float
    h: float
    kind: str = "box"  # box | round | ellipse | rhombus | group | text | table | cyl
    color: str = "blue"
    rows: list = field(default_factory=list)  # for tables: (text, flag) flag in {"", "new", "chg"}
    font: int = 12
    bold: bool = False
    dashed: bool = False
    align: str = "center"


@dataclass
class Edge:
    src: str
    dst: str
    label: str = ""
    dashed: bool = False
    exit: str = ""  # optional "bottom"/"top"/"right"/"left" hint


@dataclass
class Page:
    name: str
    slug: str
    width: int
    height: int
    nodes: list = field(default_factory=list)
    edges: list = field(default_factory=list)

    def add(self, *ns):
        self.nodes.extend(ns)
        return ns[0] if len(ns) == 1 else ns

    def link(self, src, dst, label="", dashed=False, exit=""):
        self.edges.append(Edge(src, dst, label, dashed, exit))

    def get(self, nid):
        for n in self.nodes:
            if n.id == nid:
                return n
        raise KeyError(nid)


# --------------------------------------------------------------------------------------------
# Page builders
# --------------------------------------------------------------------------------------------

def title(p: Page, text: str, sub: str = ""):
    p.add(Node(f"{p.slug}_title", text, 30, 16, p.width - 60, 30, "text", "white", font=22, bold=True, align="left"))
    if sub:
        p.add(Node(f"{p.slug}_sub", sub, 30, 46, p.width - 60, 22, "text", "white", font=13, align="left"))


def legend(p: Page, x, y, items):
    for i, (color, text) in enumerate(items):
        p.add(Node(f"{p.slug}_lg{i}", "", x, y + i * 24, 18, 16, "box", color))
        p.add(Node(f"{p.slug}_lgt{i}", text, x + 24, y - 3 + i * 24, 260, 22, "text", "white", font=11, align="left"))


def page_architecture() -> Page:
    p = Page("1. System on AWS", "aws", 1700, 1060)
    title(p, "SevaSetu (merged with SevaConnect) — system on AWS",
          "One codebase → iOS, Android, web app and Network console. One database. All data in AWS Canada (ca-central-1).")

    # Users
    p.add(Node("g_users", "People", 20, 90, 230, 520, "group", "grey"))
    users = [("u_vol", "Volunteers & teachers"), ("u_org", "Organizers\n(centres & partner orgs)"),
             ("u_coord", "Coordinators\n(national / province /\nregion / centre)"), ("u_admin", "Platform admins")]
    for i, (nid, lab) in enumerate(users):
        p.add(Node(nid, lab, 45, 130 + i * 115, 180, 80, "ellipse", "white"))

    # Clients
    p.add(Node("g_clients", "Apps (one codebase)", 280, 90, 230, 520, "group", "grey"))
    p.add(Node("c_mobile", "Mobile app\niOS + Android\n(App Store / Google Play,\nbuilt with EAS)", 300, 150, 190, 100, "round", "blue"))
    p.add(Node("c_web", "Web app\n(volunteer + organizer)", 300, 300, 190, 70, "round", "blue"))
    p.add(Node("c_console", "Network console\n(SevaConnect screens:\ndashboard, Volunteer 360,\nregions, teams, impact)", 300, 420, 190, 110, "round", "green"))

    # AWS cloud — CloudFront is the single front door: static site from S3, /api to the load balancer.
    p.add(Node("g_aws", "AWS Cloud — region ca-central-1 (Canada)", 540, 90, 1140, 860, "group", "aws"))
    p.add(Node("a_r53", "Route 53\nDNS for <domain>", 570, 150, 160, 60, "box", "purple"))
    p.add(Node("a_acm", "ACM\nTLS certificates", 770, 150, 150, 60, "box", "purple"))
    p.add(Node("a_cf", "CloudFront CDN\n+ AWS WAF\n(one front door)", 570, 300, 160, 80, "box", "purple"))
    p.add(Node("a_s3web", "S3 bucket\nwebsite build\n(static files)", 570, 460, 160, 90, "cyl", "green"))

    p.add(Node("g_vpc", "VPC — 2 Availability Zones", 760, 240, 900, 540, "group", "grey"))
    p.add(Node("a_alb", "Application Load\nBalancer\n/api → services", 780, 300, 170, 80, "box", "purple"))
    p.add(Node("a_nat", "NAT Gateway\noutbound only (Expo,\nGoogle, Apple)", 780, 420, 170, 70, "box", "purple"))

    p.add(Node("g_ecs", "ECS Fargate (private)", 975, 260, 220, 240, "group", "aws"))
    p.add(Node("a_auth", "Auth service\n(open-source Supabase\nAuth): email, Google,\nApple, JWT sessions", 990, 290, 190, 90, "round", "amber"))
    p.add(Node("a_rest", "Data API\n(open-source PostgREST)\nREST + RPC calls", 990, 395, 190, 80, "round", "amber"))

    p.add(Node("a_rds", "Amazon RDS for PostgreSQL\nMulti-AZ · encrypted (KMS)\n\nschema · Row Level Security ·\nbusiness rules (join_task,\nreview_report, hours …)", 1250, 285, 280, 180, "cyl", "blue"))
    p.add(Node("a_ecsnote", "Same APIs the app uses today on Supabase →\nalmost no app code changes", 975, 505, 420, 36, "text", "white", font=11, align="left"))

    p.add(Node("g_lambda", "AWS Lambda (private)", 775, 560, 520, 200, "group", "aws"))
    p.add(Node("a_push", "Push sender\n→ Expo Push →\nAPNs / FCM", 790, 595, 150, 80, "round", "amber"))
    p.add(Node("a_jobs", "Scheduled jobs\nreminders, expire\ninvitations", 960, 595, 150, 80, "round", "amber"))
    p.add(Node("a_import", "Past-seva import\nvalidate CSV +\nload rows", 1130, 595, 150, 80, "round", "green"))
    p.add(Node("a_evb", "EventBridge Scheduler (hourly / nightly)", 960, 700, 150, 46, "box", "purple", font=10))
    p.add(Node("a_s3data", "S3 buckets\navatars · CSV imports ·\nexports", 1320, 580, 160, 90, "cyl", "grey"))
    p.add(Node("a_ses", "Amazon SES\nsign-up, reset,\ninvite emails", 1500, 585, 140, 80, "box", "purple"))

    p.add(Node("g_ops", "Security & operations", 560, 800, 1100, 130, "group", "grey"))
    ops = [("o_sm", "Secrets Manager\nDB + JWT secrets"), ("o_kms", "KMS\nencryption keys"), ("o_cw", "CloudWatch\nlogs · alarms"),
           ("o_ct", "CloudTrail\nAWS audit"), ("o_bk", "AWS Backup\ndaily + 35-day PITR"), ("o_iam", "IAM Identity\nCenter (admins)"),
           ("o_ecr", "ECR\ncontainer images")]
    for i, (nid, lab) in enumerate(ops):
        p.add(Node(nid, lab, 575 + i * 155, 840, 145, 65, "box", "purple", font=11))

    # Outside AWS
    p.add(Node("g_ext", "Outside AWS", 20, 640, 490, 310, "group", "grey"))
    p.add(Node("x_idp", "Google / Apple sign-in", 45, 680, 200, 50, "box", "white"))
    p.add(Node("x_expo", "Expo Push service\n→ APNs / FCM", 290, 680, 200, 50, "box", "white"))
    p.add(Node("x_gh", "GitHub + GitHub Actions\nCI/CD → ECR / ECS / S3", 45, 760, 200, 60, "box", "white"))
    p.add(Node("x_eas", "EAS Build / Submit\n(mobile builds)", 290, 760, 200, 60, "box", "white"))
    p.add(Node("x_stores", "App Store / Google Play", 290, 870, 200, 50, "box", "white"))

    for u in ("u_vol", "u_org"):
        p.link(u, "c_mobile")
    p.link("u_org", "c_web")
    p.link("u_coord", "c_console")
    p.link("u_admin", "c_console")
    for c in ("c_mobile", "c_web", "c_console"):
        p.link(c, "a_cf")
    p.link("a_r53", "a_cf")
    p.link("a_cf", "a_s3web", "static")
    p.link("a_cf", "a_alb", "/api")
    p.link("a_alb", "a_auth")
    p.link("a_alb", "a_rest")
    p.link("a_auth", "a_rds")
    p.link("a_rest", "a_rds", "SQL as user")
    p.link("a_evb", "a_jobs")
    p.link("a_jobs", "a_push")
    p.link("a_import", "a_rds")
    p.link("x_eas", "x_stores")
    return p


def page_roles() -> Page:
    roles = ["Volunteer", "Teacher", "Organizer\n(org member)", "Coordinator\n(geo-scoped)", "Platform\nadmin"]
    rows = [
        ("Sign up, onboarding, profile (Volunteer 360)", "YYYYY"),
        ("Discover & join seva (capacity-safe)", "YYYYY"),
        ("Report progress, My Seva, verified hours", "YYYYY"),
        ("See own past seva records", "YYYYY"),
        ("Lead a team / teacher session", "-YY-Y"),
        ("Create events, tasks & teams (own org)", "--Y-Y"),
        ("Private events, invitations, access requests", "--Y-Y"),
        ("Review reports, mark served, complete event", "--Y-Y"),
        ("Find & match volunteers (match score)", "--YYY"),
        ("Network dashboard, regions, impact (own scope)", "---YY"),
        ("Alerts & data health (own scope)", "--~YY"),
        ("Import past seva records (CSV)", "---YY"),
        ("Approve / suspend organizations", "----Y"),
        ("Manage geo hierarchy & coordinator scopes", "----Y"),
        ("Block users, audit log, demo mode", "----Y"),
    ]
    p = Page("2. Roles & access", "roles", 1300, 130 + 46 * (len(rows) + 1) + 160)
    title(p, "Who can do what", "A person has one person type (volunteer / teacher) and can also hold roles: organizer in an org, coordinator for a geo area, platform admin.")
    x0, y0, cw0, cw, rh = 30, 100, 430, 160, 46
    p.add(Node("rh0", "Module / action", x0, y0, cw0, rh, "box", "navy", font=13, bold=True))
    for j, r in enumerate(roles):
        p.add(Node(f"rh{j+1}", r, x0 + cw0 + j * cw, y0, cw, rh, "box", "navy", font=12, bold=True))
    marks = {"Y": ("✔", "green"), "-": ("", "white"), "~": ("partly", "amber")}
    for i, (lab, m) in enumerate(rows):
        y = y0 + rh * (i + 1)
        p.add(Node(f"r{i}", lab, x0, y, cw0, rh, "box", "white", align="left"))
        for j, ch in enumerate(m):
            t, col = marks[ch]
            p.add(Node(f"r{i}_{j}", t, x0 + cw0 + j * cw, y, cw, rh, "box", col, font=14 if ch == "Y" else 11))
    ny = y0 + rh * (len(rows) + 1) + 20
    p.add(Node("rnote", "Teacher: same app as a volunteer, plus can lead teams and teacher sessions and be named centre lead. \"partly\" = alerts for their own events only.\n"
               "Coordinator scope: a coordinator for Ontario sees all Ontario regions and centres; a centre lead sees only that centre (enforced in the database by RLS).\n"
               "Organizer covers both Art of Living centres and approved outside (partner) organizations.",
               x0, ny, 1240, 90, "text", "white", font=12, align="left"))
    return p


# ---- Swimlane flowchart helper --------------------------------------------------------------

class Flow:
    def __init__(self, page: Page, lanes, y0=90, lane_h=150, col_w=175, x0=30, head_w=150):
        self.p, self.lanes, self.y0, self.lane_h, self.col_w, self.x0, self.head_w = page, lanes, y0, lane_h, col_w, x0, head_w
        width = page.width - 2 * x0
        for i, (lid, name, color) in enumerate(lanes):
            y = y0 + i * lane_h
            page.add(Node(f"lane_{lid}", "", x0, y, width, lane_h, "box", color))
            page.add(Node(f"laneh_{lid}", name, x0, y, head_w, lane_h, "box", color, font=13, bold=True))
        self.idx = {lid: i for i, (lid, _, _) in enumerate(lanes)}

    def node(self, nid, lane, col, label, kind="round", color="white", w=150, h=70, dy=0):
        cx = self.x0 + self.head_w + 20 + col * self.col_w + self.col_w / 2 - 10
        cy = self.y0 + self.idx[lane] * self.lane_h + self.lane_h / 2 + dy
        if kind == "rhombus":
            w, h = 150, 96
        if kind == "ellipse":
            w, h = 140, 62
        return self.p.add(Node(nid, label, cx - w / 2, cy - h / 2, w, h, kind, color, font=11))


def page_volunteer() -> Page:
    p = Page("3. Workflow — volunteer journey", "wf_vol", 2300, 760)
    title(p, "Workflow 1 — Volunteer: sign up → join seva → verified hours",
          "Green = new step from SevaConnect. Blue = exists in SevaSetu today.")
    f = Flow(p, [("v", "Volunteer /\nteacher", "white"), ("a", "App\n(mobile / web)", "grey"),
                 ("o", "Organizer /\nteam lead", "white"), ("s", "System\n(database + jobs)", "grey")])
    f.node("v1", "v", 0, "Opens app or\nwebsite", "ellipse", "white")
    f.node("a1", "a", 1, "Sign up\nemail · Google · Apple", color="blue")
    f.node("a2", "a", 2, "Onboarding: home centre,\nperson type, languages,\nseva categories, skills,\navailability", color="green", h=90)
    f.node("v2", "v", 2, "Optional: LinkedIn\n+ matching consent", color="green")
    f.node("a3", "a", 3, "Discover: nearby, by\ncategory, match score", color="green")
    f.node("v3", "v", 4, "Picks a seva", color="blue")
    f.node("s1", "s", 4, "Allowed?\nprivate access ·\nrequired courses", "rhombus", "blue")
    f.node("o1", "o", 3, "Approves or declines\naccess request", color="blue")
    f.node("s2", "s", 5, "Capacity left?\n(row lock, no\noverbooking)", "rhombus", "blue")
    f.node("a5", "a", 5, "Shows what is\nstill available", color="blue")
    f.node("s3", "s", 6, "Assignment saved,\nreminder scheduled", color="blue")
    f.node("a6", "a", 6, "Joined ✓\nadd to calendar,\npush reminder", color="blue")
    f.node("v4", "v", 7, "Serves on the day", color="blue")
    f.node("v5", "v", 8, "Reports progress\n(quantity / note)", color="blue")
    f.node("o2", "o", 8, "Review report\napprove · adjust ·\nreject (reason)", "rhombus", "blue")
    f.node("s4", "s", 9, "Verified totals &\nhours updated,\nhistory kept", color="blue")
    f.node("a7", "a", 10, "My Seva: verified\nhours + past seva", color="green")
    f.node("v6", "v", 11, "Volunteer 360\nup to date", "ellipse", "white")
    for a, b, l in [("v1", "a1", ""), ("a1", "a2", ""), ("a2", "a3", ""), ("a3", "v3", ""), ("v3", "s1", ""),
                    ("s1", "s2", "yes"), ("s1", "o1", "no → request"), ("s2", "s3", "yes"), ("s2", "a5", "no"),
                    ("s3", "a6", ""), ("a6", "v4", ""), ("v4", "v5", ""), ("v5", "o2", ""), ("o2", "s4", ""),
                    ("s4", "a7", ""), ("a7", "v6", "")]:
        p.link(a, b, l)
    p.link("v2", "a2", dashed=True)
    p.link("o1", "v3", "approved", dashed=True)
    p.link("a5", "v3", "pick less /\nanother", dashed=True)
    return p


def page_org() -> Page:
    p = Page("4. Workflow — organizations & centres", "wf_org", 2000, 760)
    title(p, "Workflow 2 — Getting an organization or centre ready to post seva",
          "Left: Art of Living centres, set up by an admin inside the geo hierarchy.  Right: outside (partner) organizations apply and are reviewed.")
    f = Flow(p, [("p", "Partner org\nrepresentative", "white"), ("ad", "Platform admin", "grey"),
                 ("s", "System", "grey"), ("c", "Centre lead\n(Art of Living)", "white")])
    f.node("ad1", "ad", 0, "Maintains geo\nhierarchy: national →\nprovince → region →\ncentre", color="green", h=86)
    f.node("ad2", "ad", 1, "Creates centre org\n(kind = centre,\napproved at once)", color="green")
    f.node("ad3", "ad", 2, "Names centre lead &\ncoordinators\n(geo scopes)", color="green")
    f.node("c1", "c", 2, "Adds teachers &\norganizers to centre", color="green")
    f.node("c2", "c", 3, "Centre can create\nevents", "ellipse")
    f.node("p1", "p", 4, "Signs in\n(any account)", "ellipse")
    f.node("p2", "p", 5, "Registers organization\nname · city · description", color="blue")
    f.node("s1", "s", 5, "Status = pending,\nadmins notified", color="blue")
    f.node("d1", "ad", 6, "Review\napplication", "rhombus", "blue")
    f.node("p5", "p", 6, "Fixes details,\napplies again", color="blue")
    f.node("s2", "s", 7, "Status = approved,\nowner notified", color="blue")
    f.node("p3", "p", 7, "Adds organizers\n(org members)", color="blue")
    f.node("p4", "p", 8, "Can create events", "ellipse")
    f.node("ad4", "ad", 9, "Any time: suspend org /\nblock user (reason →\naudit log)", color="blue", h=80)
    for a, b, l in [("ad1", "ad2", ""), ("ad2", "ad3", ""), ("ad3", "c1", ""), ("c1", "c2", ""),
                    ("p1", "p2", ""), ("p2", "s1", ""), ("s1", "d1", ""), ("d1", "p5", "reject +\nreason"),
                    ("d1", "s2", "approve"), ("s2", "p3", ""), ("p3", "p4", "")]:
        p.link(a, b, l)
    p.link("p5", "p2", "re-apply", dashed=True, exit="top")
    p.add(Node("orgdiv", "", 30 + 150 + 20 + 4 * 175 - 20, 90, 2, 600, "box", "grey"))
    return p


def page_event() -> Page:
    p = Page("5. Workflow — event lifecycle", "wf_evt", 2150, 760)
    title(p, "Workflow 3 — Organizer / teacher: plan an event → staff it → verify hours",
          "Teams (from SevaConnect) group the tasks of an event under a team lead.")
    f = Flow(p, [("o", "Organizer /\nteacher", "white"), ("a", "App", "grey"), ("v", "Volunteers", "white"), ("s", "System", "grey")])
    f.node("o1", "o", 0, "New event", "ellipse")
    f.node("o2", "o", 1, "Start from\ntemplate?", "rhombus", "blue")
    f.node("a1", "a", 1, "Template fills in\nthe usual tasks", color="blue")
    f.node("o3", "o", 2, "Details: type, seva\ncategories, centre,\nonsite/online, public\nor private, recurring", color="green", h=86)
    f.node("o4", "o", 3, "Add tasks: quantity\n(500 meals) or role\n(4 hosts); group into\nteams + lead", color="green", h=86)
    f.node("o5", "o", 4, "Publish", color="blue")
    f.node("s1", "s", 4, "Public → in Discover;\nmatched volunteers\nnotified", color="green")
    f.node("o6", "o", 5, "Private → invite\npeople, approve\nrequests", color="blue")
    f.node("v1", "v", 5, "Join tasks", color="blue")
    f.node("s2", "s", 6, "Team short of\npeople?", "rhombus", "green")
    f.node("a2", "a", 6, "Alert: team needs\nN more", color="green")
    f.node("o7", "o", 6, "Find volunteers\n(match score) &\ninvite", color="green")
    f.node("o8", "o", 7, "Event day: mark\nserved, review\nprogress reports", color="blue")
    f.node("s3", "s", 7, "Hours logged per\nassignment", color="blue")
    f.node("o9", "o", 8, "Complete event,\nexport volunteer\nlist (CSV)", color="blue")
    f.node("s4", "s", 9, "Region & impact\ndashboards update", color="green")
    f.node("e", "o", 10, "Done", "ellipse")
    for a, b, l in [("o1", "o2", ""), ("o2", "a1", "yes"), ("o2", "o3", "no"), ("a1", "o3", ""), ("o3", "o4", ""),
                    ("o4", "o5", ""), ("o5", "s1", "public"), ("o5", "o6", "private"), ("s1", "v1", ""), ("o6", "v1", ""),
                    ("v1", "s2", ""), ("s2", "a2", "yes"), ("a2", "o7", ""), ("s2", "o8", "no"), ("o8", "s3", ""),
                    ("s3", "o9", ""), ("o9", "s4", ""), ("s4", "e", "")]:
        p.link(a, b, l)
    p.link("o7", "v1", "invites", dashed=True)
    return p


def page_coord() -> Page:
    p = Page("6. Workflow — coordinator console", "wf_coord", 1650, 620)
    title(p, "Workflow 4 — Coordinator: see the network, act on gaps (SevaConnect screens on real data)",
          "Each coordinator only sees data inside their geo scope (national, province, region or centre).")
    f = Flow(p, [("c", "Coordinator /\ncentre lead", "white"), ("n", "Network\nconsole", "grey"), ("s", "System", "grey")])
    f.node("c1", "c", 0, "Signs in", "ellipse")
    f.node("s1", "s", 0, "Loads geo scope;\nRLS limits rows\nto that scope", color="green")
    f.node("n1", "n", 1, "Dashboard: volunteers,\nteachers, events,\nhours, coverage", color="green")
    f.node("n2", "n", 2, "Alerts: short teams,\nmissing profile data,\nno centre lead", color="green")
    f.node("c3", "c", 3, "Acts on a gap:\nassign lead, nudge\nprofiles, staff a team", color="green")
    f.node("n3", "n", 3, "Directory, Volunteer\n360 & match score:\nskill, language, seva", color="green")
    f.node("s2", "s", 4, "Invites & notifications\nsent, changes audited", color="blue")
    f.node("n4", "n", 5, "Regions & impact:\ncoverage, hours,\ndata health", color="green")
    f.node("c4", "c", 6, "Export / present\nreport", "ellipse")
    for a, b, l in [("c1", "s1", ""), ("s1", "n1", ""), ("n1", "n2", ""), ("n2", "c3", ""), ("c3", "n3", "find people"),
                    ("n3", "s2", "invite"), ("s2", "n4", ""), ("n4", "c4", "")]:
        p.link(a, b, l)
    return p


def page_import() -> Page:
    p = Page("7. Workflow — past seva import", "wf_imp", 2000, 760)
    title(p, "Workflow 5 — Bringing in past seva records",
          "Old records (spreadsheets, earlier systems) are loaded once per centre, then volunteers see them in My Seva.")
    f = Flow(p, [("st", "Centre staff /\nadmin", "white"), ("i", "Import service\n(Lambda + S3)", "grey"),
                 ("d", "Database", "grey"), ("v", "Volunteer", "white")])
    f.node("st1", "st", 0, "Collect past records", "ellipse")
    f.node("st2", "st", 1, "Fill CSV template:\nemail, name, date,\nseva, hours, centre", color="green")
    f.node("i1", "i", 2, "Upload to S3;\nimport batch created", color="green")
    f.node("i2", "i", 3, "Check rows: dates,\nhours, centre codes,\nduplicates", color="green")
    f.node("i3", "i", 4, "Rows valid?", "rhombus", "green")
    f.node("st3", "st", 4, "Download error\nreport, fix, re-upload", color="green")
    f.node("i4", "i", 5, "Email matches\na profile?", "rhombus", "green")
    f.node("d1", "d", 6, "Insert seva_history\n(source = import)", color="green")
    f.node("d2", "d", 5, "Placeholder record\nkept by email", color="green")
    f.node("v1", "v", 5, "Gets email: \"claim\nyour seva history\"", color="green")
    f.node("v2", "v", 6, "Signs up with that\nemail → linked", color="green")
    f.node("v3", "v", 7, "Past seva shows in\nMy Seva & Volunteer\n360", "ellipse", h=70)
    for a, b, l in [("st1", "st2", ""), ("st2", "i1", ""), ("i1", "i2", ""), ("i2", "i3", ""), ("i3", "st3", "no"),
                    ("i3", "i4", "yes"), ("i4", "d1", "yes"), ("i4", "d2", "no"), ("d2", "v1", ""), ("v1", "v2", ""),
                    ("v2", "d1", ""), ("d1", "v3", "")]:
        p.link(a, b, l)
    p.link("st3", "i1", "re-upload", dashed=True, exit="top")
    return p


# ---- ERD ------------------------------------------------------------------------------------

N, G = "new", "chg"
TABLES = {
    # name: (domain color, [(column, flag)])
    "auth.users": ("grey", [("id PK", ""), ("email", ""), ("encrypted_password", ""), ("provider (email/google/apple)", ""), ("created_at", "")]),
    "profiles": ("blue", [("id PK, FK auth.users", ""), ("member_code  e.g. VOL-CA-000018", N), ("full_name, email, avatar_url", ""),
                          ("person_type  volunteer | teacher", N), ("home_centre_id FK geo_units", N), ("city, latitude, longitude, radius_km", ""),
                          ("skills[], courses[]", ""), ("languages[]", N), ("serve_mode, hours_per_week", ""),
                          ("linkedin_url", N), ("linkedin_consent, linkedin_updated_at", N), ("locale (en/hi/fr)", ""),
                          ("is_platform_admin", ""), ("blocked_at, blocked_reason", ""), ("onboarded_at, created_at", "")]),
    "availability_slots": ("blue", [("user_id PK, FK profiles", ""), ("weekday PK", ""), ("period PK  morning|afternoon|evening", "")]),
    "push_tokens": ("blue", [("token PK", ""), ("user_id FK profiles", ""), ("platform ios|android|web", "")]),
    "seva_categories": ("green", [("key PK  e.g. teaching", N), ("label, description", N), ("display_order, is_active", N)]),
    "profile_seva_preferences": ("green", [("profile_id PK, FK profiles", N), ("category_key PK, FK seva_categories", N)]),
    "seva_history": ("green", [("id PK", N), ("profile_id FK profiles (nullable)", N), ("email (until claimed)", N), ("centre_id FK geo_units", N),
                               ("category_key FK seva_categories", N), ("title, served_on, hours", N), ("source  import | app", N),
                               ("import_batch_id FK import_batches", N)]),
    "import_batches": ("green", [("id PK", N), ("file_key (S3)", N), ("uploaded_by FK profiles", N), ("rows_total, rows_failed", N),
                                 ("status, created_at", N)]),
    "geo_units": ("green", [("id PK", N), ("parent_id FK geo_units", N), ("level  national|province|region|centre", N), ("name, code", N),
                            ("lead_profile_id FK profiles", N), ("address, latitude, longitude", N)]),
    "coordinator_scopes": ("green", [("profile_id PK, FK profiles", N), ("geo_unit_id PK, FK geo_units", N), ("role  coordinator|viewer", N),
                                     ("granted_by, granted_at", N)]),
    "organizations": ("blue", [("id PK", ""), ("name, description, logo_url", ""), ("kind  centre | partner", N), ("geo_unit_id FK geo_units", N),
                               ("city", ""), ("status  pending|approved|rejected", ""), ("suspended_at", ""), ("created_by, reviewed_by FK profiles", ""),
                               ("review_note, reviewed_at", "")]),
    "org_members": ("blue", [("org_id PK, FK organizations", ""), ("user_id PK, FK profiles", ""), ("role  owner | organizer", "")]),
    "events": ("blue", [("id PK", ""), ("org_id FK organizations", ""), ("template_id FK event_templates", ""), ("title, description", ""),
                        ("event_type  seva|workshop|follow_up|…", N), ("geo_unit_id FK geo_units", N),
                        ("starts_at, ends_at", ""), ("recurrence_rule", N), ("mode  onsite|virtual|hybrid", ""),
                        ("venue_name, address, city, lat, lng", ""), ("visibility  public|private", ""),
                        ("status  draft|published|completed|cancelled", ""), ("created_by, published_at, completed_at", "")]),
    "event_categories": ("green", [("event_id PK, FK events", N), ("category_key PK, FK seva_categories", N)]),
    "event_private_details": ("blue", [("event_id PK, FK events", ""), ("online_details, contact_info", "")]),
    "event_access": ("blue", [("event_id PK, FK events", ""), ("user_id PK, FK profiles", ""), ("status  invited|requested|approved…", ""),
                              ("invited_by, expires_at", "")]),
    "event_templates": ("blue", [("id PK", ""), ("org_id FK organizations", ""), ("name, name_i18n", ""), ("visibility, sort", "")]),
    "event_template_tasks": ("blue", [("id PK", ""), ("template_id FK event_templates", ""), ("name, name_i18n, sort", "")]),
    "teams": ("green", [("id PK", N), ("event_id FK events", N), ("name", N), ("lead_profile_id FK profiles", N), ("needed_count", N),
                        ("skills_wanted[]", N)]),
    "seva_tasks": ("blue", [("id PK", ""), ("event_id FK events", ""), ("team_id FK teams", N), ("title, description, steps", ""),
                            ("category → category_key FK", G), ("type  quantity | role", ""), ("target_qty, unit, minutes_per_unit", ""),
                            ("positions, max_per_volunteer", ""), ("required_courses[]", ""), ("starts_at, ends_at, signup_deadline", ""),
                            ("visibility, status", ""), ("claimed / verified / pending totals", "")]),
    "task_invitations": ("blue", [("id PK", ""), ("task_id FK seva_tasks", ""), ("invitee_id, invited_by FK profiles", ""),
                                  ("status, expires_at", "")]),
    "assignments": ("blue", [("id PK", ""), ("task_id FK seva_tasks", ""), ("volunteer_id FK profiles", ""), ("claimed_qty", ""),
                             ("status  active|completed|cancelled", ""), ("joined_at, completed_at", ""), ("reminded_at", "")]),
    "progress_reports": ("blue", [("id PK", ""), ("assignment_id FK assignments", ""), ("reported_qty, note", ""),
                                  ("status  pending|approved|rejected", ""), ("verified_qty, review_reason", ""), ("reviewed_by FK profiles", "")]),
    "event_hours": ("blue", [("assignment_id PK, FK assignments", ""), ("hours", ""), ("logged_by FK profiles, logged_at", "")]),
    "notifications": ("blue", [("id PK", ""), ("user_id FK profiles", ""), ("type, title, body, data", ""), ("severity  info|medium|high", N),
                               ("action_url", N), ("read_at", "")]),
    "admin_actions": ("blue", [("id PK", ""), ("admin_id FK profiles", ""), ("action, target_type, target_id", ""), ("reason, created_at", "")]),
    "demo_accounts": ("blue", [("persona PK  volunteer|organizer|…", ""), ("user_id FK auth.users", ""), ("email, password (admin-only)", "")]),
}

ERD_LAYOUT = [  # (x, [tables top-to-bottom], domain label, domain color)
    (40, ["auth.users", "profiles", "availability_slots", "push_tokens"], "People & profiles", "blue"),
    (350, ["seva_categories", "profile_seva_preferences", "seva_history", "import_batches"], "Seva categories & past seva", "green"),
    (660, ["geo_units", "coordinator_scopes", "organizations", "org_members"], "Geography & organizations", "green"),
    (970, ["events", "event_categories", "event_private_details", "event_access"], "Events", "blue"),
    (1280, ["event_templates", "event_template_tasks", "teams", "seva_tasks"], "Templates, teams & tasks", "blue"),
    (1590, ["task_invitations", "assignments", "progress_reports", "event_hours"], "Volunteering & hours", "blue"),
    (1900, ["notifications", "admin_actions", "demo_accounts"], "Platform", "grey"),
]

ERD_EDGES = [
    ("profiles", "auth.users", "1:1"), ("availability_slots", "profiles", ""), ("push_tokens", "profiles", ""),
    ("profile_seva_preferences", "profiles", ""), ("profile_seva_preferences", "seva_categories", ""),
    ("seva_history", "profiles", ""), ("seva_history", "seva_categories", ""), ("seva_history", "import_batches", ""),
    ("seva_history", "geo_units", "centre"),
    ("geo_units", "geo_units", "parent"), ("coordinator_scopes", "geo_units", ""), ("coordinator_scopes", "profiles", ""),
    ("profiles", "geo_units", "home centre"),
    ("organizations", "geo_units", ""), ("org_members", "organizations", ""), ("org_members", "profiles", ""),
    ("events", "organizations", ""), ("events", "geo_units", ""), ("events", "event_templates", ""),
    ("event_categories", "events", ""), ("event_categories", "seva_categories", ""),
    ("event_private_details", "events", "1:1"), ("event_access", "events", ""),
    ("event_templates", "organizations", ""), ("event_template_tasks", "event_templates", ""),
    ("teams", "events", ""), ("seva_tasks", "events", ""), ("seva_tasks", "teams", ""),
    ("task_invitations", "seva_tasks", ""), ("assignments", "seva_tasks", ""), ("assignments", "profiles", "volunteer"),
    ("progress_reports", "assignments", ""), ("event_hours", "assignments", "1:1"),
    ("notifications", "profiles", ""), ("admin_actions", "profiles", ""), ("demo_accounts", "auth.users", ""),
]

TBL_W, ROW_H, HEAD_H = 270, 17, 28


def tid(name):
    return "t_" + name.replace(".", "_")


def page_erd() -> Page:
    p = Page("8. Database (ERD)", "erd", 2210, 1180)
    title(p, "Combined database — SevaSetu schema + SevaConnect additions (PostgreSQL on Amazon RDS)",
          "27 tables. Donation tables (org_payments, donation_campaigns, donations) are removed: donations are out of scope.")
    for x, names, dlabel, dcolor in ERD_LAYOUT:
        y = 110
        heights = [HEAD_H + ROW_H * len(TABLES[n][1]) + 8 for n in names]
        total = sum(heights) + 40 * (len(names) - 1)
        p.add(Node(f"dom_{x}", dlabel, x - 15, 80, TBL_W + 30, total + 60, "group", dcolor))
        for n, h in zip(names, heights):
            color, rows = TABLES[n]
            p.add(Node(tid(n), n, x, y, TBL_W, h, "table", color, rows=rows))
            y += h + 40
    for a, b, l in ERD_EDGES:
        if a != b:
            p.link(tid(a), tid(b), l)
    legend(p, 1900, 760, [("blue", "Table exists in SevaSetu today"), ("green", "New table (idea from SevaConnect)"),
                          ("grey", "Managed by the auth service")])
    p.add(Node("erd_cols", "Column marks:\n＋ green text = new column\n~ amber text = changed column\nPK primary key · FK foreign key",
               1900, 840, 290, 80, "text", "white", font=11, align="left"))
    p.add(Node("erd_views", "Reporting views (no new data stored):\n• v_volunteer_360 — profile + hours + history\n• v_geo_coverage — people, teachers, events\n   per province / region / centre\n• v_impact_monthly — verified hours by month\n   and category\n• v_data_health — % of profiles with skills,\n   languages, availability\n• match_volunteers(event) — explainable\n   match score",
               1900, 935, 300, 210, "box", "amber", font=11, align="left"))
    return p


# --------------------------------------------------------------------------------------------
# Writers
# --------------------------------------------------------------------------------------------

def esc_label(s: str) -> str:
    return html.escape(s).replace("\n", "<br>")


def drawio_style(n: Node) -> str:
    fill, stroke = C[n.color]
    font_color = "#FFFFFF" if n.color == "navy" else "#1A1A1A"
    base = f"whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};fontColor={font_color};fontSize={n.font};fontFamily={FONT};"
    if n.bold:
        base += "fontStyle=1;"
    if n.align != "center":
        base += f"align={n.align};spacingLeft=8;"
    if n.kind == "round":
        return "rounded=1;arcSize=14;" + base
    if n.kind == "ellipse":
        return "ellipse;" + base
    if n.kind == "rhombus":
        return "rhombus;" + base
    if n.kind == "cyl":
        return "shape=cylinder3;boundedLbl=1;backgroundOutline=1;size=10;" + base
    if n.kind == "text":
        return f"text;html=1;whiteSpace=wrap;fontSize={n.font};fontFamily={FONT};align={n.align};verticalAlign=middle;" + ("fontStyle=1;" if n.bold else "")
    if n.kind == "group":
        return (f"rounded=1;arcSize=3;dashed=1;html=1;whiteSpace=wrap;fillColor=none;strokeColor={stroke};fontColor={stroke};"
                f"fontSize=13;fontStyle=1;fontFamily={FONT};verticalAlign=top;align=left;spacingLeft=10;spacingTop=4;")
    return base


def write_drawio(pages, path):
    out = ['<mxfile host="app.diagrams.net" agent="SevaSetu diagram generator">']
    for pi, p in enumerate(pages):
        out.append(f'<diagram id="pg{pi}" name="{html.escape(p.name)}"><mxGraphModel grid="1" gridSize="10" page="1" '
                   f'pageWidth="{p.width}" pageHeight="{p.height}" math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>')
        for n in p.nodes:
            nid = f"{p.slug}_{n.id}"
            if n.kind == "table":
                fill, stroke = C[n.color]
                st = (f"swimlane;fontStyle=1;startSize={HEAD_H};html=1;whiteSpace=wrap;fillColor={fill};strokeColor={stroke};"
                      f"fontFamily={FONT};fontSize=13;collapsible=0;swimlaneFillColor=#FFFFFF;rounded=1;arcSize=4;")
                out.append(f'<mxCell id="{nid}" value="{html.escape(n.label)}" style="{st}" vertex="1" parent="1">'
                           f'<mxGeometry x="{n.x}" y="{n.y}" width="{n.w}" height="{n.h}" as="geometry"/></mxCell>')
                lines = []
                for text, flag in n.rows:
                    t = html.escape(text)
                    if flag == N:
                        t = f'<font color="#2D7600"><b>＋ {t}</b></font>'
                    elif flag == G:
                        t = f'<font color="#9C6500"><b>~ {t}</b></font>'
                    lines.append(t)
                body = "<br>".join(lines)
                cst = (f"text;html=1;whiteSpace=wrap;align=left;verticalAlign=top;spacingLeft=6;spacingTop=0;fontSize=11;"
                       f"fontFamily={FONT};")
                out.append(f'<mxCell id="{nid}_b" value="{html.escape(body)}" style="{cst}" vertex="1" parent="{nid}">'
                           f'<mxGeometry y="{HEAD_H}" width="{n.w}" height="{n.h - HEAD_H}" as="geometry"/></mxCell>')
                continue
            out.append(f'<mxCell id="{nid}" value="{html.escape(esc_label(n.label))}" style="{drawio_style(n)}" vertex="1" parent="1">'
                       f'<mxGeometry x="{n.x}" y="{n.y}" width="{n.w}" height="{n.h}" as="geometry"/></mxCell>')
        for ei, e in enumerate(p.edges):
            st = (f"edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;endArrow=block;endFill=1;strokeColor=#555555;fontSize=10;"
                  f"fontFamily={FONT};labelBackgroundColor=#FFFFFF;")
            if p.slug == "erd":
                st = (f"edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;endArrow=ERmandOne;startArrow=ERmany;endFill=0;startFill=0;"
                      f"strokeColor=#7A7A7A;fontSize=10;fontFamily={FONT};labelBackgroundColor=#FFFFFF;")
                if e.label == "1:1":
                    st = st.replace("startArrow=ERmany", "startArrow=ERzeroToOne")
            if e.dashed:
                st += "dashed=1;"
            out.append(f'<mxCell id="{p.slug}_e{ei}" value="{html.escape(esc_label(e.label))}" style="{st}" edge="1" parent="1" '
                       f'source="{p.slug}_{e.src}" target="{p.slug}_{e.dst}"><mxGeometry relative="1" as="geometry"/></mxCell>')
        out.append("</root></mxGraphModel></diagram>")
    out.append("</mxfile>")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out))


# ---- SVG preview ------------------------------------------------------------------------------

def svg_text(lines, cx, cy, size, color="#1A1A1A", bold=False, anchor="middle", lh=1.25):
    out = []
    total = len(lines) * size * lh
    y = cy - total / 2 + size * 0.95
    for ln in lines:
        w = ' font-weight="700"' if bold else ""
        out.append(f'<text x="{cx:.1f}" y="{y:.1f}" font-family="{FONT}, Arial, sans-serif" font-size="{size}" fill="{color}" '
                   f'text-anchor="{anchor}"{w}>{html.escape(ln)}</text>')
        y += size * lh
    return out


def side_point(n: Node, side):
    return {"right": (n.x + n.w, n.y + n.h / 2), "left": (n.x, n.y + n.h / 2),
            "top": (n.x + n.w / 2, n.y), "bottom": (n.x + n.w / 2, n.y + n.h)}[side]


def route(a: Node, b: Node, hint=""):
    acx, acy, bcx, bcy = a.x + a.w / 2, a.y + a.h / 2, b.x + b.w / 2, b.y + b.h / 2
    if hint == "bottom" or hint == "top":
        s = side_point(a, hint)
        t = side_point(b, hint)
        off = (max(a.y + a.h, b.y + b.h) + 22) if hint == "bottom" else (min(a.y, b.y) - 22)
        return [s, (s[0], off), (t[0], off), t]
    if b.x >= a.x + a.w - 5:  # target to the right
        s, t = side_point(a, "right"), side_point(b, "left")
        if abs(s[1] - t[1]) < 2:
            return [s, t]
        mx = (s[0] + t[0]) / 2
        return [s, (mx, s[1]), (mx, t[1]), t]
    if b.x + b.w <= a.x + 5:  # target to the left
        s, t = side_point(a, "left"), side_point(b, "right")
        if abs(s[1] - t[1]) < 2:
            return [s, t]
        mx = (s[0] + t[0]) / 2
        return [s, (mx, s[1]), (mx, t[1]), t]
    # overlapping columns → vertical
    if bcy > acy:
        s, t = side_point(a, "bottom"), side_point(b, "top")
    else:
        s, t = side_point(a, "top"), side_point(b, "bottom")
    if abs(s[0] - t[0]) < 2:
        return [s, t]
    my = (s[1] + t[1]) / 2
    return [s, (s[0], my), (t[0], my), t]


def write_svg(p: Page, path):
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{p.width}" height="{p.height}" viewBox="0 0 {p.width} {p.height}">',
         '<defs><marker id="arr" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0,0 L10,4 L0,8 z" fill="#555"/></marker>'
         '<marker id="one" markerWidth="14" markerHeight="14" refX="13" refY="7" orient="auto"><path d="M6,1 L6,13 M10,1 L10,13" stroke="#7A7A7A" stroke-width="1.4"/></marker>'
         '<marker id="many" markerWidth="14" markerHeight="14" refX="1" refY="7" orient="auto"><path d="M13,7 L1,1 M13,7 L1,13 M13,7 L1,7" stroke="#7A7A7A" stroke-width="1.4" fill="none"/></marker></defs>',
         f'<rect width="{p.width}" height="{p.height}" fill="#FFFFFF"/>']
    nodes = {n.id: n for n in p.nodes}
    groups = [n for n in p.nodes if n.kind == "group"]
    others = [n for n in p.nodes if n.kind != "group"]
    for n in groups:
        fill, stroke = C[n.color]
        o.append(f'<rect x="{n.x}" y="{n.y}" width="{n.w}" height="{n.h}" rx="10" fill="{fill if n.color in ("blue","green") else "none"}" '
                 f'fill-opacity="0.18" stroke="{stroke}" stroke-width="1.5" stroke-dasharray="6 4"/>')
        o += svg_text([n.label], n.x + 12, n.y + 14, 13, stroke, True, "start")
    edge_svg, label_svg = [], []
    for e in p.edges:
        a, b = nodes[e.src], nodes[e.dst]
        pts = route(a, b, e.exit)
        d = " ".join(f"{'M' if i == 0 else 'L'}{x:.1f},{y:.1f}" for i, (x, y) in enumerate(pts))
        if p.slug == "erd":
            edge_svg.append(f'<path d="{d}" fill="none" stroke="#9A9A9A" stroke-width="1.2" marker-end="url(#one)" marker-start="url(#many)"/>')
        else:
            dash = ' stroke-dasharray="6 4"' if e.dashed else ""
            edge_svg.append(f'<path d="{d}" fill="none" stroke="#555" stroke-width="1.5"{dash} marker-end="url(#arr)"/>')
        if e.label and p.slug != "erd":
            i = len(pts) // 2
            (x1, y1), (x2, y2) = pts[i - 1], pts[i]
            lx, ly = (x1 + x2) / 2, (y1 + y2) / 2
            lines = e.label.split("\n")
            wbox = max(len(l) for l in lines) * 6 + 10
            hbox = 14 * len(lines) + 4
            label_svg.append(f'<rect x="{lx - wbox/2:.1f}" y="{ly - hbox/2:.1f}" width="{wbox}" height="{hbox}" fill="#FFFFFF" opacity="0.92"/>')
            label_svg += svg_text(lines, lx, ly, 10, "#333")
    if p.slug == "erd":
        o += edge_svg
    for n in others:
        fill, stroke = C[n.color]
        fc = "#FFFFFF" if n.color == "navy" else "#1A1A1A"
        cx, cy = n.x + n.w / 2, n.y + n.h / 2
        if n.kind == "text":
            if n.align == "left":
                o += svg_text(n.label.split("\n"), n.x + 2, cy, n.font, "#1A1A1A", n.bold, "start")
            else:
                o += svg_text(n.label.split("\n"), cx, cy, n.font, "#1A1A1A", n.bold)
            continue
        if n.kind == "table":
            o.append(f'<rect x="{n.x}" y="{n.y}" width="{n.w}" height="{n.h}" rx="5" fill="#FFFFFF" stroke="{stroke}" stroke-width="1.4"/>')
            o.append(f'<path d="M{n.x},{n.y + HEAD_H} L{n.x},{n.y + 5} Q{n.x},{n.y} {n.x + 5},{n.y} L{n.x + n.w - 5},{n.y} '
                     f'Q{n.x + n.w},{n.y} {n.x + n.w},{n.y + 5} L{n.x + n.w},{n.y + HEAD_H} Z" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>')
            o += svg_text([n.label], cx, n.y + HEAD_H / 2, 13, "#1A1A1A", True)
            y = n.y + HEAD_H + 4 + ROW_H / 2
            for text, flag in n.rows:
                col, pre, bold = ("#2D7600", "＋ ", True) if flag == N else (("#9C6500", "~ ", True) if flag == G else ("#222", "", False))
                o += svg_text([pre + text], n.x + 7, y, 11, col, bold, "start")
                y += ROW_H
            continue
        if n.kind == "ellipse":
            o.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{n.w/2}" ry="{n.h/2}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')
        elif n.kind == "rhombus":
            o.append(f'<polygon points="{cx},{n.y} {n.x + n.w},{cy} {cx},{n.y + n.h} {n.x},{cy}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')
        elif n.kind == "cyl":
            r = 10
            o.append(f'<path d="M{n.x},{n.y + r} A{n.w/2},{r} 0 0 1 {n.x + n.w},{n.y + r} L{n.x + n.w},{n.y + n.h - r} '
                     f'A{n.w/2},{r} 0 0 1 {n.x},{n.y + n.h - r} Z" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')
            o.append(f'<path d="M{n.x},{n.y + r} A{n.w/2},{r} 0 0 0 {n.x + n.w},{n.y + r}" fill="none" stroke="{stroke}" stroke-width="1.5"/>')
        else:
            rx = 12 if n.kind == "round" else 2
            o.append(f'<rect x="{n.x}" y="{n.y}" width="{n.w}" height="{n.h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>')
        if n.label:
            lines = n.label.split("\n")
            if n.align == "left":
                o += svg_text(lines, n.x + 10, cy + (6 if n.kind == "cyl" else 0), n.font, fc, n.bold, "start")
            else:
                o += svg_text(lines, cx, cy + (5 if n.kind == "cyl" else 0), n.font, fc, n.bold)
    if p.slug != "erd":
        o += edge_svg
    o += label_svg
    o.append("</svg>")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(o))


PAGES = [page_architecture, page_roles, page_volunteer, page_org, page_event, page_coord, page_import, page_erd]

if __name__ == "__main__":
    pages = [f() for f in PAGES]
    prev = os.path.join(OUT_DIR, "previews")
    os.makedirs(prev, exist_ok=True)
    write_drawio(pages, os.path.join(OUT_DIR, "SevaSetu-architecture.drawio"))
    for i, pg in enumerate(pages, 1):
        write_svg(pg, os.path.join(prev, f"{i:02d}-{pg.slug}.svg"))
    print("wrote", len(pages), "pages")

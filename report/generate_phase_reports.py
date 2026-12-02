from pathlib import Path
import os

from pypdf import PdfReader
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    Image,
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


REPORT_DIR = Path(__file__).resolve().parent
REPO_URL = "https://github.com/ujjwalrawat2512/gopulse"
PAGE_W, PAGE_H = A4

NAVY = colors.HexColor("#17324D")
BLUE = colors.HexColor("#2563EB")
LIGHT_BLUE = colors.HexColor("#EEF5FF")
LIGHT_GREY = colors.HexColor("#F7F9FC")
DARK = colors.HexColor("#263648")
MID = colors.HexColor("#64748B")
BORDER = colors.HexColor("#CBD5E1")
WHITE = colors.white

regular_font = r"C:\Windows\Fonts\arial.ttf"
bold_font = r"C:\Windows\Fonts\arialbd.ttf"
if os.path.exists(regular_font) and os.path.exists(bold_font):
    pdfmetrics.registerFont(TTFont("ReportArial", regular_font))
    pdfmetrics.registerFont(TTFont("ReportArialBold", bold_font))
    pdfmetrics.registerFontFamily(
        "ReportArial",
        normal="ReportArial",
        bold="ReportArialBold",
        italic="ReportArial",
        boldItalic="ReportArialBold",
    )
    FONT = "ReportArial"
    BOLD = "ReportArialBold"
else:
    FONT = "Helvetica"
    BOLD = "Helvetica-Bold"

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="CoverKickerX", fontName=BOLD, fontSize=9, leading=12,
    textColor=BLUE, spaceAfter=5 * mm
))
styles.add(ParagraphStyle(
    name="CoverTitleX", fontName=BOLD, fontSize=28, leading=32,
    textColor=NAVY, spaceAfter=4 * mm
))
styles.add(ParagraphStyle(
    name="CoverSubX", fontName=FONT, fontSize=15, leading=21,
    textColor=DARK
))
styles.add(ParagraphStyle(
    name="CoverMetaX", fontName=FONT, fontSize=11, leading=17,
    textColor=DARK
))
styles.add(ParagraphStyle(
    name="EyebrowX", fontName=BOLD, fontSize=8.5, leading=11,
    textColor=BLUE, spaceAfter=2 * mm
))
styles.add(ParagraphStyle(
    name="TitleX", fontName=BOLD, fontSize=19, leading=23,
    textColor=NAVY, spaceAfter=4 * mm
))
styles.add(ParagraphStyle(
    name="SubheadX", fontName=BOLD, fontSize=11, leading=14,
    textColor=NAVY, spaceBefore=2.5 * mm, spaceAfter=1.5 * mm
))
styles.add(ParagraphStyle(
    name="BodyX", fontName=FONT, fontSize=9.6, leading=13,
    textColor=DARK, spaceAfter=2 * mm
))
styles.add(ParagraphStyle(
    name="SmallX", fontName=FONT, fontSize=8.4, leading=11,
    textColor=DARK
))
styles.add(ParagraphStyle(
    name="BulletX", fontName=FONT, fontSize=9.3, leading=12.4,
    textColor=DARK, leftIndent=5 * mm, firstLineIndent=-3 * mm,
    spaceAfter=1 * mm
))
styles.add(ParagraphStyle(
    name="CellX", fontName=FONT, fontSize=8.2, leading=10.4,
    textColor=DARK
))
styles.add(ParagraphStyle(
    name="CellBoldX", fontName=BOLD, fontSize=8.2, leading=10.4,
    textColor=NAVY
))
styles.add(ParagraphStyle(
    name="CalloutX", fontName=FONT, fontSize=9, leading=12.2,
    textColor=DARK
))


def p(text, style="BodyX"):
    return Paragraph(text, styles[style])


def bullets(items):
    return [p("&bull;&nbsp;&nbsp;" + item, "BulletX") for item in items]


def grid(rows, widths, header=True):
    data = []
    for row_index, row in enumerate(rows):
        style = "CellBoldX" if header and row_index == 0 else "CellX"
        data.append([p(str(cell), style) for cell in row])

    table = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    commands = [
        ("GRID", (0, 0), (-1, -1), 0.35, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 3 * mm),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3 * mm),
        ("TOPPADDING", (0, 0), (-1, -1), 2 * mm),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2 * mm),
        (
            "ROWBACKGROUNDS",
            (0, 1 if header else 0),
            (-1, -1),
            [WHITE, LIGHT_GREY],
        ),
    ]
    if header:
        commands.append(("BACKGROUND", (0, 0), (-1, 0), LIGHT_BLUE))
    table.setStyle(TableStyle(commands))
    return table


def box(title, body):
    table = Table(
        [[p(title, "CellBoldX")], [p(body, "CalloutX")]],
        colWidths=[174 * mm],
    )
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), LIGHT_BLUE),
        ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#BFDBFE")),
        ("LEFTPADDING", (0, 0), (-1, -1), 4 * mm),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4 * mm),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5 * mm),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5 * mm),
    ]))
    return table


def footer(label):
    def draw(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#D7E5F5"))
        canvas.line(18 * mm, 15 * mm, PAGE_W - 18 * mm, 15 * mm)
        canvas.setFillColor(MID)
        canvas.setFont(FONT, 8)
        canvas.drawString(18 * mm, 10 * mm, label)
        canvas.drawRightString(PAGE_W - 18 * mm, 10 * mm, f"Page {doc.page}")
        canvas.restoreState()

    return draw


def cover(phase, title, subtitle, focus, content_pages):
    return [
        Spacer(1, 17 * mm),
        p(f"GOPULSE CAPSTONE  |  {phase.upper()}", "CoverKickerX"),
        p(title, "CoverTitleX"),
        p(subtitle, "CoverSubX"),
        Spacer(1, 18 * mm),
        box("DELIVERABLE FOCUS", focus),
        Spacer(1, 35 * mm),
        p("Project: GoPulse - Microservice Monitoring and Log Management", "CoverMetaX"),
        p("Student: Ujjwal Singh Rawat  |  Roll No.: 2301010154", "CoverMetaX"),
        p("Course: New Age of Programming Languages (ENSP465)", "CoverMetaX"),
        p("K.R. Mangalam University  |  B.Tech CSE, Section C", "CoverMetaX"),
        Spacer(1, 12 * mm),
        p(f"{content_pages} pages of phase content, excluding this cover page", "SmallX"),
        PageBreak(),
    ]


def section(number, title, subtitle=None):
    return [
        p(f"SECTION {number}  |  {title.upper()}", "EyebrowX"),
        p(subtitle or title, "TitleX"),
    ]


def repository_link():
    return f'<link href="{REPO_URL}" color="#2563EB">{REPO_URL}</link>'


def make_pdf(filename, title, label, story, expected_pages):
    path = REPORT_DIR / filename
    doc = SimpleDocTemplate(
        str(path),
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=20 * mm,
        bottomMargin=21 * mm,
        title=title,
        author="Ujjwal Singh Rawat",
    )
    callback = footer(label)
    doc.build(story, onFirstPage=callback, onLaterPages=callback)

    reader = PdfReader(str(path))
    if len(reader.pages) != expected_pages + 1:
        raise RuntimeError(
            f"{filename}: expected {expected_pages + 1} pages including cover, "
            f"got {len(reader.pages)}"
        )
    print(f"{path.name}: {len(reader.pages)} pages; {path.stat().st_size} bytes")
    return path


def build_phase_one():
    story = cover(
        "Phase I",
        "Project Planning and Design",
        "GoPulse: Microservice Monitoring System",
        "Planning baseline covering the project need, requirements, delivery "
        "approach, architecture, data, and interface design.",
        7,
    )
    story += section(1, "Project Overview", "Project context and purpose")
    story += [
        p(
            "GoPulse is a proposed Go-based monitoring and log-management "
            "application for small service environments. It centralizes service "
            "log intake, periodic HTTP reachability checks, persistent status "
            "records, summary statistics, and a browser dashboard."
        ),
        p(
            "The planning objective is to make service condition and recent "
            "operational events visible in one place. The project is scoped as "
            "a single-instance capstone prototype, not a production observability "
            "platform."
        ),
        p("Expected users", "SubheadX"),
    ]
    story += bullets([
        "A developer or operator who wants a simple view of service availability and recent logs.",
        "A monitored service that submits structured log events through an authenticated HTTP endpoint.",
        "A reviewer who needs to inspect the design, implementation evidence, tests, and demonstration flow.",
    ])
    story += [
        box(
            "PROJECT OUTCOME",
            "A runnable Go application with a REST API, SQLite persistence, "
            "configurable HTTP health probes, a live dashboard, automated tests, "
            "and Docker packaging.",
        ),
        PageBreak(),
    ]

    story += section(2, "Problem Statement", "Monitoring needs and project rationale")
    story += [
        p(
            "When services operate independently, logs and availability "
            "information can be scattered. A team may need to inspect multiple "
            "processes to determine whether a service is reachable or whether "
            "errors have recently occurred. Volatile in-memory state also makes "
            "monitoring history disappear after a restart."
        ),
        p(
            "GoPulse addresses this small-scale visibility problem by accepting "
            "validated log records, saving records and health states in SQLite, "
            "and exposing both API data and a dashboard. A health result is "
            "measured from an HTTP response rather than being a fixed display value."
        ),
        p("Problem boundaries", "SubheadX"),
    ]
    story += bullets([
        "The target is operational visibility for a prototype, not full tracing, metrics analytics, or incident management.",
        "A successful HTTP response indicates reachability only; it does not prove that downstream dependencies or business operations are healthy.",
        "A static API key is suitable only for controlled demonstration and must be replaced with stronger identity and secret management before production use.",
    ])
    story += [
        box(
            "DESIGN PRINCIPLE",
            "Keep the first version small and explainable: a single Go service, "
            "a local relational store, explicit HTTP contracts, and observable failure states.",
        ),
        PageBreak(),
    ]

    story += section(3, "Objectives, Scope and Requirements", "What the project must deliver")
    story += [p("Objectives", "SubheadX")]
    story += bullets([
        "Collect structured service logs through an authenticated write endpoint.",
        "Persist log events and service health state across process restarts.",
        "Probe configured service URLs periodically and record the latest result.",
        "Expose recent logs, health state, and aggregate counts through HTTP endpoints.",
        "Present operational information in a browser dashboard and document repeatable setup.",
    ])
    story += [
        p("Scope", "SubheadX"),
        grid([
            ["In scope", "Out of scope"],
            [
                "REST API, SQLite, HTTP GET health checks, dashboard, tests, Dockerfile",
                "Cloud hosting, Kubernetes, CI/CD pipeline, role-based identity, deep dependency checks",
            ],
        ], [87 * mm, 87 * mm]),
        p("Key requirements", "SubheadX"),
    ]
    story += bullets([
        "Functional: create/list logs, list health statuses, calculate statistics, render dashboard.",
        "Input validation: require service and message; accept INFO, WARN, or ERROR; reject malformed and unknown JSON fields.",
        "Quality: configurable runtime settings, persistent records, concurrent HTTP handling, and automated tests.",
    ])
    story.append(PageBreak())

    story += section(4, "Methodology and Project Plan", "Incremental delivery and milestones")
    story += [
        p(
            "The work is organized into small phases so each milestone can be "
            "checked before proceeding. Phase I establishes requirements and "
            "design; Phase II implements and demonstrates the core paths; Phase "
            "III verifies the completed experience and prepares the viva."
        ),
        grid([
            ["Milestone", "Planned work", "Completion evidence"],
            ["1. Plan", "Confirm use cases, boundaries, data, and API contracts", "Approved design and requirement checklist"],
            ["2. Build core", "Implement server, SQLite schema, log routes, validation", "Passing handler and persistence tests"],
            ["3. Add monitoring", "Implement periodic HTTP probes, health API, statistics", "Measured UP/DOWN results and stored timestamps"],
            ["4. Present", "Build dashboard, setup guide, and container definition", "Dashboard view and repeatable run instructions"],
            ["5. Finalize", "Run tests, rehearse demo, prepare viva explanation", "Test output, demo checklist, repository"],
        ], [33 * mm, 78 * mm, 63 * mm]),
        p("Planning risks and responses", "SubheadX"),
    ]
    story += bullets([
        "Unavailable demo targets: use a local HTTP test server and show DOWN behavior for unreachable targets.",
        "Database contention: keep the SQLite connection pool serialized for this single-instance prototype.",
        "Credential exposure: use a demonstration key only in local examples and replace it for any shared deployment.",
    ])
    story.append(PageBreak())

    story += section(5, "System Architecture", "Components and data flow")
    story += [
        grid([
            ["Source / user", "GoPulse application", "Stored / displayed result"],
            [
                "Service client submits JSON log; browser requests operational views",
                "HTTP routes, validation, API-key check, health-check goroutine",
                "SQLite logs and service_status tables; JSON responses and dashboard",
            ],
        ], [54 * mm, 62 * mm, 58 * mm]),
        p("Request and monitoring flow", "SubheadX"),
    ]
    story += bullets([
        "A client sends a request to the Go HTTP server.",
        "The log-ingestion route authenticates and validates the payload before writing a record.",
        "A background loop sends HTTP GET probes to configured targets and updates each service status.",
        "Read endpoints query persisted records and return JSON for the API client or dashboard.",
        "The dashboard refreshes its data periodically without blocking the server routes.",
    ])
    story += [
        p("Concurrency and persistence", "SubheadX"),
        p(
            "HTTP handlers serve requests while a background goroutine performs "
            "periodic checks. SQLite is embedded; the connection pool is limited "
            "to one open connection to keep access straightforward for the "
            "single-instance capstone. The database is created and its tables "
            "initialized at startup."
        ),
        PageBreak(),
    ]

    story += section(6, "Technology and Data Design", "Selected stack and records")
    story += [
        grid([
            ["Area", "Selection", "Design reason"],
            ["Language / HTTP", "Go, net/http", "Compact server with standard HTTP handlers and goroutines"],
            ["Storage", "SQLite using modernc.org/sqlite", "Embedded persistence without a separate database server"],
            ["Interface", "HTML, CSS, JavaScript", "Dashboard served by the application"],
            ["Packaging", "Dockerfile", "Repeatable local container build"],
        ], [35 * mm, 56 * mm, 83 * mm]),
        p("Data model", "SubheadX"),
        grid([
            ["Table", "Fields", "Purpose"],
            ["logs", "id, service, level, message, timestamp", "Persist accepted service log events"],
            ["service_status", "service_name, status, last_checked", "Keep the latest measured state for each configured service"],
        ], [37 * mm, 71 * mm, 66 * mm]),
        p(
            "Configuration is designed to use environment variables for the "
            "listen port, database path, API key, health interval, and target "
            "service URLs. This keeps local runtime choices outside source code."
        ),
        PageBreak(),
    ]

    story += section(7, "API and Health-Check Design", "Contracts and acceptance criteria")
    story += [
        grid([
            ["Route", "Method", "Access", "Purpose"],
            ["/api/logs", "POST", "API key", "Validate and persist a log event"],
            ["/api/logs", "GET", "Public", "Return up to 500 latest log records"],
            ["/api/health", "GET", "Public", "Return persisted service status and check time"],
            ["/api/stats", "GET", "Public", "Return total and level counts plus engine status"],
        ], [39 * mm, 24 * mm, 33 * mm, 78 * mm]),
        p("Probe behavior and acceptance", "SubheadX"),
    ]
    story += bullets([
        "Probe each configured URL on a recurring interval and apply a bounded HTTP timeout.",
        "Treat HTTP 200-399 as UP; treat HTTP errors, status 400+, and request failures as DOWN.",
        "Persist service identity, status, and timestamp after each check.",
        "Acceptance: valid authenticated log input is stored; invalid input is rejected; health status changes reflect probe results; read routes return expected JSON; dashboard shows current data.",
    ])
    story += [
        box(
            "PHASE I DESIGN BASELINE",
            "The seven sections define the planned need, scope, delivery approach, "
            "architecture, data structures, endpoint contracts, and measurable behavior for implementation.",
        )
    ]
    return make_pdf(
        "GoPulse_Phase_I_Project_Planning_and_Design.pdf",
        "GoPulse - Phase I Project Planning and Design",
        "GOPULSE | PHASE I - PROJECT PLANNING AND DESIGN",
        story,
        7,
    )


def build_phase_two():
    story = cover(
        "Phase II",
        "Implementation and Intermediate Progress",
        "GoPulse: Microservice Monitoring System",
        "Implementation snapshot, working repository, verified core behaviors, "
        "and a repeatable intermediate demonstration.",
        6,
    )
    story += section(1, "Progress Snapshot", "What has been implemented")
    story += [
        p(
            "The current repository contains the GoPulse application, automated "
            "tests, Docker build definition, setup documentation, a capstone "
            "presentation, and the final report. The implemented prototype "
            "includes authenticated log writes, persistent SQLite records, "
            "configurable HTTP health checks, JSON read endpoints, statistics, "
            "and a browser dashboard."
        ),
        p("Project repository", "SubheadX"),
        p(repository_link()),
        p("Repository URL: " + repository_link()),
        p("Repository contents", "SubheadX"),
        grid([
            ["Path", "Role"],
            ["code/main.go", "Startup, configuration, routes, database initialization"],
            ["code/handlers.go", "Log ingestion, reads, health and statistics endpoints"],
            ["code/health.go", "Periodic HTTP probes and persisted status updates"],
            ["code/dashboard.go", "Embedded dashboard"],
            ["code/main_test.go", "HTTP handler, validation, health and stats tests"],
            ["code/Dockerfile and README.md", "Container packaging and run/configuration instructions"],
        ], [54 * mm, 120 * mm]),
        box(
            "CURRENT VERIFICATION",
            "The Go test suite was run from the code module during preparation "
            "of this phase document: go test ./... completed successfully.",
        ),
        PageBreak(),
    ]

    story += section(2, "Implemented Service Paths", "From request to stored result")
    story += [
        p(
            "The application initializes its SQLite schema at startup, registers "
            "the dashboard and API routes, and starts a background checker "
            "alongside the HTTP server. Runtime settings can be supplied through "
            "GOPULSE_PORT, GOPULSE_DB_PATH, GOPULSE_API_KEY, "
            "GOPULSE_HEALTH_INTERVAL, and GOPULSE_HEALTH_SERVICES."
        ),
        grid([
            ["Path", "Implemented behavior"],
            ["/api/logs (POST)", "Requires API key; validates JSON and level; persists accepted event."],
            ["/api/logs (GET)", "Returns recent entries ordered newest first, capped at 500."],
            ["/api/health (GET)", "Returns the latest persisted service statuses."],
            ["/api/stats (GET)", "Returns log counts, monitored service count, and OPTIMAL/DEGRADED state."],
            ["/ (GET)", "Serves the operations dashboard."],
        ], [48 * mm, 126 * mm]),
        p(
            "Data is stored in logs and service_status tables. SQL placeholders "
            "are used for write values; the SQLite connection pool is restricted "
            "to one open connection."
        ),
        PageBreak(),
    ]

    story += section(3, "Monitoring and Dashboard", "Status collection and presentation")
    story += [
        p(
            "The health-check loop runs immediately at startup and then at the "
            "configured interval (five seconds by default). Each target is "
            "queried using HTTP GET; 200-399 is considered UP. Other status "
            "codes or request errors are recorded as DOWN. The configured HTTP "
            "client uses a two-second timeout."
        ),
        p(
            "Default target names are auth-service, payment-gateway, "
            "order-processor, and notification-service, with localhost ports "
            "8081-8084. These targets can be replaced using "
            "GOPULSE_HEALTH_SERVICES."
        ),
        p("Dashboard evidence", "SubheadX"),
    ]
    screenshot = REPORT_DIR / "gopulse_dashboard.png"
    if screenshot.exists():
        image = Image(str(screenshot), width=86 * mm, height=119 * mm)
        image.hAlign = "CENTER"
        story += [
            image,
            p(
                "Repository-provided dashboard screenshot. Displayed values are "
                "a captured example and are not represented as a live deployment.",
                "SmallX",
            ),
        ]
    else:
        story.append(box(
            "DASHBOARD CAPABILITIES",
            "Displays log/error/warning counts, monitored-service status, and "
            "recent log entries with periodic refresh.",
        ))
    story.append(PageBreak())

    story += section(4, "Testing and Progress Evidence", "Automated checks and observed state")
    story += [
        p(
            "The automated Go tests cover the central paths shown below. The "
            "current run from the code module passed: go test ./... -> "
            "ok gopulse (cached)."
        ),
        grid([
            ["Test", "Evidence from test suite"],
            ["Authentication", "Log write without API key is rejected."],
            ["Ingestion and listing", "Valid API-key-protected log is created and returned."],
            ["Input validation", "Missing service, invalid level, and malformed JSON are rejected."],
            ["Health checker", "An HTTP test server response is reflected as UP and exposed through the health route."],
            ["Statistics", "INFO, WARN, and ERROR totals are returned correctly."],
        ], [47 * mm, 127 * mm]),
        p(
            "The test suite uses temporary databases and httptest servers, which "
            "keeps the tests independent of the demonstration database and external services."
        ),
        box(
            "NOT CLAIMED",
            "A hosted cloud deployment, CI pipeline, Kubernetes setup, or "
            "publication to a container registry is not present in the repository evidence.",
        ),
        PageBreak(),
    ]

    story += section(5, "Intermediate Demonstration", "A concise progress walkthrough")
    story += [
        p(
            "Use the local repository as the Phase II demonstration target. Run "
            "commands from the code directory and use a temporary demonstration "
            "API key rather than publishing a real credential."
        ),
        grid([
            ["Step", "Action", "Expected evidence"],
            ["1", "Run go test ./...", "Test package passes"],
            ["2", "Set GOPULSE_API_KEY and optional GOPULSE_HEALTH_SERVICES", "Runtime configuration is explicit"],
            ["3", "Run go run .", "Server listens on localhost:8080"],
            ["4", "Open http://localhost:8080/", "Dashboard renders"],
            ["5", "POST a valid log with X-API-Key", "HTTP 201; new event is persisted"],
            ["6", "Open /api/logs, /api/health, /api/stats", "JSON routes expose saved and measured data"],
        ], [12 * mm, 82 * mm, 80 * mm]),
        p("Example request", "SubheadX"),
        p(
            "POST /api/logs with JSON fields service, level, message and the "
            "configured X-API-Key header. Use INFO, WARN, or ERROR."
        ),
        p("Repository", "SubheadX"),
        p(repository_link()),
        box(
            "PHASE II HANDOFF",
            "The repository is the implementation artifact. The final phase "
            "should repeat the tests, run the live local demo, explain known "
            "limitations, and use the viva prompts in the Phase III document.",
        ),
        PageBreak(),
    ]

    story += section(6, "Next Milestones and Risks", "What remains for final delivery")
    story += [
        grid([
            ["Work item", "Action before final demonstration"],
            ["Repeatable setup", "Follow the README from a clean terminal; verify database path and port."],
            ["Demo data", "Use a fresh database or clearly identify existing records before presenting counts."],
            ["Service targets", "Use local mock targets where possible; explain unreachable defaults as DOWN."],
            ["Credential hygiene", "Use a one-time demo API key and do not commit secrets."],
            ["Presentation", "Walk through one valid log, one rejected request, one health response, and the tests."],
        ], [43 * mm, 131 * mm]),
        p("Repository URL for Phase II submission", "SubheadX"),
        p(repository_link()),
        p(
            "The verification recorded here is limited to the successful Go "
            "test run. Container execution and any hosted endpoint should only "
            "be reported if independently run and observed."
        ),
    ]
    return make_pdf(
        "GoPulse_Phase_II_Implementation_and_Progress.pdf",
        "GoPulse - Phase II Implementation and Intermediate Progress",
        "GOPULSE | PHASE II - IMPLEMENTATION AND PROGRESS",
        story,
        6,
    )


def build_phase_three():
    story = cover(
        "Phase III",
        "Final Deliverable",
        "Live Demo, Testing, Viva and Repository",
        "Final hand-in runbook and evidence checklist. The repository currently "
        "supports a local live demo; no public hosted URL is claimed.",
        5,
    )
    story += section(1, "Final Deliverables", "Application and repository")
    story += [
        p(
            "The final project artifact is the GoPulse source repository, "
            "including the Go application, tests, Dockerfile, and usage "
            "documentation. The demonstration described here runs locally; it "
            "is not a claim that the service is deployed to a public hosting provider."
        ),
        p("GitHub repository", "SubheadX"),
        p(repository_link()),
        p("Local launch", "SubheadX"),
        p(
            "From the repository code directory, run go test ./... and then "
            "go run . Open http://localhost:8080/ in a browser. Configure "
            "GOPULSE_API_KEY and GOPULSE_HEALTH_SERVICES as appropriate for the demonstration."
        ),
        p("Deliverable checklist", "SubheadX"),
    ]
    story += bullets([
        "Source code and README in the repository.",
        "Automated Go test suite; latest run for this report passed.",
        "Local API and dashboard walkthrough.",
        "Phase I planning/design and Phase II implementation/progress PDFs.",
        "Viva explanation of design choices, test evidence, and limitations.",
    ])
    story += [
        box(
            "LIVE DEMO ACCESS",
            "Local URL: http://localhost:8080/ after starting the application. "
            "No public live URL is included because a hosted deployment was not "
            "found in the repository.",
        ),
        PageBreak(),
    ]

    story += section(2, "Testing Summary", "Executed verification and coverage")
    story += [
        p(
            "Executed during preparation: go test ./... from the code module -> "
            "ok gopulse (cached). The test suite uses temporary SQLite databases "
            "and local HTTP test servers."
        ),
        grid([
            ["Area", "Tested behavior"],
            ["Access control", "Missing API key on POST /api/logs returns unauthorized."],
            ["Log lifecycle", "Authenticated valid log is created and can be listed."],
            ["Validation", "Malformed JSON, missing required service, and unsupported level are rejected."],
            ["Health probe", "A local test server response is stored and reported as UP."],
            ["Statistics", "Log totals and INFO/WARN/ERROR counts are calculated."],
        ], [43 * mm, 131 * mm]),
        p("Manual demo checks to perform at presentation", "SubheadX"),
    ]
    story += bullets([
        "Confirm the dashboard loads and shows the current environment data.",
        "Submit one valid authenticated log and confirm it appears in the list/count.",
        "Submit a malformed or invalid-level log and confirm the API rejects it.",
        "Read health and statistics JSON; explain that health means HTTP reachability, not deep dependency health.",
    ])
    story += [
        box(
            "TEST SCOPE",
            "The executed automated test command is verified. Container runtime "
            "and public deployment are not claimed as tested in this document.",
        ),
        PageBreak(),
    ]

    story += section(3, "Live Demo Runbook", "Suggested final presentation sequence")
    story += [
        grid([
            ["Order", "Demo action", "Talk track / expected result"],
            ["1", "Run go test ./...", "Show the test command and successful package result."],
            ["2", "Start with go run .", "Explain configuration and startup-created SQLite tables."],
            ["3", "Open http://localhost:8080/", "Show log totals, service status, and recent entries."],
            ["4", "POST a valid INFO event with X-API-Key", "Explain authentication, validation, timestamp, and persistence."],
            ["5", "Refresh dashboard and inspect /api/logs", "Show the newly stored event."],
            ["6", "Inspect /api/health and /api/stats", "Explain measured status, counts, and engine state."],
            ["7", "Discuss one limitation and one next step", "State the scope boundary and a realistic improvement."],
        ], [13 * mm, 70 * mm, 91 * mm]),
        p(
            "If demo targets are unavailable, explain that the default services "
            "are separate localhost endpoints and therefore show DOWN when those "
            "services are not running. A local mock target can be configured for a controlled UP result."
        ),
        PageBreak(),
    ]

    story += section(4, "Viva Preparation", "Questions and concise talking points")
    story += [
        grid([
            ["Question", "Talking point"],
            ["Why Go?", "The standard library provides HTTP handling and goroutines; the project uses these to build a compact service and periodic checker."],
            ["Why SQLite?", "It provides persistent relational storage without a separate server, suitable for a single-instance prototype."],
            ["How is log input protected?", "The write route requires X-API-Key or Bearer token and validates JSON fields and severity."],
            ["How is health determined?", "A periodic HTTP GET; responses 200-399 are UP and failures or 400+ are DOWN. This is reachability, not deep health."],
            ["What persists?", "Log events and the latest service status/check timestamp are stored in SQLite."],
            ["What would you improve?", "Stronger identity/secret management, deeper health checks, historical visualization, and CI/CD or hosted deployment."],
        ], [53 * mm, 121 * mm]),
        p(
            "Be ready to distinguish implemented behavior from future scope. "
            "Do not describe cloud hosting, CI/CD, role-based authorization, or "
            "dependency-level health probes as completed."
        ),
        PageBreak(),
    ]

    story += section(5, "Final Acceptance Checklist", "Before submitting or presenting")
    story += bullets([
        "Repository link opens and contains the code, tests, and setup instructions.",
        "Run go test ./... from the code directory and retain the actual output for the viva.",
        "Start the app locally and confirm the dashboard and JSON routes respond.",
        "Demonstrate one accepted and one rejected log request without exposing a persistent secret.",
        "Explain how a health result is produced and what it does not prove.",
        "Have the three phase PDFs available separately for submission.",
        "Clearly label the demo as local unless a real hosted deployment is completed and verified.",
    ])
    story += [
        p("Repository URL", "SubheadX"),
        p(repository_link()),
        p("Setup reference", "SubheadX"),
        p(
            "See code/README.md in the repository for environment variables, "
            "API examples, Docker commands, and test commands."
        ),
        box(
            "FINAL STATUS",
            "GoPulse source and local demonstration are available in the linked "
            "repository. The Go test suite passed in this workspace; public hosting is not asserted.",
        ),
    ]
    return make_pdf(
        "GoPulse_Phase_III_Final_Demo_Testing_and_Viva.pdf",
        "GoPulse - Phase III Final Demo, Testing, Viva and Repository",
        "GOPULSE | PHASE III - FINAL DEMO, TESTING AND VIVA",
        story,
        5,
    )


if __name__ == "__main__":
    outputs = [build_phase_one(), build_phase_two(), build_phase_three()]
    for output in outputs[1:]:
        reader = PdfReader(str(output))
        page_text = "\n".join(page.extract_text() or "" for page in reader.pages)
        if "https://github.com/ujjwalrawat2512/gopulse" not in page_text:
            raise RuntimeError(f"Repository URL missing from {output.name}")

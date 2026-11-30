from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak,
    Image, KeepTogether
)
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfgen import canvas
import os
from pathlib import Path


REPORT_DIR = Path(__file__).resolve().parent
OUT = str(REPORT_DIR / "GoPulse_Capstone_Final_Report.pdf")
DOWNLOAD = str(Path.home() / "Downloads" / "GoPulse_Capstone_Final_Report.pdf")
DASHBOARD = str(REPORT_DIR / "gopulse_dashboard.png")

NAVY = colors.HexColor("#17324D")
BLUE = colors.HexColor("#2563EB")
CYAN = colors.HexColor("#38BDF8")
LIGHT_BLUE = colors.HexColor("#EEF5FF")
LIGHT_GREY = colors.HexColor("#F7F9FC")
DARK = colors.HexColor("#263648")
TABLE_HEADER = colors.HexColor("#EAF2FC")
GREEN = colors.HexColor("#16A34A")
RED = colors.HexColor("#DC2626")
AMBER = colors.HexColor("#D97706")
WHITE = colors.white

PAGE_W, PAGE_H = A4


def register_fonts():
    regular = r"C:\Windows\Fonts\arial.ttf"
    bold = r"C:\Windows\Fonts\arialbd.ttf"
    if os.path.exists(regular) and os.path.exists(bold):
        pdfmetrics.registerFont(TTFont("Arial", regular))
        pdfmetrics.registerFont(TTFont("Arial-Bold", bold))
        pdfmetrics.registerFontFamily(
            "Arial", normal="Arial", bold="Arial-Bold",
            italic="Arial", boldItalic="Arial-Bold"
        )
        return "Arial"
    return "Helvetica"


FONT = register_fonts()


styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="CoverTitle", fontName="Arial-Bold" if FONT == "Arial" else FONT,
    fontSize=30, leading=32, textColor=NAVY, alignment=TA_LEFT,
    spaceAfter=3*mm
))
styles.add(ParagraphStyle(
    name="CoverSub", fontName=FONT, fontSize=15, leading=20,
    textColor=DARK, alignment=TA_LEFT
))
styles.add(ParagraphStyle(
    name="H1x", fontName="Arial-Bold" if FONT == "Arial" else FONT,
    fontSize=20, leading=24, textColor=NAVY, spaceAfter=2*mm
))
styles.add(ParagraphStyle(
    name="H2x", fontName="Arial-Bold" if FONT == "Arial" else FONT,
    fontSize=11, leading=14, textColor=NAVY, spaceBefore=2.5*mm, spaceAfter=1.5*mm
))
styles.add(ParagraphStyle(
    name="Bodyx", fontName=FONT, fontSize=10.5, leading=14.5,
    textColor=DARK, spaceAfter=2.5*mm
))
styles.add(ParagraphStyle(
    name="Smallx", fontName=FONT, fontSize=9, leading=12,
    textColor=DARK
))
styles.add(ParagraphStyle(
    name="Bulletx", fontName=FONT, fontSize=10.5, leading=14.5,
    textColor=DARK, leftIndent=5*mm, firstLineIndent=-3*mm,
    bulletIndent=0, spaceAfter=1.2*mm
))
styles.add(ParagraphStyle(
    name="Codex", fontName="Courier", fontSize=8.5, leading=11,
    textColor=DARK, backColor=LIGHT_GREY, borderPadding=5,
    borderColor=colors.HexColor("#CBD5E1"), borderWidth=0.5
))
styles.add(ParagraphStyle(
    name="Eyebrow", fontName="Arial-Bold" if FONT == "Arial" else FONT,
    fontSize=8.5, leading=11, textColor=BLUE, spaceAfter=1.5*mm
))
styles.add(ParagraphStyle(
    name="CoverKicker", fontName="Arial-Bold" if FONT == "Arial" else FONT,
    fontSize=8.5, leading=11, textColor=BLUE, spaceAfter=4*mm
))
styles.add(ParagraphStyle(
    name="CoverMeta", fontName=FONT, fontSize=11.5, leading=15,
    textColor=DARK
))


def P(text, style="Bodyx"):
    return Paragraph(text, styles[style])


def bullet(text):
    return P("&#8226;&nbsp;&nbsp;" + text, "Bulletx")


def header_footer(canv: canvas.Canvas, doc):
    page = canv.getPageNumber()
    canv.saveState()
    if page == 1:
        canv.setFillColor(LIGHT_BLUE)
        canv.rect(12*mm, 12*mm, PAGE_W - 24*mm, PAGE_H - 24*mm, fill=1, stroke=0)
        canv.setFillColor(BLUE)
        canv.rect(12*mm, 12*mm, 2.2*mm, PAGE_H - 24*mm, fill=1, stroke=0)
    canv.setFillColor(colors.HexColor("#64748B"))
    canv.setFont(FONT, 9)
    canv.drawRightString(PAGE_W - 18*mm, 10*mm, f"Page {page} of 14")
    canv.restoreState()


def section_title(number, title, display_title=None):
    rule = Table([[""]], colWidths=[174*mm], rowHeights=[0.6*mm])
    rule.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#D7E5F5"))]))
    return [
        P(f"{number} &middot; {title.upper()}", "Eyebrow"),
        P(display_title or title, "H1x"),
        rule,
        Spacer(1, 4*mm),
    ]


def info_box(title, lines, width=174*mm):
    data = [[P(title, "H2x")]]
    for line in lines:
        data.append([bullet(line)])
    t = Table(data, colWidths=[width], hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), LIGHT_BLUE),
        ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#BFDBFE")),
        ("LEFTPADDING", (0, 0), (-1, -1), 5*mm),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5*mm),
        ("TOPPADDING", (0, 0), (-1, 0), 2*mm),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2*mm),
    ]))
    return t


doc = SimpleDocTemplate(
    OUT, pagesize=A4,
    rightMargin=18*mm, leftMargin=18*mm,
    topMargin=24*mm, bottomMargin=18*mm,
    title="GoPulse Capstone Final Report",
    author="Ujjwal Singh Rawat"
)

story = []

# 1 Cover
story += [Spacer(1, 16*mm)]
story.append(P("NEW AGE OF PROGRAMMING LANGUAGES  ·  B.TECH CSE  ·  SECTION C", "CoverKicker"))
story.append(P("GoPulse: Microservice<br/>Monitoring System", "CoverTitle"))
story.append(P("Capstone Project Final Report", "CoverSub"))
story += [Spacer(1, 90*mm)]
details = [
    [P("Name", "Smallx"), P("UJJWAL SINGH RAWAT", "CoverMeta")],
    [P("Roll No.", "Smallx"), P("2301010154", "CoverMeta")],
    [P("Subject", "Smallx"), P("New Age of Programming Languages (ENSP465)", "CoverMeta")],
    [P("Programme", "Smallx"), P("B.Tech CSE  ·  Section C", "CoverMeta")],
    [P("Project", "Smallx"), P("GoPulse - Microservice Monitoring and Log Management", "CoverMeta")],
    [P("Faculty Guide", "Smallx"), P("Dr. Hemraj Kumawat", "CoverMeta")],
    [P("Institution", "Smallx"), P("K.R. Mangalam University", "CoverMeta")],
    [P("Report date", "Smallx"), P("30 November 2026", "CoverMeta")],
]
tbl = Table(details, colWidths=[38*mm, 132*mm])
tbl.setStyle(TableStyle([
    ("LINEABOVE", (0,0), (-1,0), 0.7, colors.HexColor("#B7C7DA")),
    ("TOPPADDING", (0,0), (-1,-1), 1.4*mm),
    ("BOTTOMPADDING", (0,0), (-1,-1), 1.4*mm),
    ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
]))
story.append(tbl)
story.append(PageBreak())

# 2 document overview
story.append(P("DOCUMENT OVERVIEW", "Eyebrow"))
story.append(P("Table of contents", "H1x"))
toc = [
    ["Section", "Contents"],
    ["1. Project overview", "Purpose, requirements and scope"],
    ["2. Problem statement", "Monitoring needs and project requirements"],
    ["3. System architecture", "Components, data flow and concurrency"],
    ["4. Technology stack", "Go, SQLite, HTTP, dashboard and Docker"],
    ["5. Database design", "Persistent logs and service-health records"],
    ["6. REST API and authentication", "Endpoints, validation and API-key protection"],
    ["7. Health-check workflow", "Periodic HTTP checks and status decisions"],
    ["8. Dashboard implementation", "Live statistics, service health and recent logs"],
    ["9. Testing strategy", "Automated checks and verification results"],
    ["10. Docker and deployment", "Container build and persistent data volume"],
    ["11. Implementation evidence", "Observed API, dashboard and build behavior"],
    ["12. Limitations and future scope", "Current boundaries and recommended improvements"],
    ["13. Conclusion", "Summary and viva discussion points"],
]
t = Table([[P(cell, "Smallx") for cell in row] for row in toc],
          colWidths=[61*mm, 109*mm], repeatRows=1)
t.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), TABLE_HEADER),
    ("TEXTCOLOR", (0,0), (-1,0), NAVY),
    ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#CFD9E5")),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [WHITE, LIGHT_GREY]),
    ("VALIGN", (0,0), (-1,-1), "TOP"),
    ("LEFTPADDING", (0,0), (-1,-1), 3*mm),
    ("RIGHTPADDING", (0,0), (-1,-1), 3*mm),
    ("TOPPADDING", (0,0), (-1,-1), 2.5*mm),
    ("BOTTOMPADDING", (0,0), (-1,-1), 2.5*mm),
]))
story.append(t)
story.append(PageBreak())

# 1 project overview
story.extend(section_title("1", "Project Overview", "GoPulse Monitoring Platform"))
story.append(P(
    "<b>GoPulse</b> is a Go-based REST application for collecting service logs, "
    "checking service health, storing monitoring data, and presenting a live dashboard."
))
story.append(info_box("Problem Addressed", [
    "Multiple services can generate logs without one central monitoring view.",
    "A health status cannot be reliable if it is hard-coded as UP.",
    "Monitoring history is lost when an application is restarted.",
]))
story.append(P("Objectives", "H2x"))
for x in [
    "Provide secure log ingestion using API-key authentication.",
    "Store logs and health history in persistent SQLite storage.",
    "Perform real HTTP reachability checks on configured services.",
    "Display overall and service-level status through a responsive dashboard.",
    "Support repeatable setup through Docker and documented commands.",
]:
    story.append(bullet(x))
story.append(P("Scope and Evidence Boundary", "H2x"))
story.append(P(
    "This report describes features implemented and verified in the current GoPulse repository. "
    "Docker support is provided through a Dockerfile and runtime volume; Jenkins, GitHub Actions, "
    "cloud hosting, Kubernetes, or production-grade identity infrastructure are not claimed."
))
story.extend(section_title("2", "Problem Statement", "What the system is designed to solve"))
story.append(P(
    "Microservices are independently executed processes. Without centralized monitoring, operators "
    "cannot quickly determine whether a service is reachable, whether an error occurred, or whether "
    "the service state changed after a restart."
))
story.append(P("Functional Requirements", "H2x"))
for x in [
    "Accept structured log records from monitored services.",
    "Authenticate write operations while keeping operational reads public.",
    "Reject malformed JSON, unknown fields, missing values, and invalid levels.",
    "Check each configured service over HTTP and save the result.",
    "Present counts and recent records in a browser dashboard.",
]:
    story.append(bullet(x))
story.append(P("Non-Functional Requirements", "H2x"))
for x in [
    "Persistence across application restarts.",
    "Concurrent request handling using Go HTTP handlers.",
    "Safe database access with a serialized SQLite connection.",
    "Configurable port, database path, API key, health interval, and service URLs.",
    "Clear README and container setup.",
]:
    story.append(bullet(x))
story.append(PageBreak())

# 3 architecture
story.extend(section_title("3", "System Architecture", "How GoPulse components work together"))
arch = [
    [P("<b>Monitored Services</b>", "Smallx"), P("<b>GoPulse API</b>", "Smallx"), P("<b>Persistence</b>", "Smallx")],
    [P("Auth, payment, order,\nand notification services", "Smallx"),
     P("HTTP server / routes\nValidation / auth\nHealth loop / stats", "Smallx"),
     P("SQLite database\nlogs table\nservice_status table", "Smallx")],
]
t = Table(arch, colWidths=[55*mm, 64*mm, 55*mm], rowHeights=[10*mm, 32*mm])
t.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), TABLE_HEADER),
    ("TEXTCOLOR", (0,0), (-1,0), NAVY),
    ("ALIGN", (0,0), (-1,-1), "CENTER"),
    ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
    ("BOX", (0,0), (-1,-1), 0.8, colors.HexColor("#94A3B8")),
    ("INNERGRID", (0,0), (-1,-1), 0.4, colors.HexColor("#CBD5E1")),
]))
story.append(t)
story += [Spacer(1, 6*mm)]
story.append(P("Request and Health Flow", "H2x"))
story.append(P(
    "<b>1.</b> A client sends a JSON request to an HTTP route.<br/>"
    "<b>2.</b> Middleware-style API-key logic validates protected write operations.<br/>"
    "<b>3.</b> The handler validates the payload and executes a SQLite operation.<br/>"
    "<b>4.</b> A background goroutine probes configured URLs at the health interval.<br/>"
    "<b>5.</b> The dashboard retrieves JSON data and refreshes every three seconds."
))
story.append(P("Modular Source Layout", "H2x"))
story.append(P(
    "<b>main.go</b> configures startup and routes; "
    "<b>handlers.go</b> handles API input and output; "
    "<b>health.go</b> runs health checks; "
    "<b>dashboard.go</b> serves the UI; "
    "<b>main_test.go</b> contains automated tests."
))
story.append(PageBreak())

# 6 tech
story.extend(section_title("4", "Technology Stack", "A focused Go and SQLite stack"))
tech = [
    ["Area", "Technology", "Purpose"],
    ["Language", "Go 1.23 module floor", "HTTP, concurrency, validation, and data operations"],
    ["HTTP", "net/http", "REST server and routes"],
    ["Database", "SQLite via modernc.org/sqlite", "Embedded persistent storage"],
    ["Frontend", "HTML, CSS, JavaScript", "Live browser dashboard"],
    ["Authentication", "X-API-Key / Bearer token", "Protect log ingestion"],
    ["Testing", "Go testing package", "Unit and integration-style handler tests"],
    ["Packaging", "Docker / Alpine", "Build and runtime containerization"],
]
t = Table(tech, colWidths=[35*mm, 58*mm, 81*mm], repeatRows=1)
t.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), TABLE_HEADER),
    ("TEXTCOLOR", (0,0), (-1,0), NAVY),
    ("FONTNAME", (0,0), (-1,-1), FONT),
    ("FONTSIZE", (0,0), (-1,-1), 9),
    ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#CBD5E1")),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [WHITE, LIGHT_GREY]),
    ("VALIGN", (0,0), (-1,-1), "TOP"),
    ("TOPPADDING", (0,0), (-1,-1), 2.5*mm),
    ("BOTTOMPADDING", (0,0), (-1,-1), 2.5*mm),
]))
story.append(t)
story += [Spacer(1, 5*mm)]
story.append(P(
    "The standard library keeps the HTTP implementation simple and removes the need for a large "
    "web framework. The SQLite driver is pure Go, so the application can run without an external database server."
))
story.append(PageBreak())

# 7 database
story.extend(section_title("5", "Database Design", "Persistent logs and health records"))
story.append(P("The database is created and migrated automatically at startup.", "H2x"))
story.append(P("Table: logs", "H2x"))
story.append(Table([
    ["Column", "Type", "Purpose"],
    ["id", "INTEGER PRIMARY KEY", "Unique log record"],
    ["service", "TEXT", "Source service name"],
    ["level", "TEXT", "INFO, WARN, or ERROR"],
    ["message", "TEXT", "Human-readable event"],
    ["timestamp", "DATETIME", "Creation time"],
], colWidths=[40*mm, 45*mm, 89*mm]))
story[-1].setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), TABLE_HEADER), ("TEXTCOLOR", (0,0), (-1,0), NAVY),
    ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#CBD5E1")),
    ("FONTNAME", (0,0), (-1,-1), FONT), ("FONTSIZE", (0,0), (-1,-1), 9),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [WHITE, LIGHT_GREY]),
]))
story.append(P("Table: service_status", "H2x"))
story.append(Table([
    ["Column", "Type", "Purpose"],
    ["service_name", "TEXT PRIMARY KEY", "Configured service URL/name"],
    ["status", "TEXT", "UP or DOWN"],
    ["last_checked", "DATETIME", "Most recent probe time"],
], colWidths=[40*mm, 45*mm, 89*mm]))
story[-1].setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), TABLE_HEADER), ("TEXTCOLOR", (0,0), (-1,0), NAVY),
    ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#CBD5E1")),
    ("FONTNAME", (0,0), (-1,-1), FONT), ("FONTSIZE", (0,0), (-1,-1), 9),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [WHITE, LIGHT_GREY]),
]))
story.append(P(
    "<b>Concurrency decision:</b> <font name='Courier'>db.SetMaxOpenConns(1)</font> limits SQLite "
    "to one open database operation at a time. This is a simple safety choice for embedded SQLite."
))
story.append(PageBreak())

# 8 API
story.extend(section_title("6", "REST API and Authentication", "Authenticated writes, simple reads"))
api = [
    ["Endpoint", "Method", "Access", "Result"],
    ["POST /api/logs", "POST", "API key", "Insert a log record"],
    ["GET /api/logs", "GET", "Public", "List recent logs"],
    ["GET /api/health", "GET", "Public", "List service states"],
    ["GET /api/stats", "GET", "Public", "Log and service counts"],
]
t = Table(api, colWidths=[53*mm, 25*mm, 35*mm, 61*mm], repeatRows=1)
t.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), TABLE_HEADER), ("TEXTCOLOR", (0,0), (-1,0), NAVY),
    ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#CBD5E1")),
    ("FONTNAME", (0,0), (-1,-1), FONT), ("FONTSIZE", (0,0), (-1,-1), 9),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [WHITE, LIGHT_GREY]),
]))
story += [Spacer(1, 4*mm), P("Write Authentication", "H2x")]
story.append(P(
    "A client may send <font name='Courier'>X-API-Key: gopulse-demo-key</font> or "
    "<font name='Courier'>Authorization: Bearer gopulse-demo-key</font>. "
    "The key is configurable using <font name='Courier'>GOPULSE_API_KEY</font>."
))
story.append(P("JSON Validation", "H2x"))
for x in [
    "Unknown fields are rejected.",
    "service and message are required.",
    "level must be INFO, WARN, or ERROR.",
    "Malformed or multiple JSON values are rejected.",
]:
    story.append(bullet(x))
story.append(P(
    "<b>Example:</b>",
))
story.append(P(
    "POST /api/logs<br/>"
    "<font name='Courier'>{\"service\":\"auth-service\",\"level\":\"INFO\",\"message\":\"Login successful\"}</font>",
    "Codex"
))
story.append(PageBreak())

# 9 health
story.extend(section_title("7", "Health-Check Workflow", "Periodic HTTP reachability probes"))
story.append(P(
    "The health-check loop starts immediately and repeats every five seconds by default. "
    "The interval is controlled by <font name='Courier'>GOPULSE_HEALTH_INTERVAL</font>, and service "
    "URLs are supplied through <font name='Courier'>GOPULSE_HEALTH_SERVICES</font>."
))
story.append(P("Probe Decision", "H2x"))
health_steps = [
    ["1", "Send an HTTP GET request."],
    ["2", "Apply a two-second timeout."],
    ["3", "Mark 200-399 as UP."],
    ["4", "Mark 400+ or request failure as DOWN."],
    ["5", "Write service name, status, and timestamp to SQLite."],
]
t = Table([[P(a, "H2x"), P(b, "Bodyx")] for a,b in health_steps], colWidths=[15*mm, 159*mm])
t.setStyle(TableStyle([
    ("LINEBELOW", (0,0), (-1,-1), 0.25, colors.HexColor("#E2E8F0")),
    ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
]))
story.append(t)
story.append(P("Configured Default Targets", "H2x"))
for x in ["http://localhost:8081 - auth-service",
          "http://localhost:8082 - payment-gateway",
          "http://localhost:8083 - order-processor",
          "http://localhost:8084 - notification-service"]:
    story.append(bullet(x))
story.append(P(
    "<b>Definition:</b> this implementation checks HTTP reachability and status response. It does not "
    "inspect CPU, memory, database dependencies, queue depth, or deep business transactions."
))
story.append(PageBreak())

# 10 dashboard
story.extend(section_title("8", "Dashboard Implementation", "A live operations view"))
story.append(P(
    "The dashboard is served from <font name='Courier'>/</font> and is written inside the Go application "
    "as embedded HTML, CSS, and JavaScript."
))
if os.path.exists(DASHBOARD):
    im = Image(DASHBOARD, width=112*mm, height=154.4*mm)
    im.hAlign = "CENTER"
    story.append(im)
    story.append(P(
        "<b>Verified view:</b> the live dashboard showed 3 total logs, 0 errors, 0 warnings, "
        "4 monitored services, one UP service, and three DOWN services at the time of capture.",
        "Smallx"
    ))
else:
    story.append(info_box("Dashboard Capabilities", [
        "Overall log, error, warning, and service counts.",
        "A live service-health table.",
        "A recent-log table.",
        "Automatic refresh every three seconds.",
    ]))
story.append(PageBreak())

# 11 tests
story.extend(section_title("9", "Testing Strategy", "Core behaviors under test"))
tests = [
    ["Test Area", "Verified Behavior"],
    ["Unauthorized log ingestion", "Missing or invalid API key is rejected"],
    ["Valid log insertion", "Accepted log is stored and listed"],
    ["Invalid JSON", "Malformed payload is rejected"],
    ["Invalid log level", "Only INFO, WARN, ERROR are accepted"],
    ["Health status", "HTTP probe stores a service state"],
    ["Statistics", "Counts and service totals are calculated"],
]
t = Table(tests, colWidths=[58*mm, 116*mm], repeatRows=1)
t.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), TABLE_HEADER), ("TEXTCOLOR", (0,0), (-1,0), NAVY),
    ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#CBD5E1")),
    ("FONTNAME", (0,0), (-1,-1), FONT), ("FONTSIZE", (0,0), (-1,-1), 9),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [WHITE, LIGHT_GREY]),
]))
story += [Spacer(1, 5*mm)]
story.append(P("Verification Commands", "H2x"))
story.append(P(
    "<font name='Courier'>go test ./...<br/>go build -o gopulse.exe .<br/>"
    "go run .<br/>Invoke-RestMethod http://localhost:8080/api/stats</font>",
    "Codex"
))
story.append(P(
    "A normal test run passed in the project environment. "
    "Windows Application Control later blocked the launch of a temporary test executable in "
    "<font name='Courier'>go test -v ./...</font>; this is an environment-policy issue, not a reported assertion failure."
))
story.append(PageBreak())

# 12 Docker
story.extend(section_title("10", "Docker and Deployment", "A portable local runtime"))
story.append(P(
    "The repository contains a Dockerfile that builds the Go binary and runs it on an Alpine-based "
    "runtime image. The runtime database is configured at <font name='Courier'>/data/gopulse.db</font>, "
    "allowing a Docker volume to persist SQLite data."
))
story.append(P("Container Configuration", "H2x"))
for x in [
    "GOPULSE_PORT defaults to 8080.",
    "GOPULSE_DB_PATH defaults to /data/gopulse.db.",
    "GOPULSE_API_KEY must be overridden for non-demo use.",
    "A volume should be mounted at /data.",
]:
    story.append(bullet(x))
story.append(P("Example Commands", "H2x"))
story.append(P(
    "<font name='Courier'>docker build -t gopulse .<br/>"
    "docker run -d -p 8080:8080 -v gopulse-data:/data gopulse</font>",
    "Codex"
))
story.append(P(
    "Deployment is local/container based. The report does not claim an observed cloud deployment, "
    "CI pipeline, container registry publication, or Kubernetes cluster."
))
story.append(PageBreak())

# 13 evidence
story.extend(section_title("11", "Implementation Evidence", "Observed behavior in GoPulse"))
evidence = [
    ["Evidence", "Observed Result"],
    ["Dashboard", "HTTP 200 and live browser rendering"],
    ["GET /api/logs", "Returned recent log records as JSON"],
    ["GET /api/health", "Returned UP/DOWN service states"],
    ["GET /api/stats", "Returned log, error, warning, and service counts"],
    ["POST /api/logs", "Created and persisted log records"],
    ["Build", "gopulse.exe was generated successfully"],
]
t = Table(evidence, colWidths=[55*mm, 119*mm], repeatRows=1)
t.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), TABLE_HEADER), ("TEXTCOLOR", (0,0), (-1,0), NAVY),
    ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#CBD5E1")),
    ("FONTNAME", (0,0), (-1,-1), FONT), ("FONTSIZE", (0,0), (-1,-1), 9),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [WHITE, LIGHT_GREY]),
]))
story += [Spacer(1, 5*mm)]
story.append(P("Viva Demonstration Sequence", "H2x"))
for x in [
    "Start the server using go run .",
    "Open http://localhost:8080/.",
    "Post an authenticated INFO log.",
    "Refresh the dashboard and show the updated count.",
    "Open /api/health and /api/stats.",
    "Explain one UP and one DOWN health result.",
]:
    story.append(bullet(x))
story.append(PageBreak())

# 14 limitations
story.extend(section_title("12", "Limitations and Future Scope", "Current boundaries and next steps"))
story.append(P("Current Limitations", "H2x"))
for x in [
    "API-key authentication is demonstration-level and not a full identity system.",
    "Health checks measure HTTP reachability, not internal application dependencies.",
    "No role-based authorization is implemented.",
    "The dashboard has no historical charts or advanced filtering.",
    "Docker is supported, but CI/CD automation and hosted deployment are not present.",
]:
    story.append(bullet(x))
story.append(P("Recommended Future Work", "H2x"))
for x in [
    "Add role-based access and secure token issuance.",
    "Add deeper probes for database, cache, queue, and dependency health.",
    "Add Grafana/Prometheus-style metrics or OpenTelemetry tracing.",
    "Add Docker Compose and automated healthcheck configuration.",
    "Add GitHub Actions for build, test, lint, and image publication.",
]:
    story.append(bullet(x))
story.append(info_box("Capstone Standard Assessment", [
    "Implemented in Go, one of the languages relevant to ENSP465.",
    "Demonstrates independent design, REST implementation, persistence, concurrency, testing, and container support.",
    "This is a strong capstone prototype, while production readiness would require stronger security and full observability.",
]))
story.append(PageBreak())

# 15 conclusion and refs
story.extend(section_title("13", "Conclusion", "A practical Go capstone prototype"))
story.append(P(
    "GoPulse demonstrates how the Go standard library can be used to build a practical microservice "
    "monitoring application. The project combines REST API design, JSON validation, API-key protection, "
    "SQLite persistence, HTTP health checks, and a live browser interface."
))
story.append(P(
    "It also demonstrates real software engineering improvements over a basic in-memory program: "
    "state survives restarts, health status is measured rather than hard-coded, tests cover core behavior, "
    "configuration is externalized, and Docker packaging is included."
))
story.append(P("Key Viva Points", "H2x"))
for x in [
    "Why Go: standard HTTP support, clear concurrency primitives, and fast executable builds.",
    "Why SQLite: embedded, persistent, and suitable for a single-instance prototype.",
    "Why a background goroutine: health checks run without blocking API requests.",
    "Why validation matters: prevents unsafe or inconsistent log data.",
    "Main limitation: health checks are reachability checks, not full dependency diagnostics.",
]:
    story.append(bullet(x))
story.append(P("References", "H2x"))
refs = [
    "Go documentation: https://go.dev/doc/",
    "Go net/http package: https://pkg.go.dev/net/http",
    "SQLite documentation: https://www.sqlite.org/docs.html",
    "Modernc SQLite Go driver: https://pkg.go.dev/modernc.org/sqlite",
    "Docker documentation: https://docs.docker.com/",
]
for r in refs:
    story.append(P(r, "Smallx"))

doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)

os.makedirs(os.path.dirname(DOWNLOAD), exist_ok=True)
import shutil
shutil.copy2(OUT, DOWNLOAD)
print(OUT)
print(DOWNLOAD)

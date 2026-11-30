"""Chapter text of the final report, written in the layout of the approved sample report
(continuous chapters separated by a rule, numbered lists with bold labels, simple grid tables,
bold figure captions above framed diagrams).

Every number comes from the code (file named in the audit notes) or from the test runs of
30 Nov 2026. Block types are rendered by build_final.py.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
PNG = HERE / "png"
CODE = HERE / "code"
IMG = ROOT / "docs" / "report" / "img"
SCREENS = HERE / "screens"


TEAM = ROOT / "synopsis_screenshots" / "latest_with_pictures"


def team_crops():
    """Crops of the screenshots captured on 25 Nov 2026 from the team's local run with their Supabase database
    (synopsis_screenshots/latest_with_pictures, see _index.txt)."""
    from PIL import Image
    SCREENS.mkdir(exist_ok=True)
    spec = {"register": ("01_reader_registration_modal.png", (480, 270, 960, 630)),
            "home": ("03_home_above_fold.png", None),
            "search": ("17_search_query_vaibhav_sooryavanshi.png", (0, 0, 1440, 1250)),
            "moderate": ("19_search_filter_moderate_risk.png", (0, 280, 1440, 1300)),
            "verify": ("21_search_needs_verification.png", (0, 280, 1440, 1300)),
            "compare": ("24_compare_cross_source.png", (0, 280, 1440, 1500)),
            "article": ("13_article_detail_top.png", None),
            "external": ("22_external_search_article.png", None),
            "credibility": ("14_article_detail_full.png", (60, 1270, 1400, 1720)),
            "analysis": ("14_article_detail_full.png", (90, 1950, 1360, 2620)),
            "m_home": ("26_mobile_home.png", (0, 0, 780, 1300)),
            "m_article": ("27_mobile_article.png", (0, 0, 780, 1300)),
            "m_search": ("28_mobile_search.png", (0, 0, 780, 1300))}
    out = {}
    for k, (f, box) in spec.items():
        im = Image.open(TEAM / f).convert("RGB")
        if box:
            im = im.crop(box)
        p = SCREENS / f"team_{k}.jpg"
        im.save(p, quality=90)
        out[k] = p
    return out


def crops():
    """Crops of the real screenshots (docs/report/img) used in the 3.10 grid."""
    from PIL import Image
    SCREENS.mkdir(exist_ok=True)
    out = {}
    spec = {"register": ("ui_register.jpg", (372, 222, 828, 532)),
            "article": ("out_article_top.jpg", (0, 0, 1200, 800)),
            "compare": ("out_compare.jpg", (0, 0, 1200, 800)),
            "search": ("io_search.jpg", (0, 0, 1200, 800))}
    for k, (f, box) in spec.items():
        p = SCREENS / f"crop_{k}.jpg"
        Image.open(IMG / f).crop(box).save(p, quality=92)
        out[k] = p
    return out


# ─── block constructors ─────────────────────────────────────────────────────────────────────
def H1(num, title): return ("h1", num, title)
def H2(num, title): return ("h2", num, title)
def H3(title): return ("h3", title)
def P(text): return ("p", text)
def NL(*items): return ("nl", list(items))
def BL(*items): return ("bl", list(items))
def TAB(header, rows, widths, align="center"): return ("table", header, rows, widths, align)
def FIG(num, path, caption, width=None, frame=True): return ("fig", num, path, caption, width, frame)
def DIAG(num, name, caption, width=None): return ("fig", num, PNG / f"{name}.png", caption, width, True)
def GRID(cells, width, cols=2): return ("grid", cells, width, cols)
def CODEIMG(label, key): return ("code", label, CODE / f"{key}.png")
def BREAK(): return ("break",)


def tech(n, name, desc, uses):
    return [H3(f"{n}. {name}"), P(desc), P("**Use in this project:**"), BL(*uses)]


def blocks():
    ex = json.loads((ROOT / "docs" / "report" / "analyze_example.json").read_text())
    req, resp = ex["request"], ex["response"]
    d = resp["dimensions"]
    T = team_crops()
    B = []

    # ════════════════════════════════ 1. Introduction ════════════════════════════════
    B += [
        H1("1", "Introduction"),
        P("The **AI-Powered News Aggregator with Advanced Credibility and Content Analysis** is a web application that "
          "collects news articles from public RSS feeds, analyses every article and presents the results in a "
          "newspaper-style website named **The Daily Signal**."),
        P("Online news is published continuously by many newsrooms. The same event appears under different headlines "
          "and with different levels of detail, and a reader cannot easily tell which reports use one-sided or "
          "sensational language or which headlines are not supported by the text. The system helps the reader by "
          "collecting the reports in one place and attaching explained indicators to each of them."),
        P("For every article the system provides:"),
        NL("**Credibility-risk indicator:** a score from 0 to 1 with the label Low, Moderate or High Risk, or "
           "\"not assessed\" when there is too little evidence.",
           "**Sentiment:** positive, neutral or negative tone.",
           "**Eight content-analysis scores:** sentiment, bias, objectivity, readability, propaganda, headline accuracy, "
           "source credibility and content quality, each with a written explanation.",
           "**Needs Verification flag:** a warning when the result is uncertain or the text is too short.",
           "**Related coverage:** reports of the same event from other publishers.",
           "**PDF report:** a downloadable report of the analysis."),
        P("The analysis uses transparent rules and, when they are installed, two pre-trained transformer models from "
          "Hugging Face. The outputs are reading aids, not verdicts of truth; the link to the original article is "
          "always kept. The backend is written in Python with FastAPI, the data is stored in Supabase (PostgreSQL) "
          "and the website is built with Next.js and React."),

        H2("1.1", "Existing System"),
        P("At present a reader follows the news through publisher websites, news aggregator apps and fact-checking "
          "websites. Each of these has limitations:"),
        NL("**One newsroom per site:** publisher websites and apps show only their own reports, so comparing coverage "
           "requires visiting several sites.",
           "**No explanation in aggregators:** general news aggregators collect headlines from many sources but say "
           "nothing about tone, balance, sensational framing or whether the headline matches the text.",
           "**Limited coverage of fact-checking:** fact-checking websites verify claims manually; they are reliable but "
           "cover only a small number of stories.",
           "**Unexplained classifier output:** automatic fake-news classifiers described in research output a single "
           "label that does not say why an article looks risky or how much text was used.",
           "**Duplicate stories:** the same report often appears several times in a feed or under several sections."),
        P("Therefore, there is a need for a system that collects news automatically and explains each indicator "
          "it shows."),

        H2("1.2", "Need for System"),
        P("The system is developed to overcome the limitations of the existing system. The need can be explained "
          "through the following points:"),
        NL("**Single place for news:** articles from several publishers are collected automatically every 30 minutes.",
           "**Explained indicators:** several scores, each with a reason, replace one unexplained number.",
           "**Honest handling of short text:** when the feed text is too short, the system says so and leaves the "
           "score empty instead of showing a default value.",
           "**Cross-source comparison:** reports of the same event from different publishers are shown together.",
           "**Verification warning:** uncertain results are flagged so that the reader checks the original article.",
           "**Searchable archive:** stored articles can be searched and filtered by section, publisher, risk and date."),

        H2("1.3", "Scope of System"),
        P("The scope of the system covers the collection, analysis, storage and presentation of English-language news "
          "from public RSS feeds."),
        H3("1. Collection"),
        BL("19 backend RSS feeds in eight categories (BBC, CNN, Yahoo, Al Jazeera, The Hindu, Indian Express, Times of "
           "India, The Guardian, ScienceDaily and NASA), read every 30 minutes.",
           "Cleaning of HTML, the story photo supplied by the feed, and removal of exact duplicates by normalised title "
           "and URL.",
           "A frontend fallback of 31 live feed URLs in eight sections when the database is empty, and external search "
           "through Bing News and Google News RSS (or GNews with an API key, and GDELT as a fallback) when few stored "
           "reports match a search."),
        H3("2. Analysis"),
        BL("Eight content dimensions computed by transparent rules from the headline and the feed excerpt.",
           "Optional fake-news classifier (BERT-tiny) and sentiment model (DistilBERT SST-2).",
           "Risk score and label, Needs Verification flag and an extractive summary when the excerpt is long enough.",
           "Grouping of reports of the same event published by different newsrooms."),
        H3("3. Presentation"),
        BL("Front page, eight sections, article analysis page with the story photo, coverage comparison, search and "
           "analytics.",
           "PDF report generated on the server (ReportLab) or in the browser (jsPDF).",
           "A REST API for other programs, and a display-name registration for readers."),
        H3("4. Out of Scope"),
        BL("Verifying factual claims or downloading full article bodies.",
           "Languages other than English and password-based user accounts.",
           "Training or fine-tuning models, and measuring model accuracy (no labelled dataset was used)."),

        H2("1.4", "Operating Environment - Hardware and Software"),
        P("The operating environment describes the hardware and software required to develop, run and test the "
          "application."),
        H3("A. Hardware Requirements"),
        P("The following configuration is a recommendation. Resource use was not measured, although the models did "
          "run on the team's machine during local ingestion."),
        TAB(["Hardware Component", "Recommended Configuration"],
            [["Processor", "64-bit dual-core CPU (quad-core recommended with both models)"],
             ["RAM", "4 GB in rules-only mode; 8 GB recommended with both models"],
             ["Storage", "2–5 GB free space for packages and model files"],
             ["Internet Connection", "Required for RSS feeds, Supabase and the first model download"]],
            [5.0, 11.0], align="left"),
        H3("B. Software Requirements"),
        TAB(["Software / Technology", "Purpose"],
            [["Windows 10/11, Linux or macOS", "Development environment"],
             ["Python 3.10 or later", "Backend programming language"],
             ["FastAPI, Uvicorn, Pydantic", "REST API, web server and input validation"],
             ["feedparser, httpx, BeautifulSoup4", "Downloading and cleaning RSS feeds"],
             ["APScheduler", "Running the collection job every 30 minutes"],
             ["Transformers, PyTorch", "Optional fake-news and sentiment models"],
             ["Supabase (PostgreSQL)", "Database with Row Level Security"],
             ["Node.js 20 or later", "Runtime for the Next.js frontend"],
             ["Next.js 16, React 19, TypeScript", "Website and frontend API routes"],
             ["Tailwind CSS, Recharts", "Page styling and charts"],
             ["ReportLab, jsPDF", "Server-side and browser-side PDF reports"],
             ["Pytest, Vitest", "Automated testing"],
             ["Git and GitHub", "Version control"],
             ["Chrome, Edge or Firefox", "Using and testing the website"]],
            [6.5, 9.5], align="left"),
        H3("C. Deployment Environment"),
        P("The system was run locally during development. The code supports a Next.js server, a FastAPI backend "
          "(a Dockerfile with python:3.10-slim on port 7860 is provided) and a hosted Supabase project. No production "
          "deployment is claimed in this report."),

        H2("1.5", "Brief Description of Technology Used"),
        P("The system uses Python for the backend and TypeScript for the frontend. Both implement the same scoring "
          "rules, which are checked by shared test vectors."),
    ]
    B += tech(1, "Python", "Python is a high-level programming language with a large set of libraries for web "
              "services and natural language processing.",
              ["Writing the backend, the analysis rules and the collection job.",
               "Loading the optional transformer models."])
    B += tech(2, "FastAPI", "FastAPI is a Python framework for building REST APIs. Uvicorn serves the application and "
              "Pydantic validates the request data.",
              ["Eight routes under /api and /api/v1 (health, analyze, articles, article, groups, analytics, report, ingest).",
               "Input validation, CORS allow-list and a rate limit of 30 requests per minute on /analyze and /report."])
    B += tech(3, "feedparser, httpx and BeautifulSoup", "These libraries download RSS documents, parse their entries "
              "and remove HTML tags from the text.",
              ["Downloading each feed with a 15-second timeout and reading the story photo (media:content, "
               "media:thumbnail or image enclosure).",
               "Extracting title, link, excerpt and publication time of every entry."])
    B += tech(4, "APScheduler", "APScheduler is a Python library for running jobs at fixed intervals.",
              ["Running the collect-analyse-store-group job every 30 minutes without overlapping runs."])
    B += tech(5, "Hugging Face Transformers and PyTorch", "Transformers provides pre-trained language models; PyTorch "
              "runs them. The models are downloaded from the Hugging Face Hub on first use.",
              ["mrm8488/bert-tiny-finetuned-fake-news-detection: a very small BERT model whose fake-class score is "
               "combined with the rule-based risk.",
               "distilbert-base-uncased-finetuned-sst-2-english: a binary sentiment model; scores between 41 and 59 "
               "are shown as neutral.",
               "The automated tests use fake model pipelines; the real models ran during the team's local ingestion "
               "(Section 3.10). No evaluation on a labelled dataset was done."])
    B += tech(6, "Supabase and PostgreSQL", "Supabase is a hosted PostgreSQL database with an automatic REST interface "
              "(PostgREST) and Row Level Security.",
              ["Storing all articles (including the photo URL) in one articles table and reader names in named_visitors.",
               "The backend writes with the service-role key; the frontend reads directly with the read-only anon key."])
    B += tech(7, "Next.js and React", "Next.js is a React framework that renders pages on the server and provides API "
              "routes. React builds the user interface from components.",
              ["Server-rendered front page, sections, article, search, compare and analytics pages.",
               "Six Next.js API routes, including external search and reader registration."])
    B += tech(8, "TypeScript and Tailwind CSS", "TypeScript adds static types to JavaScript; Tailwind CSS is a "
              "utility-first styling framework.",
              ["Typed data model (Article, CredibilityAssessment, DimensionScores) and a TypeScript copy of the scoring rules.",
               "Responsive newspaper layout for desktop and mobile screens."])
    B += tech(9, "Recharts", "Recharts is a chart library for React.",
              ["Eight-dimension radar chart on the article page and the charts of the analytics page."])
    B += tech(10, "ReportLab and jsPDF", "ReportLab creates PDF files in Python; jsPDF creates PDF files in the browser.",
              ["Server report through GET /api/report/{id} and a browser report that also works for live articles."])
    B += tech(11, "Pytest and Vitest", "Pytest and Vitest are testing frameworks for Python and TypeScript.",
              ["68 backend tests (3 of them opt-in) and 32 frontend tests."])
    B += tech(12, "Git and GitHub", "Git is a version control system; GitHub hosts the repository.",
              ["Tracking changes, sharing code between team members and reviewing work."])

    # ════════════════════════════════ 2. Proposed System ════════════════════════════════
    B += [
        H1("2", "Proposed System"),
        P("The proposed system turns RSS entries into analysed, grouped and searchable articles and gives the reader "
          "several explained indicators instead of one verdict."),
        P("It has three parts: a FastAPI backend that collects, analyses and stores the articles; a Supabase PostgreSQL "
          "database; and a Next.js web application that reads the database directly and presents the results. The "
          "browser contacts the backend only to download the optional server-side PDF report."),

        H2("2.1", "Feasibility Study"),
        P("A feasibility study determines whether the proposed system is practical and can be developed and operated "
          "successfully. The feasibility is studied under the following categories:"),
        H3("1. Technical Feasibility"),
        P("The system is technically feasible because it uses mature, widely used open-source tools."),
        BL("FastAPI, feedparser and APScheduler for the backend; Next.js and React for the frontend.",
           "Supabase provides a managed database with no server maintenance.",
           "All components were built and tested. The two small models ran on the team's machine during local "
           "ingestion; their speed and memory use were not measured."),
        H3("2. Economic Feasibility"),
        P("The system is economically feasible because all libraries, models and RSS feeds are free and the Supabase "
          "free tier is sufficient for the project. The main cost is development time."),
        H3("3. Operational Feasibility"),
        P("The system is operationally feasible because collection runs automatically, failures are logged without "
          "stopping the run, and every score is explained in plain language, so no training is needed to use it."),
        H3("4. Schedule Feasibility"),
        P("The work was divided into stages: requirements, collection, analysis, storage and API, user interface, "
          "reports and testing. This modular plan fitted within the semester."),

        H2("2.2", "Objectives of Proposed System"),
        P("The main objective is to build a news aggregator that collects articles from several sources and explains "
          "their credibility and content. The specific objectives are:"),
        NL("**Automatic Collection:** to collect, clean and de-duplicate articles from multiple RSS feeds every 30 minutes.",
           "**Credibility Risk:** to estimate a credibility risk from transparent rules combined with a transformer "
           "classifier when it is available.",
           "**Sentiment:** to classify the tone of each article as positive, neutral or negative.",
           "**Content Dimensions:** to score eight content dimensions, each with an explanation.",
           "**Verification Flag:** to raise a Needs Verification flag for uncertain or short items.",
           "**Summaries:** to show a short summary of each article (implemented as an extractive summary).",
           "**Cross-Source Comparison:** to show how different publishers cover the same event.",
           "**Search and Filters:** to store articles and allow search by keyword, section, publisher, risk and date.",
           "**Analytics and Reports:** to provide an analytics dashboard and PDF reports.",
           "**REST API:** to expose the analysis and the stored data to other programs."),
        P("The synopsis also listed calibrated confidence, AI-generated summaries and model evaluation (accuracy, "
          "precision, recall and F1). These were not achieved; Chapter 7 gives the status of every synopsis feature."),

        H2("2.3", "Users of System"),
        P("The system has three types of users. Each has different activities."),
        H3("1. Reader"),
        P("A reader is a visitor of the website. Only a display name is stored; there is no password."),
        P("**Responsibilities and Activities:**"),
        BL("Register a display name (1–40 characters) on the first visit.",
           "Browse the front page and sections, and search and filter articles.",
           "Read the analysis of an article and compare coverage of an event.",
           "View the analytics page and download PDF reports."),
        P("**Example:** a student checks how BBC and Al Jazeera reported the same story and downloads the report."),
        H3("2. Operator / API Client"),
        P("An operator is a developer or another program that uses the REST API."),
        P("**Responsibilities and Activities:**"),
        BL("Analyse custom text with POST /api/analyze (the text is not stored).",
           "Read articles, groups and analytics through the API.",
           "Start an ingestion run with POST /api/ingest and the secret ingest token."),
        H3("3. Scheduler"),
        P("The scheduler is a system actor inside the FastAPI backend. It starts the collection job by itself every "
          "30 minutes: collect, remove duplicates, analyse, store and group the articles."),
    ]

    # ════════════════════════════════ 3. Analysis and Design ════════════════════════════════
    B += [
        H1("3", "Analysis and Design"),
        H2("3.1", "System Requirements (Functional and Non-Functional requirements)"),
        P("System requirements describe the functions the system must perform and the conditions under which it should "
          "operate. They are divided into functional and non-functional requirements."),
        H3("3.1.1 Functional Requirements"),
        P("Functional requirements describe the operations and services provided by the system."),
        TAB(["Sr. No.", "Functional Requirement", "Description"],
            [["1", "RSS Collection", "Collect title, publisher, link, category, excerpt, photo and time from 19 feeds every 30 minutes."],
             ["2", "Cleaning and Duplicate Removal", "Remove HTML and skip articles whose normalised title or URL is already known."],
             ["3", "Dimension Scoring", "Score eight dimensions with explanations; leave a dimension empty when it cannot be measured."],
             ["4", "Model Analysis", "Run the classifier and sentiment model when installed; otherwise report them as unavailable."],
             ["5", "Risk and Verification", "Compute risk score, risk label and the Needs Verification flag."],
             ["6", "Event Grouping", "Group reports of the same event from at least two publishers."],
             ["7", "Search and Filters", "Search by keywords; filter by section, publisher, risk, flag and date; search Bing News, Google News, GNews or GDELT when few stored reports match."],
             ["8", "Article Analysis Page", "Show story photo, credibility panel, radar chart and dimension table; read an opened external report's page for its photo and opening text."],
             ["9", "Analytics", "Show statistics and charts of the current edition."],
             ["10", "PDF Report", "Generate a PDF report of an article."],
             ["11", "Reader Registration", "Store a reader display name of 1–40 characters."],
             ["12", "Text Analysis API", "Analyse custom text through the API without storing it."]],
            [1.6, 5.0, 9.4]),
        H3("3.1.2 Non-Functional Requirements"),
        P("Non-functional requirements describe the quality expected from the system."),
        TAB(["Sr. No.", "Requirement", "Description"],
            [["1", "Usability", "Newspaper layout, plain-language explanations and a responsive design for mobile screens."],
             ["2", "Reliability", "Feed timeouts (15 s backend, 8 s frontend); failures are logged and the run continues; a lock prevents overlapping runs."],
             ["3", "Transparency", "Every score is explained; model scores are labelled uncalibrated; missing values are shown as \"n/a\", never as defaults."],
             ["4", "Security", "Public key is read-only on articles (Row Level Security); service-role key only on the server; CORS allow-list; rate limit."],
             ["5", "Maintainability", "Separate modules; one scoring method in Python and TypeScript checked by shared test vectors."],
             ["6", "Performance", "Models load once; the 500-article edition is cached for 60 s. No load test was performed."]],
            [1.6, 3.6, 10.8]),
        H3("3.1.3 Input Requirements"),
        P("The system accepts the following inputs:"),
        P("**Feed Input:**"),
        BL("RSS entries: title, link, description (excerpt), publication time, category and story photo (media:content, media:thumbnail or image enclosure)."),
        P("**Reader Input:**"),
        BL("Display name on the first visit.",
           "Search keywords and filters (section, publisher, risk, sort order, date, needs-verification only)."),
        P("**API Input:**"),
        BL("Text of 1–20,000 characters, an optional title and publisher for POST /api/analyze.",
           "Article id, list limits and filters for the read routes; the ingest token for POST /api/ingest."),
        H3("3.1.4 Output Requirements"),
        P("The system provides the following outputs:"),
        BL("Risk score (0–1) and label, or \"not assessed\" when the scored dimensions carry less than 65 % of the weight.",
           "Sentiment label, eight dimension scores with explanations and the Needs Verification flag with its reasons.",
           "Extractive summary (when the excerpt has at least three usable sentences) and related coverage.",
           "Search results, analytics charts, PDF reports and JSON responses of the API."),
        P("The eight dimensions are scored from 0 to 100 as follows:"),
        TAB(["Dimension", "How it is measured"],
            [["Sentiment", "Positive and negative cue words; DistilBERT score when available (41–59 = neutral)"],
             ["Bias", "Penalty for loaded terms and for missing attribution (\"said\", \"according to\")"],
             ["Objectivity", "Penalty for evaluative adjectives"],
             ["Readability", "Flesch Reading Ease of headline and excerpt"],
             ["Propaganda", "Penalty for clickbait patterns and shouted headline words"],
             ["Headline Accuracy", "Share of headline key terms found in the excerpt"],
             ["Source Credibility", "Table of 14 known newsrooms (e.g. BBC 93, Al Jazeera 86)"],
             ["Content Quality", "Length and number of sentences of the excerpt"]],
            [4.2, 11.8], align="left"),
        H3("3.1.5 Database Requirements"),
        P("The system uses a PostgreSQL database managed by Supabase. The schema is in "
          "backend/db/supabase_complete_setup.sql."),
        TAB(["Sr. No.", "Table Name", "Purpose"],
            [["1", "articles", "All article data: text, publisher, photo URL (image_url, migration 03), risk, flag, model scores, eight dimensions (JSONB), summary, group and provenance."],
             ["2", "named_visitors", "Reader display names (unique, 1–40 characters)."],
             ["3", "user_profiles", "Defined for future accounts; no code reads or writes it."]],
            [1.6, 3.6, 10.8]),
        P("Related reports share a group_id value without a foreign key. The title is unique, which is the database-level "
          "duplicate check. Row Level Security makes articles read-only for the public key."),

        H2("3.2", "Module Hierarchy Diagram"),
        P("The system is divided into a backend and a frontend. Each part contains modules that perform specific "
          "functions."),
        DIAG("3.2", "modules", "Module Hierarchy Diagram of AI-Powered News Aggregator"),
        P("The backend collects, analyses, groups and stores the articles and serves the REST API and the server PDF "
          "report. The frontend reads the stored articles, presents them to the reader and provides search, analytics, "
          "the browser PDF report and registration. Both parts use the same scoring rules."),

        H2("3.3", "Architecture Diagram"),
        P("The architecture has two independent paths: an ingestion path inside FastAPI and a read path inside Next.js."),
        DIAG("3.3", "architecture", "Architecture Diagram of AI-Powered News Aggregator"),
        P("In the **ingestion path** the scheduler fetches the publisher RSS feeds, the analysis pipeline scores each new "
          "article (downloading the Hugging Face models on first use when they are installed) and the storage service "
          "writes it to Supabase with the service-role key. In the **read path** the Next.js server reads Supabase "
          "directly with the read-only anon key (500 newest rows, 60-second cache) and renders the pages; when the "
          "database is empty it falls back to live feeds scored in TypeScript, and it calls Bing News, Google News, GNews or GDELT "
          "for external search. It also reads a publisher page once to obtain a missing photo (og:image) or the opening "
          "text of an opened external report (up to about 1,500 characters, 8-second timeout). The browser calls "
          "FastAPI only for the optional server PDF, when a backend URL is "
          "configured. API clients use the REST API directly."),

        H2("3.4", "Class Diagram"),
        P("The class diagram shows the data classes exactly as they are declared as TypeScript interfaces in "
          "frontend/src/lib/types.ts. The Python backend passes plain dictionaries with the same fields."),
        DIAG("3.4", "class", "Class Diagram of AI-Powered News Aggregator"),
        P("The main classes represented in the diagram are:"),
        NL("**Article:** one news report with its text, publisher, section, times, sentiment, group and origin.",
           "**CredibilityAssessment:** risk label and score, classifier confidence and fake-class score, verification "
           "flag, reasoning and analysis status.",
           "**DimensionScores:** the eight scores (each number or null) and their explanations.",
           "**ArticleGroup:** an event covered by several publishers.",
           "**ArticlePage:** one page of search results with totals and paging information.",
           "**ArticleQuery:** the search text and filters of a search.",
           "**EditionInfo:** origin, time and size of the current edition.",
           "**AnalyticsSummary:** counts, averages and coverage statistics of the edition."),
        P("**Relationships**"),
        BL("An Article is composed of exactly one CredibilityAssessment and at most one DimensionScores object.",
           "An ArticleGroup aggregates two or more articles; an ArticlePage aggregates zero or more articles.",
           "An ArticleQuery is used by queryArticles() to produce an ArticlePage.",
           "An AnalyticsSummary refers to exactly one EditionInfo.",
           "A value typed number | null is null when it could not be measured; it is never replaced by zero."),

        H2("3.5", "Use-case Diagram"),
        P("The use-case diagram shows how the three actors interact with the system."),
        DIAG("3.5", "usecase", "Use-case Diagram of AI-Powered News Aggregator"),
        P("The Scheduler starts the ingestion cycle every 30 minutes; the cycle includes collecting feeds, removing "
          "duplicates, analysing articles and grouping events. The Operator can start the same cycle with "
          "POST /api/ingest (ingest token) and can analyse custom text. The Reader has eight use cases; searching is "
          "extended by external news search when few stored reports match."),

        H2("3.6", "Sequence Diagram"),
        P("The sequence diagram shows a reader opening an article and downloading its PDF report."),
        DIAG("3.6", "sequence", "Sequence Diagram for Viewing an Article and Downloading its Report"),
        P("The Next.js server queries Supabase only when its cached edition is older than 60 seconds. The PDF is built "
          "by FastAPI with ReportLab when a backend URL is configured and the article comes from the database; "
          "otherwise it is generated in the browser with jsPDF."),

        H2("3.7", "Activity Diagram"),
        P("The activity diagram shows one ingestion run of the scheduled job."),
        DIAG("3.7", "activity", "Activity Diagram of One Ingestion Run"),
        P("A trigger is skipped while the previous run still holds the lock. The first loop downloads every feed and "
          "logs failures without stopping. After duplicates within the batch are removed, the second loop skips stored "
          "articles and scores the rest. A risk score is computed only when the scored dimensions carry at least 65 % "
          "of the risk weight. The Needs Verification flag is set when there is no score, the score is between 0.40 and "
          "0.60, the excerpt is shorter than 150 characters, the classifier confidence is below 0.60, or the classifier "
          "and the rules differ by 0.50 or more. Finally, the articles of the last 48 hours are re-grouped."),

        H2("3.8", "Component Diagram"),
        P("The component diagram shows the main software components and their interfaces."),
        DIAG("3.8", "component", "Component Diagram of AI-Powered News Aggregator", width=15.2),
        P("The Next.js subsystem provides the pages and /api/* routes; its Repository uses the live and external news "
          "component and the scoring component. The FastAPI subsystem provides the REST API; the router uses the report "
          "service, the pipeline and the storage service, and the scheduler drives the RSS fetcher and the storage "
          "service. Supabase provides its PostgREST interface, which each subsystem uses through its own connector: "
          "Next.js reads with the anon key and FastAPI writes with the service-role key. The two subsystems do not call "
          "each other; only the reader's browser calls FastAPI for the optional PDF."),

        H2("3.9", "Deployment Diagram"),
        P("The deployment diagram shows the nodes on which the software runs."),
        DIAG("3.9", "deployment", "Deployment Diagram of AI-Powered News Aggregator"),
        P("The reader's browser uses the Next.js server (Node.js 20 or later) and, for the optional server PDF, the "
          "backend (Python 3.10 or later with Uvicorn; an optional Docker image on port 7860). Both servers reach "
          "Supabase over HTTPS with different keys. The backend downloads publisher feeds and model weights; the "
          "Next.js server contacts the live news sources. This is the deployment supported by the code; the system "
          "was run locally and no production deployment is claimed."),

        H2("3.10", "Sample Input and Output Screens"),
        P("The screens below were captured on 25 November 2026 (12:28–12:31 IST) from the team's local run of the "
          "application with their Supabase database, which then held 227 reports from 17 publishers, 7 multi-source "
          "events and 56 reports flagged for verification. In this run the BERT-tiny classifier and the DistilBERT "
          "sentiment model were installed and ran during ingestion."),
        GRID([(T["register"], "(a) Input: reader registration"),
              (T["home"], "(b) Output: front page with story photos"),
              (T["moderate"], "(c) Input: search filtered by Moderate Risk"),
              (T["article"], "(d) Output: article page"),
              (T["analysis"], "(e) Output: eight-dimension analysis"),
              (T["compare"], "(f) Output: coverage comparison")], 13.6),
        GRID([(T["credibility"], "(g) Output: credibility panel of the article in (d), produced with both models")], 15.4, cols=1),
        P("Screen (g) shows the model evidence. The reasoning reads \"Risk score 0.56 = mean of the rule-based risk 0.12 "
          "and the classifier's fake-class score 1.00 (raw softmax output, not a calibrated probability)\", the "
          "classifier confidence is 100 %, and the Sentiment row in (e) says \"DistilBERT SST-2 rates the headline and "
          "excerpt 2% positive\". These texts are produced only when the models run. The article, a mainstream Yahoo "
          "Sports report, was flagged Needs Verification because the score lies in the 0.40–0.60 band and the "
          "classifier and the rules disagree strongly. \"Classifier fake score: Not available\" appears because the "
          "team's database had not applied migration 02, so the model_fake_probability column was not stored "
          "(the storage service drops the columns of an unapplied migration)."),
        GRID([(T["verify"], "(h) Input: Needs verification only filter"),
              (T["external"], "(i) Output: external report found by search")], 15.4),
        GRID([(T["m_home"], "(j) Mobile: front page"),
              (T["m_article"], "(k) Mobile: article"),
              (T["m_search"], "(l) Mobile: search")], 12.6, cols=3),
        P("The table below shows a real call of POST /api/analyze made on the development machine in rules-only mode "
          "(models not installed there)."),
        TAB(["Field", "Value"],
            [["Input: title", req["title"]],
             ["Input: text", req["text"]],
             ["Input: publisher", req["publisher"]],
             ["Output: risk", f"{resp['risk_score']}, {resp['credibility_label']}, needs_verification = true"],
             ["Output: classifier", f"null (rules-only call); status {resp['analysis_status']}, method {resp['analysis_method']}"],
             ["Output: dimensions", f"sentiment {d['sentiment']}, bias {d['bias']}, objectivity {d['objectivity']}, "
                                    f"readability {d['readability']}, propaganda {d['propaganda']}, headline accuracy "
                                    f"{d['headline_accuracy']}, source credibility null, content quality {d['content_quality']}"]],
            [3.6, 12.4], align="left"),
        P("The sensational text receives Propaganda 5 but only Moderate Risk 0.57, because the unknown blog has no "
          "Source Credibility score and the other dimensions dilute the penalty (see Chapter 8)."),
    ]

    # ════════════════════════════════ 4. Coding ════════════════════════════════
    B += [
        H1("4", "Coding"),
        P("The backend is written in Python with FastAPI and the frontend in TypeScript with Next.js. The analysis rules "
          "were first written in TypeScript for live feeds and then ported to Python, so both servers produce the same "
          "numbers."),
        P("The coding structure is divided into the following major parts:"),
        NL("**Collection:** rss_fetcher.py downloads and parses the feeds; scheduler.py runs the job every 30 minutes.",
           "**Analysis:** dimension_service.py (rules), ai_service.py (models) and analysis_pipeline.py (risk, flag, summary).",
           "**Storage and Grouping:** db_service.py writes to Supabase; clustering_service.py groups related reports.",
           "**API and Reports:** api/router.py defines the REST routes; report_service.py builds the PDF.",
           "**Frontend:** repository.ts reads Supabase; the pages and components present the results."),
        H2("4.1", "Code snippets"),
        P("The following snippets are copied unchanged from the repository; the line numbers are the real line numbers "
          "in each file."),
        CODEIMG("backend/services/dimension_service.py", "rule_risk"),
        P("The rule-based risk is the inverse of the weighted average of five dimensions. A dimension that could not be "
          "scored is skipped, and no risk is returned when less than 65 % of the weight is available."),
        CODEIMG("backend/services/analysis_pipeline.py", "pipeline"),
        P("When the classifier ran, the final risk is the mean of the rule-based risk and the classifier's fake-class "
          "score. Each verification condition adds a readable reason."),
        CODEIMG("backend/services/ai_service.py", "classifier"),
        P("The BERT-tiny configuration does not name its labels, so the fake label is configurable (default LABEL_1). "
          "Unexpected labels are rejected instead of guessed."),
        CODEIMG("backend/services/rss_fetcher.py", "rss"),
        P("Each feed entry is cleaned and normalised, and entry_image() supplies the widest photo of the entry. An "
          "empty excerpt stays empty, so the analysis can tell a headline-only item apart from real text."),
        CODEIMG("backend/api/router.py", "router"),
        P("The analyze endpoint validates the request with Pydantic and returns the full analysis without storing it."),
        CODEIMG("frontend/src/lib/repository.ts", "repository"),
        P("The Next.js server reads the newest 500 articles directly from Supabase with the anon key, normalises each "
          "row into an Article and caches the result for 60 seconds. On an error or an empty table it returns null and "
          "the live-feed fallback is used. Rows stored before migration 03 borrow the photo of the same story from the "
          "live feed or the publisher page (og:image)."),
    ]

    # ════════════════════════════════ 5. Testing ════════════════════════════════
    B += [
        H1("5", "Testing Process"),
        P("Testing checked that each module produces the specified output, never invents a missing value and handles "
          "failures. Automated tests were written for the backend (Pytest) and the frontend (Vitest), and the complete "
          "application was run once end to end with real feed items."),
        H2("5.1", "Test Planning"),
        P("The following areas were considered during testing:"),
        NL("**Scoring Rules:** dimension scores, risk thresholds and missing-value rules.",
           "**Analysis Pipeline:** risk combination, verification flags and status values, using fake models.",
           "**Collection and Storage:** feed parsing, failed feeds, duplicate removal and grouping.",
           "**REST API:** validation errors, not-found cases, database errors, PDF response, CORS and rate limit.",
           "**Frontend:** scoring parity with Python, grouping, search, PDF generator and the news card.",
           "**Build:** production build, linting and type checking."),
        P("External services were replaced by test doubles (a fake model pipeline, an in-memory Supabase client and "
          "mocked HTTP), so the suites run without network access, credentials or model downloads."),
        P("**Testing Environment:**"),
        TAB(["Component", "Environment"],
            [["Backend tests", "Python 3.13, Pytest 9.1"],
             ["Frontend tests", "Node.js 22, Vitest 4.0, Testing Library, jsdom"],
             ["Static checks", "ESLint, TypeScript compiler, Next.js build"],
             ["End-to-end runs", "Rules-only demonstration (41 BBC/Al Jazeera items); team's run with Supabase and both models"],
             ["Testing Method", "Automated unit and integration tests, plus a manual demonstration"]],
            [5.5, 10.5]),
        H2("5.2", "Software Testing Life Cycle (STLC)"),
        P("The following testing stages were followed:"),
        NL("**Requirement Analysis:** testable rules were taken from the code, such as the thresholds 0.35, 0.65 and "
           "150 characters, the null rules and the API limits.",
           "**Test Planning:** test levels, tools, test doubles and exit criteria were fixed.",
           "**Test Case Design:** 68 backend and 32 frontend test cases were written, including boundary values and "
           "failure cases.",
           "**Test Environment Setup:** Pytest fixtures (fake models, no models, scheduler disabled), shared scoring "
           "vectors and Vitest with jsdom were prepared.",
           "**Test Execution:** the suites were run after each change and again on 30 November 2026.",
           "**Defect Fixing and Retesting:** defects were fixed with a regression test, for example the missing source "
           "score for Al Jazeera rows.",
           "**Test Closure:** results and untested areas were recorded."),
        H2("5.3", "Types of Testing"),
        P("The following types of testing were performed:"),
        NL("**Unit Testing:** dimension rules, label mapping, extractive summary, URL normalisation, search ranking and "
           "risk thresholds.",
           "**Integration Testing (with test doubles):** pipeline with fake models, storage and grouping with the "
           "in-memory database, feeds with a mock transport.",
           "**API Testing:** FastAPI TestClient for status codes 200, 404, 422, 429 and 503, the PDF response and CORS.",
           "**Parity Testing:** Python and TypeScript outputs compared on ten shared reference inputs.",
           "**Regression and UI Component Testing:** tests for fixed defects, the news card and the PDF generator.",
           "**Build and Static Testing:** npm run build, npm run lint and tsc --noEmit.",
           "**End-to-End Runs:** 41 real items processed in rules-only mode on the development machine, and the "
           "team's local run with their Supabase database and both models installed (Section 3.10)."),
        P("**Not tested:** the opt-in automated tests for the real models, live feeds and a live Supabase project were "
          "not executed (the automated suites use fake model pipelines and test doubles); no load testing; and no model "
          "accuracy, precision, recall, F1 or calibration, because no labelled dataset was used."),
        H2("5.4", "Sample Test Cases"),
        P("The following test cases are taken from the automated test files."),
        TAB(["Test Case ID", "Test Scenario", "Expected Result", "Actual Result"],
            [["TC01", "Same 10 inputs scored in Python and TypeScript", "Identical scores and explanations", "Pass"],
             ["TC02", "Risk 0.35 / 0.36 / 0.65 / 0.66", "Low / Moderate / Moderate / High", "Pass"],
             ["TC03", "Only 50 % of the risk weight scored", "No risk score", "Pass"],
             ["TC04", "Headline only, unknown publisher", "Risk empty, status unavailable, flagged", "Pass"],
             ["TC05", "Classifier confidence 0.52", "Flagged for low confidence", "Pass"],
             ["TC06", "Classifier 0.98 fake for a reputable article", "Flagged for disagreement", "Pass"],
             ["TC07", "Model loading fails", "Status unavailable, no invented score", "Pass"],
             ["TC08", "One of two feeds returns HTTP 500", "Other feed collected, failure listed", "Pass"],
             ["TC09", "Stored title and stored URL again", "1 inserted, 2 duplicates skipped", "Pass"],
             ["TC10", "Same story 1 h and 40 h old", "Not grouped (gap over 36 h)", "Pass"],
             ["TC11", "Analyze with empty or 20,001-character text", "HTTP 422", "Pass"],
             ["TC12", "3 requests with a limit of 2", "200, 200, 429", "Pass"],
             ["TC13", "News card for an article without risk", "\"not assessed\", no default label", "Pass"],
             ["TC14", "Feed entry with several images", "Widest photo chosen; BBC thumbnail upscaled", "Pass"],
             ["TC15", "Insert before migration 03 is applied", "Row stored without image_url", "Pass"],
             ["TC16", "Real models (RUN_MODEL_TESTS=1)", "Real models return scores", "Skipped"]],
            [2.4, 5.8, 5.4, 2.4]),
        P("**Observed results (30 November 2026):** backend python3 -m pytest -q: 65 passed, 3 skipped (opt-in "
          "model and live tests); frontend npx vitest run: 32 passed in 5 files; npm run lint and npx tsc --noEmit: no "
          "errors; npm run build: compiled successfully. No accuracy, precision, recall or F1 figures are reported."),
    ]

    # ════════════════════════════════ 6. Reports ════════════════════════════════
    B += [
        H1("6", "Reports"),
        P("The system produces reports for a single article and for the whole edition. The major reports are:"),
        NL("**Article PDF Report:** generated on the server with ReportLab (GET /api/report/{id}, streamed and never "
           "stored) or in the browser with jsPDF. It contains the article details and link, the excerpt and summary, "
           "the risk label and score, classifier values, the verification flag and reasoning, the eight scores with "
           "explanations, the analysis method and a disclaimer. Missing values are printed as \"Not available\" or \"n/a\".",
           "**Analytics Dashboard:** the page /analytics shows four headline figures and seven charts: reports per "
           "section, risk labels, tone, average dimension scores, a 36-hour timeline, publishers, and publishers per "
           "event. Each average uses only articles in which the dimension was scored.",
           "**Analytics API:** GET /api/analytics returns comparable statistics as JSON."),
        P("The following two screenshots come from the rules-only demonstration run of 25 November 2026 on the "
          "development machine (41 BBC World and Al Jazeera items, models not installed), not from the team's database "
          "run shown in Section 3.10."),
        FIG("6.1", IMG / "out_report.jpg", "Server-generated PDF Report (demonstration run, rules only)", width=7.6),
        P("The report is for a BBC article of the demonstration run, with analysis status \"partial\" and method "
          "\"rules\"."),
        FIG("6.2", IMG / "out_analytics.jpg", "Analytics Dashboard (demonstration run, 41 items, rules only)", width=16.0),
        P("For the demonstration edition the dashboard reports 41 articles, 5 multi-source events (10 articles grouped), "
          "41 articles flagged for verification and an average Source Credibility of 89 (BBC 93, Al Jazeera 86). In "
          "the team's database run the header showed 227 reports from 17 publishers, with 7 multi-source events and "
          "56 reports flagged for verification."),
    ]

    # ════════════════════════════════ 7. Summary ════════════════════════════════
    B += [
        H1("7", "Summary/Conclusion/Interpretation"),
        P("The project delivers a working news aggregator with transparent credibility and content analysis. It "
          "collects articles every 30 minutes, removes exact duplicates, computes eight explained scores, a rule-based "
          "risk (combined with BERT-tiny when installed), sentiment and a verification flag, groups reports of the same "
          "event, and provides a website, an analytics page, PDF reports and a REST API."),
        P("The main achievement is honest output: a risk score appears only when enough evidence is available, "
          "unmeasurable dimensions stay empty, model scores are labelled uncalibrated, and unanalysed articles are never "
          "shown as \"Low Risk\". The automated tests use fake model pipelines; the real BERT-tiny and DistilBERT "
          "models ran during the team's local ingestion (Section 3.10, screens (e) and (g)). No labelled-dataset "
          "evaluation, accuracy, precision, recall, F1 or calibration was done, so no accuracy is claimed. In that run "
          "BERT-tiny gave a fake-class score of 1.00 to a mainstream Yahoo Sports report whose rule-based risk was 0.12; "
          "the system correctly flagged it for disagreement, which shows why the classifier score is never shown alone."),
        P("The status of the synopsis features is summarised below:"),
        TAB(["Synopsis Feature", "Status", "Implementation"],
            [["RSS collection, cleaning, 30-minute schedule", "Fully", "19 feeds, 15 s timeout, overlap lock"],
             ["Remove duplicate and highly similar entries", "Partially", "Exact title/URL only; similar reports grouped"],
             ["BERT credibility risk with confidence", "Fully", "Mean of rule risk and fake-class score; ran in team's run"],
             ["Sentiment positive / negative / neutral", "Partially", "Binary SST-2 model plus 41–59 neutral band"],
             ["Short AI-generated summaries", "Not done", "Extractive summary instead"],
             ["Calibrated confidence", "Not done", "Raw scores with uncertainty band"],
             ["Eight dimensions; Needs Verification", "Fully", "Rules with explanations; five flag conditions"],
             ["Cross-source comparison", "Partially", "TF-IDF groups; no framing analysis"],
             ["Storage, search and filters", "Fully", "One articles table; user_profiles unused"],
             ["Frontend data through FastAPI", "Changed", "Next.js reads Supabase directly"],
             ["Analytics and PDF report", "Fully", "Analytics page; ReportLab and jsPDF"],
             ["Accuracy, precision, recall, F1", "Not done", "No labelled dataset"],
             ["Story photos, Bing News search", "Extra", "Feed images; external page enrichment"]],
            [6.4, 3.0, 6.6]),
        P("In conclusion, the plain software features were built and tested, while the features that need a labelled "
          "dataset or a generative model remain future work."),
    ]

    # ════════════════════════════════ 8–10 ════════════════════════════════
    B += [
        H1("8", "Limitations of System"),
        P("The system has the following limitations:"),
        NL("**Short Text:** feeds supply only a headline and one or two sentences, so most articles are flagged and the "
           "scores describe the excerpt, not the full article.",
           "**Model Reliability:** BERT-tiny is very small; in the team's run it gave a fake-class score of 1.00 to a "
           "mainstream Yahoo Sports report (rule-based risk 0.12). The mapping LABEL_1 = fake is a configurable "
           "assumption.",
           "**Migration 02 Not Applied:** the team's database lacked the model_fake_probability column, so the "
           "classifier score was not stored and shows as \"Not available\"; migration 02 should be applied.",
           "**No Evaluation or Calibration:** there is no accuracy, precision, recall, F1 or calibration measure.",
           "**Word-List Rules:** seven dimensions use word lists; a sensational text from an unknown site reached only "
           "Moderate Risk (0.57) without the classifier.",
           "**Small Source Table:** only 14 newsrooms have a source credibility score.",
           "**Grouping and Duplicates:** text similarity may group different events on one topic or miss differently "
           "worded reports; only exact duplicates are removed.",
           "**Coverage and Scale:** English only, fixed feed lists, a rate limit per process, name-only registration "
           "and no load test."),
        H1("9", "Proposed Enhancements / Future Scope"),
        P("The following enhancements can be introduced in future versions:"),
        NL("**Model Checks:** apply migration 02, run validate_models.py and the opt-in model tests, and confirm the "
           "label mapping.",
           "**Evaluation:** measure accuracy, precision, recall and F1 on a labelled news dataset.",
           "**Calibration:** apply temperature scaling and report the calibration error.",
           "**Full Article Text:** fetch full text where permitted to improve every dimension and the summaries.",
           "**Abstractive Summaries:** generate short summaries with a summarisation model.",
           "**Trained Classifiers:** replace the word lists for bias, objectivity and propaganda.",
           "**Better Grouping:** use sentence embeddings to detect near-duplicates and related reports.",
           "**More Sources and Accounts:** add sources and Indian languages, and saved topics through user_profiles "
           "and Supabase Auth."),
        H1("10", "Key Learnings from Project"),
        P("The project provided practical experience in full-stack development and responsible use of NLP models. The "
          "major learnings include:"),
        NL("**Full-Stack Design:** separating collection, analysis, storage, API and presentation, with FastAPI writing "
           "and Next.js reading Supabase directly.",
           "**Backend Development:** building a REST API with FastAPI and scheduled jobs with APScheduler.",
           "**Frontend Development:** server-rendered pages, API routes and charts with Next.js, React and Recharts.",
           "**Responsible Use of Models:** a softmax score is not a probability of truth and must be labelled as such.",
           "**Explainable Rules:** a documented rule with an explanation is easier to defend than one opaque number.",
           "**Missing Data:** a missing value must stay missing; a \"Low Risk\" default produced misleading output.",
           "**Testing:** fake models, an in-memory database and mocked HTTP made the tests fast and repeatable.",
           "**Security:** Row Level Security, separate keys, CORS and rate limiting.",
           "**Teamwork and Version Control:** dividing modules and integrating work with Git and GitHub."),
    ]

    # ════════════════════════════════ 11. Bibliography ════════════════════════════════
    refs = [
        ("Next.js Documentation", "https://nextjs.org/docs"),
        ("React Documentation", "https://react.dev/"),
        ("Tailwind CSS Documentation", "https://tailwindcss.com/docs"),
        ("Recharts Documentation", "https://recharts.org/"),
        ("FastAPI Documentation", "https://fastapi.tiangolo.com/"),
        ("Python Documentation", "https://docs.python.org/3/"),
        ("Supabase Documentation", "https://supabase.com/docs"),
        ("PostgreSQL Documentation", "https://www.postgresql.org/docs/"),
        ("Hugging Face Transformers Documentation", "https://huggingface.co/docs/transformers"),
        ("BERT-tiny fake-news model card", "https://huggingface.co/mrm8488/bert-tiny-finetuned-fake-news-detection"),
        ("DistilBERT SST-2 model card", "https://huggingface.co/distilbert/distilbert-base-uncased-finetuned-sst-2-english"),
        ("Devlin et al., BERT (2019)", "https://arxiv.org/abs/1810.04805"),
        ("Sanh et al., DistilBERT (2019)", "https://arxiv.org/abs/1910.01108"),
        ("Flesch, A New Readability Yardstick (1948)", "https://doi.org/10.1037/h0057532"),
        ("APScheduler Documentation", "https://apscheduler.readthedocs.io/"),
        ("feedparser Documentation", "https://feedparser.readthedocs.io/"),
        ("ReportLab Documentation", "https://docs.reportlab.com/"),
        ("jsPDF Documentation", "https://github.com/parallax/jsPDF"),
        ("Pytest Documentation", "https://docs.pytest.org/"),
        ("Vitest Documentation", "https://vitest.dev/"),
        ("Git Documentation", "https://git-scm.com/doc"),
        ("GitHub Documentation", "https://docs.github.com/"),
    ]
    B += [H1("11", "Bibliography"),
          P("The following resources were referred to during the development of the project."),
          ("refs", refs)]
    return B

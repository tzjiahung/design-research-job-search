"""Everything you might want to tweak lives here."""

# A title must match one of these (case-insensitive regex) to count as a design role.
ROLE_PATTERNS = [
    r"\bux\b",
    r"\bui\b",
    r"user experience",
    r"product design",
    r"experience design",
    r"interaction design",
    r"interface design",  # "Human Interface Design", "User Interface Design"
    r"visual design",
    r"product builder",
    r"user research",
    r"ux research",
    r"design research",
    r"experience research",
    r"(service|web|communication|creative) design",
    r"\bui ?/?ux\b",  # "UIUX", "UI/UX"
    r"design and research",
    r"\bhci\b", r"human[- ]computer interaction", r"human factors", r"human[- ]centered design",
    r"information architect",  # "Information Architect(ure)"
    r"design technologist",
    r"design system",
    r"\(design\)",  # e.g. KPMG's "Digital Village (Design)"
    # Chinese titles (Taiwan / Hong Kong): UX, UI, interaction, visual, product design, user research
    r"使用者經驗", r"使用者體驗", r"使用者研究", r"介面設計", r"互動設計", r"視覺設計",
    r"產品設計", r"體驗設計", r"用戶體驗", r"用户体验", r"交互设计", r"产品设计", r"用户研究",
]

# Any internship with "design" or "designer" anywhere in the title counts too (the
# intern part is checked separately), unless the title names another design field or
# an engineering/science kind of design, like "Propulsion Design Intern" or
# "Design for Test Intern". A title with UX or product in it already matches above.
GENERIC_DESIGN_PATTERNS = [r"\bdesign(ers?)?\b"]
OTHER_DESIGN_FIELDS = [
    r"graphic", r"industrial", r"interior", r"fashion", r"landscape", r"architectur",
    r"instructional", r"learning", r"packaging", r"lighting", r"textile", r"jewel",
    r"apparel", r"footwear", r"garden", r"kitchen", r"floral", r"print", r"motion",
    r"editorial",
    # engineering / science design
    r"propulsion", r"roadway", r"transportation", r"\btest\b", r"fpga", r"vlsi", r"rtl",
    r"silicon", r"semiconductor", r"layout", r"\bpcb\b", r"electronic", r"dram", r"memory",
    r"protein", r"molecul", r"\bdrug\b", r"automation", r"software", r"analytic",
    r"analyst", r"technical design", r"process design", r"tool design", r"\bpower\b",
    r"\bgas\b", r"utility", r"\brf\b", r"antenna", r"optical", r"\bgame\b", r"level design",
    r"system design", r"validation", r"\bqa\b", r"\bcad\b", r"draft", r"technician",
    r"thermal", r"equipment", r"\bfan\b", r"\br&d\b", r"design (and|&) development",
    r"computational", r"\baudio\b", r"tech design", r"technology design", r"mission design",
    r"\bindex\b",  # S&P Global "Index Design" (financial indices)
    r"\bline design\b",  # Exo "Line Design Services" (power-line engineering)
    # buildings, infrastructure, stores
    r"build", r"construction", r"virtual design", r"bridge", r"highway", r"airfield",
    r"aviation", r"regenerative", r"\bstore\b", r"retail", r"merchandis",
    # course / program design
    r"training", r"program design", r"curriculum",
]

# ...and must NOT match any of these (filters out chip design, "UX Engineer", etc.).
EXCLUDE_PATTERNS = [
    r"engineer",
    r"developer",
    r"verification",
    r"mechanical",
    r"circuit",
    r"asic",
    r"\bchip\b",
    r"analog",
    r"\bic\b",
    r"rfic",
    r"physical design",
    r"digital design",
    r"mixed.signal",
    r"programmer",
    r"civil", r"structural", r"\bwater\b", r"electrical",
    r"talent acquisition", r"recruit",  # e.g. "Talent Acquisition Intern (TikTok-Product and Design)"
    r"product manag",  # e.g. "Product Management Intern, End User Experience"
    r"\bcmf\b", r"colou?rs?,? (and |& )?materials?",  # color, material & finish design
]

# Excluded too, unless the title also has a clear UX term, so "Hardware UX Design Intern"
# or "UX Research Intern, Hardware" count but "Hardware Design Intern" (chips) doesn't.
# Same for brand, graphic and visual design, which the user isn't pursuing ("Graphic &
# Visual Designer Intern" is out, "Graphic Design Intern (UX/UI)" stays).
UX_ONLY_WITH = [r"hardware", r"\bbrand(s|ing)?\b", r"graphic", r"visual"]
CLEAR_UX_TERMS = [
    r"\bux\b", r"\bui\b", r"\bui ?/?ux\b", r"user experience", r"user research",
    r"ux research", r"interaction design", r"human factors", r"\bhci\b",
    r"human[- ]computer interaction", r"human[- ]centered design",
]

# Titles naming only a PhD ("UX Research Intern, PhD") are tagged "PhD"; "MS/PhD" or
# "BS/MS/PhD" are kept because another degree is listed too.
PHD_PATTERNS = [r"\bph\.?\s?d\b", r"doctora(l|te)"]
OTHER_DEGREE_PATTERNS = [
    r"\b(bs|ba|ms|ma|mba|msc|bsc)\b", r"bachelor", r"master", r"undergrad", r"graduate student",
]

# Titles naming only an undergrad degree ("UX Intern - Undergrad Students") are
# tagged "Bachelor's"; "Undergraduate or Graduate" and "BS/MS" are kept.
UNDERGRAD_PATTERNS = [r"undergrad", r"bachelor"]
GRAD_PATTERNS = [
    r"(?<!under)graduate", r"master", r"\b(ms|ma|mba|msc|mfa|mdes|mhci)\b", r"\bph\.?\s?d\b",
]
# Descriptions that ask only for undergrads ("Second-year undergraduate student pursuing a
# Bachelor's degree") are tagged too, unless they also mention a graduate degree.
UNDERGRAD_TEXT_PATTERNS = [
    r"undergraduate students?\b",
    r"(pursuing|enrolled in|working toward)[^.\n]{0,40}(bachelor|undergraduate)",
]
GRAD_TEXT_PATTERNS = [
    r"\bmaster(['’]?s)?\b", r"(?<!under)graduate (student|degree|program|school)",
    r"\b(ms|mba|mfa|mdes|mhci)\b",
    r"\bph\.?\s?d\b",
]
# Descriptions that ask only for PhD students ("Currently pursuing a PhD in statistics")
# are tagged too, unless they also mention a bachelor's or master's.
PHD_TEXT_PATTERNS = [
    r"(pursuing|enrolled in|working towards?|in (the )?process of obtaining)[^.\n]{0,80}\bph\.?\s?d\b",
]
NON_PHD_TEXT_PATTERNS = [
    r"\bbachelor", r"\bmaster(['’]?s)?\b", r"undergrad",
    r"\b(bs|ba|ms|mba|msc|bsc|mfa|mdes|mhci)\b",
]

# A title must match one of these to count as an internship.
INTERN_PATTERNS = [
    r"\bintern(ship)?s?\b", r"co-?op\b", r"\bplacement\b", r"\bsummer 20\d\d\b",
    r"summer (analyst|associate)",  # how banks like JPMorgan name internships
    r"实习", r"實習",  # "intern" in Chinese
]

# Search words for the Taiwan sites, whose titles are in Chinese.
TAIWAN_TERMS = ["設計", "實習", "UX", "UI", "使用者"]

# Which regions to keep. Remote roles are kept when they aren't tied to another country.
REGIONS = ["US", "Hong Kong", "Taiwan"]

# Companies whose job boards are read directly. Add more any time:
# find the company's careers page; if links go to boards.greenhouse.io/<slug>,
# jobs.lever.co/<slug>, jobs.ashbyhq.com/<slug> or jobs.smartrecruiters.com/<slug>,
# add <slug> to that list.
GREENHOUSE = [
    "figma", "airbnb", "stripe", "pinterest", "dropbox", "discord", "duolingo",
    "robinhood", "instacart", "lyft", "reddit", "databricks", "coinbase", "asana",
    "squarespace", "twitch", "gitlab", "affirm", "brex", "chime", "webflow",
    "anthropic", "vercel", "airtable", "gusto", "samsara", "okta", "cloudflare",
    "datadog", "roblox", "waymo", "nextdoor", "doordashusa", "okx", "mercury",
    "scaleai", "faire", "calendly", "intercom", "mongodb", "elastic", "twilio",
    "toast", "peloton", "ideo", "sonyinteractiveentertainmentglobal", "xai", "medium",
    "coursera", "pitchbookdata", "samsungresearchamerica", "samsungsemiconductor",
    "gemini", "upstart", "thoughtworks", "hs", "sharpelectronics",
    "thealleninstitute", "stackadapt", "c3iot", "hubspotjobs", "smartsheet",
    # hardware / devices / robotics / vehicles
    # Nothing (nothing.tech) removed 2026-10: its Greenhouse board is gone and
    # careers.nothing.tech shows no jobs. Re-add once it has a working board.
    "oura", "figureai", "agilityrobotics", "lucidmotors", "nuro", "motional",
    "goprojobs", "andurilindustries",
    # sports / outdoor / fitness brands
    "onrunning", "aloyoga", "gymshark", "vuori", "fanaticsinc", "zwift", "future",
    "bauerhockeycascademaveriklacrosse",
]
LEVER = ["spotify", "palantir", "crypto", "binance", "brooksrunning", "zoox",
         "tri"]  # Toyota Research Institute
ASHBY = [
    "notion", "linear", "ramp", "openai", "perplexity", "miro", "plaid", "wealthsimple",
    "patreon", "Superhuman Platform Inc", "mobbin.com",
    "whoop", "eightsleep", "skydio", "1x", "wayve", "harvey", "amplify",
    "runway-ml", "n8n", "abridge",
    # sports / fitness apps
    "strava", "tonal", "runna", "ladder",
]
# Studios/brands that repost the same job; treated as one company when de-duplicating.
# Companies the user doesn't want, whichever board lists them (matched like the
# industry map: ignoring case, a trailing "Inc."/"Corporation" and parentheses).
SKIP_COMPANIES = ["IBM"]
# Jobs known not to sponsor when the posting doesn't say so (e.g. alert emails have no
# description). Values are the sheet's Key column.
NO_SPONSORSHIP_JOBS = ["cna insurance|technology intern program agile product design",
                       "sequoia|ui ux software intern summer",  # US citizens only
                       "optimum|intern product design",
                       "anduril|product designer intern"]  # U.S. Persons only

# Jobs whose posting asks for undergrads only (or PhDs only) but that we only hear about
# through alert emails we can't read the posting for (Jobright blocks scripts).
WRONG_DEGREE_JOBS = {  # Key -> what the tracker's Degree column shows
    "jewelers mutual group|ux research intern summer of": "Bachelor's",
    "princess cruises|intern ux design": "Bachelor's",  # also listed as Holland America Line
}
# Single postings (by link) that are undergrad-only or PhD-only. Unlike the Keys above,
# a later posting with the same title (say, one open to master's) still gets through.
WRONG_DEGREE_POSTINGS = {
    "https://apply.careers.microsoft.com/careers/job/1970393557114188": "PhD",  # UX Research INTERN, PhD
    "https://apply.careers.microsoft.com/careers/job/1970393557114189": "Bachelor's",  # Product Design INTERN, BS
    "https://jobright.ai/jobs/info/6b171219bacfefb9f725bf0e": "Bachelor's",  # Jobright copy of the one above
}

# The same job under a different title on another board: {new Key: Key already in the sheet}.
SAME_JOBS = {
    # Handshake puts AEP's job number in the title; Jobright doesn't.
    "american electric power|user experience design intern":
        "american electric power|r20054 user experience design intern",
    # Lenny's Jobs says "Design", PTC's posting (via Jobright) says "Designer".
    "ptc|ui ux design intern summer": "ptc|ui ux designer intern summer",
    # Jobright lists one Carnival posting under both brands (the text says "Princess").
    "holland america line|intern ux design": "princess cruises|intern ux design",
    # Jobright relisted Addepar's "Design Intern - Summer 2027" as "Product Design Intern".
    "addepar|product design intern summer": "addepar|design intern summer",
    # Jobright relisted Adobe's "2027 Intern – Product Design" (R173804) as "Product Designer".
    "adobe|intern product designer": "adobe|intern product design",
    # Simplify drops the "(PhD)" from Meta's own title (same posting link).
    "meta|research scientist intern image sensor design and characterization":
        "meta|research scientist intern image sensor design and characterization phd",
    # Jobright adds "Winter 2027" to Skydio's "UX Product Design Intern" (Ashby).
    "skydio|ux product design intern winter": "skydio|ux product design intern",
}

# Careers sites that embed a Greenhouse board (links carry ?gh_jid=): site -> board slug.
# Used to check whether an aggregator's listing is still open.
GREENHOUSE_SITES = {"coinbase.com": "coinbase", "pinterestcareers.com": "pinterest",
                    "careers.duolingo.com": "duolingo"}

COMPANY_ALIASES = {
    "activision blizzard": "activision", "raven software": "activision",
    "treyarch": "activision", "blizzard": "activision", "doordash": "doordash usa",
    # Match Group's Lever board; Jobright lists the same jobs as "Match" or "Tinder".
    "match": "match group", "tinder": "match group",
    # Jobright lists UHS jobs as both "UHS" and "Jobs at UHS".
    "uhs": "jobs at uhs",
    "anduril industries": "anduril",  # Jobright's name for it
}

# Display names for boards whose slug isn't the company name.
NAMES = {"Superhuman Platform Inc": "Superhuman (Grammarly)", "mobbin.com": "Mobbin",
         "whoop": "WHOOP", "eightsleep": "Eight Sleep", "1x": "1X", "zoox": "Zoox",
         "tri": "Toyota Research Institute",
         "goprojobs": "GoPro", "andurilindustries": "Anduril", "onrunning": "On",
         "aloyoga": "Alo Yoga", "fanaticsinc": "Fanatics", "future": "Future (fitness coaching)",
         "bauerhockeycascademaveriklacrosse": "Bauer", "ladder": "Ladder (fitness app)",
         "ajaia": "Ajaia", "runway-ml": "Runway", "n8n": "n8n"}
SMARTRECRUITERS = ["wise", "servicenow", "asics", "salomon", "canva"]
# Workable boards: apply.workable.com/<slug>.
WORKABLE = ["ajaia"]
# Teamtailor career sites (pages show "teamtailor" in their source); read via <base>/jobs.rss.
TEAMTAILOR = [
    {"company": "Treasure AI", "base": "https://jobs.treasure.ai"},
]

# Big-company career sites. "facets" narrows a Workday search (IDs come from the site).
WORKDAY = [
    {"company": "Citi", "host": "citi.wd5.myworkdayjobs.com", "tenant": "citi", "site": "2"},
    {"company": "Capital One", "host": "capitalone.wd12.myworkdayjobs.com",
     "tenant": "capitalone", "site": "Capital_One",
     "facets": {"workerSubType": ["a12c70bf789e10572aab83c4780919ad"]}},
    {"company": "Chewy", "host": "chewy.wd5.myworkdayjobs.com", "tenant": "chewy",
     "site": "External"},
    {"company": "eBay", "host": "ebay.wd5.myworkdayjobs.com", "tenant": "ebay", "site": "apply"},
    {"company": "Samsung", "host": "sec.wd3.myworkdayjobs.com", "tenant": "sec",
     "site": "Samsung_Careers"},
    {"company": "Sony", "host": "sonyglobal.wd1.myworkdayjobs.com", "tenant": "sonyglobal",
     "site": "SonyGlobalCareers"},
    {"company": "NVIDIA", "host": "nvidia.wd5.myworkdayjobs.com", "tenant": "nvidia",
     "site": "NVIDIAExternalCareerSite"},
    {"company": "Adobe", "host": "adobe.wd5.myworkdayjobs.com", "tenant": "adobe",
     "site": "external_experienced"},
    {"company": "Boeing", "host": "boeing.wd1.myworkdayjobs.com", "tenant": "boeing",
     "site": "EXTERNAL_CAREERS"},
    {"company": "Salesforce", "host": "salesforce.wd12.myworkdayjobs.com",
     "tenant": "salesforce", "site": "External_Career_Site",
     "facets": {"workerSubType": ["3a910852b2c31010f48d2cefdccd0000"]}},
    {"company": "Slack", "host": "salesforce.wd12.myworkdayjobs.com", "tenant": "salesforce",
     "site": "Slack"},
    {"company": "Nordstrom", "host": "nordstrom.wd501.myworkdayjobs.com",
     "tenant": "nordstrom", "site": "nordstrom_careers"},
    {"company": "Belkin (Foxconn)", "host": "belkin.wd5.myworkdayjobs.com", "tenant": "belkin",
     "site": "Belkin_Careers"},
    {"company": "Foxconn Interconnect", "host": "belkin.wd5.myworkdayjobs.com",
     "tenant": "belkin", "site": "FIT_Careers"},
    {"company": "PwC", "host": "pwc.wd3.myworkdayjobs.com", "tenant": "pwc",
     "site": "US_Entry_Level_Careers"},
    {"company": "PwC", "host": "pwc.wd3.myworkdayjobs.com", "tenant": "pwc",
     "site": "Global_Campus_Careers"},
    {"company": "PATH", "host": "path.wd1.myworkdayjobs.com", "tenant": "path",
     "site": "External"},
    {"company": "Seattle Children's", "host": "seattlechildrens.wd5.myworkdayjobs.com",
     "tenant": "seattlechildrens", "site": "External"},
    {"company": "Logitech", "host": "logitech.wd5.myworkdayjobs.com", "tenant": "logitech",
     "site": "Logitech"},
    {"company": "Sonos", "host": "sonos.wd1.myworkdayjobs.com", "tenant": "sonos", "site": "Sonos"},
    {"company": "Bose", "host": "boseallaboutme.wd503.myworkdayjobs.com",
     "tenant": "boseallaboutme", "site": "Bose_Careers"},
    {"company": "Dyson", "host": "dyson.wd3.myworkdayjobs.com", "tenant": "dyson",
     "site": "dyson_careers"},
    {"company": "Expedia", "host": "expedia.wd108.myworkdayjobs.com", "tenant": "expedia",
     "site": "search"},
    {"company": "T-Mobile", "host": "tmobile.wd1.myworkdayjobs.com", "tenant": "tmobile",
     "site": "External"},
    {"company": "Pfizer", "host": "pfizer.wd1.myworkdayjobs.com", "tenant": "pfizer",
     "site": "PfizerCareers"},
    {"company": "Disney", "host": "disney.wd5.myworkdayjobs.com", "tenant": "disney",
     "site": "disneycareer"},
    {"company": "Johnson & Johnson", "host": "jj.wd5.myworkdayjobs.com", "tenant": "jj",
     "site": "JJ", "facets": {"jobFamilyGroup": ["604dc786859810010c31cac940da0000"]},
     "scan_all": True},  # "Career Programs" = internships, co-ops, grad programs
    {"company": "F5", "host": "ffive.wd5.myworkdayjobs.com", "tenant": "ffive",
     "site": "f5jobs"},
    {"company": "Blue Origin", "host": "blueorigin.wd5.myworkdayjobs.com",
     "tenant": "blueorigin", "site": "BlueOrigin"},
    {"company": "Trimble", "host": "trimble.wd1.myworkdayjobs.com", "tenant": "trimble",
     "site": "TrimbleCareers"},
    {"company": "Rolls-Royce", "host": "rollsroyce.wd3.myworkdayjobs.com", "tenant": "rollsroyce",
     "site": "Intern_Graduate"},
    {"company": "Rolls-Royce", "host": "rollsroyce.wd3.myworkdayjobs.com", "tenant": "rollsroyce",
     "site": "professional"},
    # sports / outdoor brands
    {"company": "Nike", "host": "nike.wd1.myworkdayjobs.com", "tenant": "nike", "site": "nke"},
    {"company": "Deckers (HOKA, UGG, Teva)", "host": "deckers.wd5.myworkdayjobs.com",
     "tenant": "deckers", "site": "deckers"},
    {"company": "VF (The North Face, Vans, Timberland)", "host": "vfc.wd5.myworkdayjobs.com",
     "tenant": "vfc", "site": "vfc_careers"},
    {"company": "Columbia Sportswear", "host": "columbiasportswearcompany.wd5.myworkdayjobs.com",
     "tenant": "columbiasportswearcompany", "site": "CSC_Careers"},
    {"company": "Specialized", "host": "specialized.wd5.myworkdayjobs.com", "tenant": "specialized",
     "site": "specialized_external_career_site"},
    {"company": "Trek", "host": "trekbikes.wd1.myworkdayjobs.com", "tenant": "trekbikes",
     "site": "trek"},
    {"company": "YETI", "host": "yeticoolers.wd5.myworkdayjobs.com", "tenant": "yeticoolers",
     "site": "yeti"},
    {"company": "Academy Sports + Outdoors", "host": "academy.wd1.myworkdayjobs.com",
     "tenant": "academy", "site": "Careers"},
]
ORACLE = [
    {"company": "JPMorgan Chase", "host": "jpmc.fa.oraclecloud.com", "site": "CX_1001"},
    {"company": "Dell", "host": "enterpriseplatform.dell.com", "site": "CX_1001",
     "url_site": "careers"},
    {"company": "Ford", "host": "efds.fa.em5.oraclecloud.com", "site": "CX_1"},
    {"company": "Uber", "host": "iaziqy.fa.ocs.oraclecloud.com", "site": "CX_1",
     "url_site": "UberCareers"},
]
JIBE = [
    {"company": "DocuSign", "base": "https://careers.docusign.com"},
    {"company": "GitHub", "base": "https://www.github.careers"},
    {"company": "Garmin", "base": "https://careers.garmin.com",
     "job_url": "https://careers.garmin.com/jobs/{req_id}?lang=en-us"},
    {"company": "Rivian", "base": "https://careers.rivian.com",
     "job_url": "https://careers.rivian.com/careers-home/jobs/{req_id}?lang=en-us"},
]
EIGHTFOLD = [
    {"company": "Eaton", "base": "https://eaton.eightfold.ai", "domain": "eaton.com"},
]
# Classic iCIMS boards (links go to <name>.icims.com/jobs/...).
# Radancy (TalentBrew) career sites, e.g. jobs.<company>.com/en/search-jobs.
RADANCY = [
    {"company": "Carrier", "base": "https://jobs.carrier.com/en"},
]
ICIMS = [
    {"company": "Cotiviti", "base": "https://careers-cotiviti.icims.com"},
    {"company": "Cotiviti", "base": "https://globalcareers-cotiviti.icims.com"},
    {"company": "Allegis Group", "base": "https://careers-allegisgroup.icims.com"},
]
PHENOM = [
    {"company": "Honda", "base": "https://careers.honda.com"},
    # Activision's job pages 404 under /us/en/ (seen 2026-12-12); /job/<id> works.
    {"company": "Activision", "base": "https://careers.activision.com", "path": ""},
    {"company": "Blizzard", "base": "https://careers.blizzard.com"},
    {"company": "BCG", "base": "https://careers.bcg.com", "lang": "en_global",
     "country": "global", "path": "global/en", "id_field": "jobSeqNo"},
    {"company": "New Balance", "base": "https://jobs.newbalance.com", "lang": "en_global",
     "country": "global", "path": "global/en"},
]
SUCCESSFACTORS = [
    {"company": "TSMC", "search": "https://ro.careers.tsmc.com/search/"},
    {"company": "EY", "search": "https://careers.ey.com/ey/search/",
     "locations": ["United States", "Hong Kong"]},
    {"company": "Under Armour", "search": "https://careers.underarmour.com/search/"},
    {"company": "adidas", "search": "https://jobs.adidas-group.com/search/"},
]
NEOGOV = [
    {"company": "City of Seattle", "agency": "seattle", "location": "Seattle, WA"},
    {"company": "City of Bellevue", "agency": "bellevuewa", "location": "Bellevue, WA"},
]
# Foxconn group Taiwan sites.
ISITE = [
    {"company": "Foxconn (Hon Hai)", "api": "https://recruit.foxconn.com/hh_recruit_tw_api/portal_api",
     "web": "https://recruit.foxconn.com/isite-web-tw"},
    {"company": "Foxconn Interconnect", "api": "https://recruit.one-fit.com/recruit-api/portal_api",
     "web": "https://recruit.one-fit.com/isite-web-tw"},
]
# Moka sites (Hong Kong / China). "all_intern" = the whole site is internships/graduates.
MOKA = [
    {"company": "PwC", "org": "pwc", "site": 148260, "location": "Hong Kong", "all_intern": True},
    {"company": "KPMG", "org": "kpmg", "site": 74217, "location": "Hong Kong", "all_intern": True},
]

# SimplifyJobs' community-maintained internship list (mostly tech, US/Canada).
SIMPLIFY_URL = (
    "https://raw.githubusercontent.com/SimplifyJobs/Summer2027-Internships/"
    "dev/.github/scripts/listings.json"
)

# Industry shown in the Google Sheet tracker. Names are matched ignoring case, a trailing
# "Inc."/"Corporation"/"LLC"/"USA" and anything in parentheses; unlisted companies are left
# blank there (fill them in by hand, or add them here).
INDUSTRIES = {
    "Tech & Software": [
        "1Password", "Adobe", "Amazon", "Amplify", "Anthropic", "Atlassian", "Canva",
        "Colibri Group", "Databricks", "DemaDose", "Dice", "DoorDash", "Duolingo", "Esri",
        "Figma", "Flick", "FutureSelf™", "Google", "HP IQ", "IBM", "Ibotta", "Illumio",
        "Immuta", "iSlide", "Medium", "Meta", "Microsoft", "Minitab", "MongoDB", "n8n",
        "NLP Logix", "Nominal", "Notion", "Nutanix", "OpenAI", "OpenArt AI", "OpenSesame",
        "Palantir", "Patreon", "Pattern", "Pinterest", "Quip", "Read AI", "Red Hat",
        "Reddit", "Runway", "Salesforce", "SAS - Data and AI Solutions", "SeatGeek",
        "Shopify", "Siemens Digital Industries Software", "Sigma", "Slack", "Spira AI",
        "Superhuman", "Teradata", "The Browser Company", "TikTok", "Tractian", "Tumblr",
        "UserZoom", "Veeam Software", "Workiva", "Workshop", "Zillow", "ZOVU",
    ],
    "Finance & Fintech": [
        "Addepar", "Axos Bank", "Brim Financial", "Coinbase", "Gemini", "Goldman Sachs",
        "IBKR", "ICE", "Intuit", "Morningstar", "Niural", "Q2", "Robinhood",
        "Rocket Companies", "S&P Global", "State Street",
    ],
    "Insurance": [
        "Auto-Owners Insurance", "CNA Insurance", "Health Care Service Corporation",
        "National Life Insurance Company", "State Farm", "Western National Insurance",
    ],
    "Automotive & Mobility": [
        "General Motors", "Gentex", "Honda", "Hyundai Motor Company", "Lucid Motors",
        "Rivian", "Scout Motors", "Subaru", "Tesla", "Toyota Research Institute", "Waymo",
        "Zoox",
    ],
    "Aerospace & Defense": [
        "Anduril", "Anduril Industries", "Gulfstream Aerospace", "REGENT", "Rolls-Royce",
        "Skydio",
    ],
    "Hardware & Electronics": [
        "Dell", "Garmin", "HP", "Logitech", "Matic", "Mouser", "NVIDIA", "Quantinuum",
        "Shure", "Skyworks", "Vertiv", "Yoto",
    ],
    "Manufacturing & Industrial": [
        "3M", "AFL", "Allegion", "Carrier", "Crown Equipment", "Elkay Manufacturing",
        "Grainger", "Haworth", "Honeywell", "Hubbell Incorporated", "James Hardie",
        "Keen Project Solutions", "Oshkosh", "Stanley Black & Decker",
    ],
    "Retail & Consumer Goods": [
        "Cityfurnish", "Clark Associates", "Colony Brands", "Do it Best", "Golden Hippo®",
        "Hy-Vee", "Keurig", "Keurig Dr Pepper", "Love's Travel Stops & Country Stores",
        "Mars", "Meijer", "Pilot Company", "Procter & Gamble", "SharkNinja",
        "Simon Property Group", "Target", "The Home Depot", "The Optical Foundry",
        "Trinidad Benham", "Uline", "Wawa", "WebstaurantStore", "ŌU | TCM Wellness Ritual",
    ],
    "Games, Media & Entertainment": [
        "Activision", "Aviagames", "Blizzard", "CHAO.S PR", "Disney", "Dow Jones",
        "NBCUniversal", "Nintendo", "Roblox", "Sourcebooks", "The New York Times", "Twitch",
    ],
    "Healthcare & Medical": [
        "Abridge", "Absci", "Alcon", "Bask Health", "Innovaccer", "Labcorp", "Pfizer",
        "Philips", "Resilience", "Stryker",
    ],
    "Energy & Utilities": [
        "American Electric Power", "Duke Energy",
    ],
    "Airlines & Travel": [
        "Delta Air Lines", "Southwest Airlines", "United Airlines",
    ],
    "Consulting & Services": [
        "Accenture", "Athena Global Advisors", "Becklar", "Bound",
        "Dimensional Innovations", "DMS International", "Gallup", "Harvey Nash", "HDR",
        "KPMG", "Marketeq Talent", "Morgan Philips Group", "Mueller Communications",
        "Product Manager Accelerator", "Reingold", "Ryan", "SoTalent", "UDig", "Vermilion",
        "World Wide Technology",
    ],
    "Government & Nonprofit": [
        "Answers in Genesis Group", "Digital4Good + #ICANHELP", "Dynamic Catholic",
        "Federal Reserve Bank of Atlanta", "Federal Reserve Bank of San Francisco",
        "Federal Reserve Board", "Idaho National Laboratory",
        "International Justice Mission", "Southern Poverty Law Center",
        "Thaddeus Resource Center",
    ],
    "Telecommunications": [
        "Optimum", "T-Mobile",
    ],
}

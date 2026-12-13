from pathlib import Path
import sys

root = Path(sys.argv[1])
html_path = root / "index.html"
html = html_path.read_text(encoding="utf-8")

if "bopster-integration.css" not in html:
    html = html.replace("</head>", '<link rel="stylesheet" href="./bopster-integration.css">\\n</head>')
if "bopster-integration.js" not in html:
    html = html.replace("</body>", '<script src="./bopster-integration.js"></script>\\n</body>')
if 'new URLSearchParams(location.search).has("embed")' not in html:
    html = html.replace("<body>", '<body><script>if(new URLSearchParams(location.search).has("embed"))document.documentElement.classList.add("hb-embedded");</script>')
html = html.replace("</style>", 'html.hb-embedded,html.hb-embedded body{height:100%;min-height:100%;overflow:auto}html.hb-embedded header,html.hb-embedded footer{display:none!important}html.hb-embedded main{padding:8px;margin:0;max-width:none}html.hb-embedded .hero{display:none}html.hb-embedded .panel{padding:12px;border-radius:14px}</style>')
html_path.write_text(html, encoding="utf-8")

# Keep the original independent random draw: every category remains equally likely
# on every spin, and repeated categories are allowed.
app_path = root / "app.js"
app = app_path.read_text(encoding="utf-8")
if "function spin(){" not in app or "Math.random()*5" not in app:
    raise SystemExit("Expected original independent random category draw was not found.")
if "categoryDeck.pop()" in app or "categoryDeckMode" in app:
    raise SystemExit("Unexpected category deck logic found; refusing to build.")
print("PWA patched; original independent category randomizer preserved.")

from pathlib import Path
import sys
root=Path(sys.argv[1]); h=root/"index.html"
s=h.read_text(encoding="utf-8")
if "bopster-integration.css" not in s:
    s=s.replace("</head>",'<link rel="stylesheet" href="./bopster-integration.css">\n</head>')
if "bopster-integration.js" not in s:
    s=s.replace("</body>",'<script src="./bopster-integration.js"></script>\n</body>')
if 'new URLSearchParams(location.search).has("embed")' not in s:
    s=s.replace("<body>",'<body><script>if(new URLSearchParams(location.search).has("embed"))document.documentElement.classList.add("hb-embedded");</script>')
s=s.replace("</style>",'html.hb-embedded,html.hb-embedded body{height:100%;min-height:100%;overflow:auto}html.hb-embedded header,html.hb-embedded footer{display:none!important}html.hb-embedded main{padding:8px;margin:0;max-width:none}html.hb-embedded .hero{display:none}html.hb-embedded .panel{padding:12px;border-radius:14px}</style>')
h.write_text(s,encoding="utf-8")

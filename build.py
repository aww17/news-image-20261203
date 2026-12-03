#!/usr/bin/env python3
"""Build the newspaper front page for Thursday 3 December 2026.

Writes entry.html beside this file, then renders it to entry.png at exactly
1024x1024 using the cached Chromium headless shell. Standard library only.
"""

import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("CHROME_BIN", "")


def find_chrome():
    """Locate a headless Chromium binary, cached under ~/.cache/ms-playwright."""
    if ROOT and os.path.exists(ROOT):
        return ROOT
    cache = os.path.join(os.path.expanduser("~"), ".cache", "ms-playwright")
    names = ["chromium_headless_shell-1255", "chromium_headless_shell-1194"]
    candidates = []
    for name in names:
        d = os.path.join(cache, name, "chrome-headless-shell-linux64",
                         "chrome-headless-shell")
        candidates.append(d)
    for d in sorted(os.listdir(cache)) if os.path.isdir(cache) else []:
        if d.startswith("chromium_headless_shell"):
            candidates.append(os.path.join(cache, d, "chrome-headless-shell-linux64",
                                           "chrome-headless-shell"))
        if d.startswith("chromium-"):
            candidates.append(os.path.join(cache, d, "chrome-linux", "chrome"))
    for c in candidates:
        if os.path.isfile(c) and os.access(c, os.X_OK):
            return c
    found = shutil.which("chrome-headless-shell") or shutil.which("chromium") or \
        shutil.which("chromium-browser") or shutil.which("google-chrome")
    if found:
        return found
    raise SystemExit("no Chromium binary found")


LEAD = {
    "kicker": "BEIJING",
    "headline": "Kim makes first state visit to China in 15 years",
    "fact": ("North Korean leader Kim Jong Un meets Xi Jinping in Beijing on "
             "his first state visit to China in 15 years; Xi pledges steadfast "
             "support as the two agree to tighten ties."),
}

BRIEFS = [
    {"kicker": "WASHINGTON",
     "headline": "Senate passes Epstein files bill, sends it to Trump",
     "fact": ("The US Senate passes a bill letting states and victims sue for "
              "the release of the Epstein files and sends it to President Trump.")},
    {"kicker": "SYRIA",
     "headline": "Trump authorizes US military aid to Syria",
     "fact": ("President Trump authorizes US military aid to Syria as "
              "Washington deepens its engagement with Damascus.")},
    {"kicker": "CALIFORNIA",
     "headline": "Storm brings floods and mudslides to Southern California",
     "fact": ("Extreme rainfall slams Southern California with life-threatening "
              "flash floods and mudslides as a powerful winter storm hits the coast.")},
    {"kicker": "HAITI",
     "headline": "Haiti opens new public hospital in triumph over gangs",
     "fact": ("Haiti opens a new public hospital, a major triumph over the "
              "violent gangs that have gripped the country.")},
    {"kicker": "SPACE",
     "headline": "Pentagon says China recently tested a space weapon",
     "fact": ("The Pentagon says China recently tested a space weapon, in a new "
              "warning about the militarization of orbit.")},
    {"kicker": "INDIA",
     "headline": "India to build new nuclear-powered submarines",
     "fact": ("Navy Chief Admiral Krishna Swaminathan confirms India will build "
              "a new generation of indigenously designed nuclear-powered "
              "ballistic missile submarines.")},
]

FOOTER = ("All events of Thursday 3 December 2026. Sources: Associated Press, "
          "Agence France-Presse, Reuters, Manila Times, Qatar Tribune, Mathrubhumi.")


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body {
  width: 1024px; height: 1024px; overflow: hidden;
  background: #ffffff; color: #0c1a3a;
  font-family: "DejaVu Sans", sans-serif;
  -webkit-font-smoothing: antialiased;
}
.page {
  width: 1024px; height: 1024px;
  padding: 26px 46px 22px 46px;
  display: flex; flex-direction: column;
}
.masthead {
  text-align: center;
  padding-bottom: 10px;
}
.masthead h1 {
  font-size: 46px; font-weight: 700; letter-spacing: 1px;
  line-height: 1; text-transform: uppercase;
}
.rule {
  border: 0; border-top: 3px solid #0c1a3a; margin-top: 10px;
}
.rule.thin { border-top-width: 1px; }
.date {
  text-align: center; padding: 9px 0 3px 0;
}
.date h2 {
  font-size: 33px; font-weight: 700; letter-spacing: 2px; line-height: 1;
}
.standfirst {
  text-align: center; font-style: italic; font-size: 17px;
  padding: 9px 0 12px 0;
}
.lead {
  border-top: 3px solid #0c1a3a; padding-top: 12px;
}
.kicker {
  color: #b3121b; font-weight: 700; font-size: 14px;
  letter-spacing: 2px; text-transform: uppercase;
}
.lead .kicker { font-size: 16px; }
.lead h3 {
  font-size: 40px; font-weight: 700; line-height: 1.05;
  padding: 6px 0 8px 0;
}
.lead p { font-size: 18px; line-height: 1.34; }
.grid {
  border-top: 1px solid #0c1a3a;
  margin-top: 18px; padding-top: 18px;
  display: grid; grid-template-columns: 1fr 1fr;
  column-gap: 40px; row-gap: 0;
  flex: 1 1 auto;
  align-content: space-between;
  padding-bottom: 6px;
}
.brief {
  padding: 0 0 14px 0;
}
.brief h4 {
  font-size: 23px; font-weight: 700; line-height: 1.14;
  padding: 4px 0 7px 0;
}
.brief p { font-size: 15.5px; line-height: 1.34; }
.brief:nth-child(odd) { padding-right: 2px; }
.brief:nth-child(even) { padding-left: 2px; }
.footer {
  margin-top: auto;
  border-top: 1px solid #0c1a3a;
  padding-top: 9px;
  text-align: center;
}
.footer p { font-size: 12.5px; line-height: 1.35; color: #0c1a3a; }
"""


def build_html():
    briefs = "\n".join(
        f'<div class="brief"><div class="kicker">{esc(b["kicker"])}</div>'
        f'<h4>{esc(b["headline"])}</h4><p>{esc(b["fact"])}</p></div>'
        for b in BRIEFS
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>The World in One Page</title>
<style>{CSS}</style>
</head>
<body>
<div class="page">
  <header class="masthead">
    <h1>The World in One Page</h1>
    <hr class="rule">
  </header>
  <div class="date"><h2>Thursday 3 December 2026</h2></div>
  <div class="standfirst">The day in seven stories</div>
  <section class="lead">
    <div class="kicker">{esc(LEAD["kicker"])}</div>
    <h3>{esc(LEAD["headline"])}</h3>
    <p>{esc(LEAD["fact"])}</p>
  </section>
  <section class="grid">
{briefs}
  </section>
  <footer class="footer">
    <hr class="rule thin">
    <p>{esc(FOOTER)}</p>
  </footer>
</div>
</body>
</html>
"""


def render(chrome, html_path, out_path):
    profile = tempfile.mkdtemp(prefix="chr-")
    cmd = [
        chrome,
        "--headless",
        "--disable-gpu",
        "--no-sandbox",
        "--hide-scrollbars",
        "--force-device-scale-factor=1",
        "--window-size=1024,1024",
        "--screenshot=" + out_path,
        "--user-data-dir=" + profile,
        "--allow-file-access-from-files",
        "file://" + html_path,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if not os.path.exists(out_path):
        sys.stderr.write(res.stdout + res.stderr)
        raise SystemExit("render failed")
    shutil.rmtree(profile, ignore_errors=True)


def main():
    html = build_html()
    html_path = os.path.join(HERE, "entry.html")
    with open(html_path, "w", encoding="utf-8") as fh:
        fh.write(html)
    chrome = find_chrome()
    out = os.path.join(HERE, "entry.png")
    render(chrome, html_path, out)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()

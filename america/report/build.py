#!/usr/bin/env python3
"""Build the America report.

--check prints the plan and writes nothing.
--assemble writes HTML and, when Chrome is installed, a PDF.
--place keeps the PDF at report/america_report.pdf when it is under
about 5 MB and inside the 190–200 page allotment. A larger file goes to
the bot archive instead. The ten unit grades are not edited.
"""
import argparse
import csv
import html
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
HEART = HERE.parents[1]
REPO = HEART.parent
CAP_PAGES = 200
TARGET_LO = 190
TARGET_HI = 200
WORDS_PER_PAGE = 450
BYTE_LIMIT = 5_000_000
ARCHIVE = Path("/cursor/stores/bot/arutha_archive/america_report/america_report.pdf")
REPO_PDF = HERE / "america_report.pdf"
COVER_FILE = HERE / "cover.html"
CONTENT_IN = 9.66

PROSE = [
    ("coversheet", "Cover sheet", ["america/COVER_SHEET.md"]),
    ("constitution", "The Constitution", ["constitution/constitution.md", "constitution/VERIFICATION.md"]),
    ("military", "The armed forces, as an org chart", []),
    ("succession", "Presidential succession", ["succession/SUCCESSION_LINE.md", "succession/VACANCY_TRACKER.md"]),
    ("federal", "The federal tree", ["federal_tree/federal_tree.md"]),
    ("agencies", "Agency succession", ["agency_succession/AGENCY_ORDERS.md"]),
    ("functions", "Essential functions", ["essential_functions/ESSENTIAL_FUNCTIONS.md"]),
    ("branches", "The three branches", ["three_branch/THREE_BRANCH_CONTINUITY.md"]),
    ("code", "The U.S. Code manifest", ["us_code/README.md", "us_code/MANIFEST.md"]),
    ("california", "California", ["california/CA_CONTINUITY.md"]),
    ("sources", "Sources", ["america/10_sources/README.md"]),
]
COVER = "america/COVER_SHEET.md"
ORGS = HERE.parent / "06_military_org_chart" / "orgs_public.csv"
SEATS = HERE.parent / "06_military_org_chart" / "leaders_public.csv"

TOKEN = re.compile(r"`([^`]+)`|\[([^\]]+)\]\(([^)\s]+)\)|\*\*([^*]+)\*\*|(?<!\*)\*([^*]+)\*(?!\*)")


def words(text):
    return len(text.split())


def load(rel):
    path = HEART / rel
    if not path.is_file():
        return None
    return path.read_text(encoding="utf-8", errors="replace")


def inline(text):
    parts = []
    pos = 0
    for match in TOKEN.finditer(text):
        parts.append(html.escape(text[pos:match.start()]))
        if match.group(1) is not None:
            parts.append(f"<code>{html.escape(match.group(1))}</code>")
        elif match.group(2) is not None:
            href = html.escape(match.group(3), quote=True)
            parts.append(f'<a href="{href}">{html.escape(match.group(2))}</a>')
        elif match.group(4) is not None:
            parts.append(f"<strong>{html.escape(match.group(4))}</strong>")
        else:
            parts.append(f"<em>{html.escape(match.group(5))}</em>")
        pos = match.end()
    parts.append(html.escape(text[pos:]))
    return "".join(parts).replace("&lt;br&gt;", "<br>").replace("&lt;br/&gt;", "<br>")


def is_rule(line):
    stripped = line.strip()
    return stripped in ("---", "***", "___") or (
        set(stripped) <= {"-", " "} and stripped.count("-") >= 3 and "|" not in stripped
    )


def is_sep(line):
    cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells)


def md_to_html(text):
    lines = text.replace("\r\n", "\n").split("\n")
    out = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            buff = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                buff.append(lines[i])
                i += 1
            i += 1
            out.append(f"<pre>{html.escape(chr(10).join(buff))}</pre>")
            continue
        if not line.strip() or is_rule(line):
            i += 1
            continue
        if line.startswith("#"):
            level = min(4, len(line) - len(line.lstrip("#")) + 1)
            title = line.lstrip("#").strip()
            out.append(f"<h{level}>{inline(title)}</h{level}>")
            i += 1
            continue
        if line.lstrip().startswith("|") and i + 1 < len(lines) and is_sep(lines[i + 1]):
            header = [cell.strip() for cell in line.strip().strip("|").split("|")]
            i += 2
            body = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                body.append([cell.strip() for cell in lines[i].strip().strip("|").split("|")])
                i += 1
            rows = ["<table><thead><tr>"]
            rows.extend(f"<th>{inline(cell)}</th>" for cell in header)
            rows.append("</tr></thead><tbody>")
            for row in body:
                rows.append("<tr>")
                rows.extend(f"<td>{inline(cell)}</td>" for cell in row)
                rows.append("</tr>")
            rows.append("</tbody></table>")
            out.append("".join(rows))
            continue
        stripped = line.lstrip()
        if stripped.startswith(("- ", "* ")):
            items = []
            while i < len(lines) and lines[i].lstrip().startswith(("- ", "* ")):
                items.append(lines[i].lstrip()[2:].strip())
                i += 1
            lis = "".join(f"<li>{inline(item)}</li>" for item in items)
            out.append(f"<ul>{lis}</ul>")
            continue
        if re.match(r"\d+\.\s", stripped):
            items = []
            while i < len(lines) and re.match(r"\d+\.\s", lines[i].lstrip()):
                items.append(re.sub(r"^\d+\.\s*", "", lines[i].lstrip()))
                i += 1
            lis = "".join(f"<li>{inline(item)}</li>" for item in items)
            out.append(f"<ol>{lis}</ol>")
            continue
        buff = [line.strip()]
        i += 1
        while i < len(lines) and lines[i].strip() and not lines[i].startswith(("#", "```", "|", "- ", "* ")) and not re.match(r"\d+\.\s", lines[i].lstrip()) and not is_rule(lines[i]):
            buff.append(lines[i].strip())
            i += 1
        out.append(f"<p>{inline(' '.join(buff))}</p>")
    return "\n".join(out)


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def layout_groups(n, fours, first=2):
    """Page groups for the org chart. The first page holds the heading and `first` cards.

    A uniform card height can land on about 164 pages (4 cards) or about 206 (3 cards).
    Mixing those two page sizes is what reaches 190–200. `fours` is how many of the
    later pages hold 4 cards. The rest hold 3. `fours` has to be a multiple of 3.
    """
    rest = n - first
    if fours < 0 or 4 * fours > rest or (rest - 4 * fours) % 3:
        return None
    threes = (rest - 4 * fours) // 3
    return [first] + [3] * threes + [4] * fours


def org_html(fours, title, first_section=False):
    orgs = read_csv(ORGS)
    seats = {row["org_id"]: row for row in read_csv(SEATS)} if SEATS.is_file() else {}
    names = {row["id"]: row["name"] for row in orgs}
    ids = set(names)
    kids = {"": []}
    for row in orgs:
        kids.setdefault(row["id"], [])
        parent = row["parent_id"] if row["parent_id"] in ids else ""
        kids.setdefault(parent, []).append(row)
    ordered = []

    def walk(parent, depth):
        for row in kids.get(parent, []):
            ordered.append((depth, row))
            walk(row["id"], depth + 1)

    walk("", 0)
    groups = layout_groups(len(ordered), fours)
    if groups is None:
        raise SystemExit(f"Org-chart layout does not divide {len(ordered)} cards with fours={fours}.")
    heights = {2: 2.70, 3: 2.85, 4: 2.05}

    def card(depth, row, group_size):
        parent = names.get(row["parent_id"], "—")
        seat = seats.get(row["id"])
        if seat and seat["status"] == "VERIFIED" and seat["holder"]:
            who = " ".join(part for part in (seat["rank"], seat["holder"]) if part).strip()
            leader = f"<p class=\"seat\">{html.escape(seat['office'])}: {html.escape(who)}. VERIFIED, {html.escape(seat['checked_date'])}.</p>"
        elif seat and seat["seat_state"] == "vacant":
            leader = f"<p class=\"seat\">{html.escape(seat['office'])}: vacant. VERIFIED, {html.escape(seat['checked_date'])}.</p>"
        elif seat:
            leader = f"<p class=\"seat\">{html.escape(seat['office'])}: UNVERIFIED, {html.escape(seat['checked_date'])}. No holder is named.</p>"
        else:
            leader = ""
        pad = min(depth, 6) * 8
        return (
            f"<article class=\"org\" style=\"margin-left:{pad}pt;height:{heights[group_size]:.2f}in\">"
            f"<h3>{html.escape(row['name'])}</h3>"
            f"<p class=\"meta\">{html.escape(row['echelon'])} · {html.escape(row['service'])} · {html.escape(row['type'])}</p>"
            f"<p class=\"meta\">Parent: {html.escape(parent)}</p>"
            f"<p class=\"meta\">Legal basis: {html.escape(row['legal_basis'] or '—')}</p>"
            f"<p class=\"meta\">{html.escape(row['status'])} · parent check {html.escape(row['parent_check'])}</p>"
            f"{leader}</article>"
        )

    klass = "chap first" if first_section else "chap"
    parts = []
    cursor = 0
    for page_index, group_size in enumerate(groups):
        chunk = ordered[cursor:cursor + group_size]
        cursor += group_size
        parts.append("<div class=\"orgpage\">")
        if page_index == 0:
            parts.append(f"<h1 class=\"{klass} inside\" id=\"sec-military\">{html.escape(title)}</h1>")
            parts.append("<p class=\"kicker\">Record military</p>")
            checks = {}
            for _depth, row in ordered:
                label = row["parent_check"] or "—"
                checks[label] = checks.get(label, 0) + 1
            check_line = ", ".join(f"{label} {checks[label]}" for label in ("yes", "implied", "unchecked", "no", "n/a") if checks.get(label))
            parts.append(
                "<p class=\"lede\">"
                f"{len(ordered)} organizations, in public columns only. Parent links: {html.escape(check_line)}. "
                "Leader seats are the President, the civilian head of the department, the Joint Chiefs, "
                "the service chiefs, and combatant commanders. A seat is named only when an official page "
                "read on December 9, 2026 names the holder. Unit-level personnel are not listed. "
                "Echelon labels are copied as they stand. "
                "Parent calls of December 9, 2026: AFSPACE is not a separate organization. It is an alternate "
                "designation of First Air Force (AFNORTH and AFSPACE), a component of NORTHCOM and SPACECOM "
                "(af.mil, May 13, 2022). The 25th Infantry Division stays under I Corps, and that parent link is implied. "
                "Eighth Army stays under the Army root. A 2023 USARPAC brochure places Eighth Army under USARPAC, "
                "and that conflicts with the “less the Korean Peninsula” wording on army.mil/organization. "
                "Current as of December 9, 2026.</p>"
            )
        for depth, row in chunk:
            parts.append(card(depth, row, group_size))
        parts.append("</div>")
    if cursor != len(ordered):
        raise SystemExit("Org-chart layout did not cover every organization.")
    return "\n".join(parts), len(ordered), len(seats), groups


def section_html(key, title, rels, fours, first=False):
    if key == "military":
        chart, _count, _seats, _groups = org_html(fours, title, first_section=first)
        return chart
    klass = "chap first" if first else "chap"
    body = [
        f"<h1 class=\"{klass}\" id=\"sec-{html.escape(key)}\">{html.escape(title)}</h1>",
        f"<p class=\"kicker\">Record {html.escape(key)}</p>",
    ]
    missing = False
    for rel in rels:
        text = load(rel)
        if text is None:
            body.append(f"<p>Missing: {html.escape(rel)}</p>")
            missing = True
            continue
        body.append(f"<h2 class=\"file\">{html.escape(rel)}</h2>")
        body.append(md_to_html(text))
    if missing and not rels:
        body.append("<p>Missing source.</p>")
    return "\n".join(body)


def document(fours, ranges, cover_pages):
    toc_rows = [
        f"<tr><td>Cover</td><td class=\"num\">{html.escape(ranges.get('cover', '1'))}</td></tr>"
    ]
    for key, title, _rels in PROSE:
        span = ranges.get(key, "…")
        toc_rows.append(f"<tr><td>{html.escape(title)}</td><td class=\"num\">{html.escape(span)}</td></tr>")
    toc_rows.insert(2, f"<tr><td>Contents</td><td class=\"num\">{html.escape(ranges.get('contents', '…'))}</td></tr>")
    parts = [
        "<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"utf-8\">",
        "<title>America: how the U.S. government keeps going</title>",
        "<style>",
        "@page{size:Letter;margin:0.62in 0.68in 0.72in 0.68in;",
        "@bottom-center{content:counter(page);font-family:Inter,sans-serif;font-size:8pt;color:#6B7785}",
        "@bottom-left{content:\"USA  ·  how the U.S. government keeps going\";font-family:Inter,sans-serif;font-size:7.5pt;color:#9aa5b1}",
        "@bottom-right{content:\"Public sources only  ·  December 9, 2026\";font-family:Inter,sans-serif;font-size:7.5pt;color:#9aa5b1}}",
        f"html{{counter-reset:page {cover_pages}}}",
        "*{box-sizing:border-box}html,body{margin:0;padding:0}",
        "body{font-family:\"Liberation Serif\",Georgia,serif;font-size:10.5pt;line-height:1.42;color:#1d2b3a}",
        "h1,h2,h3,.meta,.seat,.mark,.toc,table{font-family:Inter,\"Liberation Sans\",sans-serif}",
        "a{color:#0B2545;word-break:break-all}",
        "h1.chap{font-size:20pt;color:#0B2545;margin:0 0 4pt;break-before:page;break-after:avoid;line-height:1.15}",
        "h1.chap.first{break-before:auto}",
        "h2{font-size:13pt;color:#0B2545;margin:12pt 0 4pt;break-after:avoid}",
        "h3{font-size:11pt;color:#13315C;margin:8pt 0 3pt;break-after:avoid}",
        "h4{font-size:10.5pt;margin:8pt 0 3pt}",
        "p{margin:0 0 6pt;orphans:3;widows:3}",
        "ul,ol{margin:0 0 8pt;padding-left:1.1em}li{margin:0 0 2pt}",
        "table{border-collapse:collapse;width:100%;margin:6pt 0 10pt;font-size:8pt;line-height:1.3}",
        "th{background:#0B2545;color:#fff;text-align:left;padding:3pt 4pt}",
        "td{border-bottom:1px solid #d5dbe3;padding:2.5pt 4pt;vertical-align:top}",
        "pre{white-space:pre-wrap;font:7.6pt/1.35 \"Liberation Mono\",monospace;background:#F3F5F8;padding:6pt}",
        ".lede{font-size:11pt;border-left:3px solid #C9A227;padding-left:8pt}",
        ".kicker{font-size:8pt;color:#9a7a10;margin:0 0 6pt;break-after:avoid}",
        ".toc{break-before:page} .toc h1{break-before:auto;font-size:20pt;color:#0B2545;margin:0 0 8pt}",
        ".toc table td.num{text-align:right;white-space:nowrap;width:18%}",
        ".orgpage{break-before:page}",
        "h1.chap.inside{break-before:auto}",
        ".org{break-inside:avoid;border-top:1.5px solid #0B2545;padding:3pt 0 2pt;overflow:hidden}",
        ".org h3{font-size:10.5pt;margin:0 0 1pt}",
        ".meta{font-size:8pt;line-height:1.28;color:#3b4a5a;margin:0}",
        ".seat{font-size:8.5pt;color:#0B2545;margin:2pt 0 0}",
        "</style></head><body>",
    ]
    for key, title, rels in PROSE:
        if key == "coversheet":
            parts.append(section_html(key, title, rels, fours, first=True))
            parts.append(
                "<section class=\"toc\"><p class=\"kicker\">Record contents</p><h1>Contents</h1>"
                "<table>" + "".join(toc_rows) + "</table>"
                "<p>Current officeholders are as of December 9, 2026. A name is printed only when an official page was read that day.</p></section>"
            )
            continue
        parts.append(section_html(key, title, rels, fours))
    parts.append("</body></html>")
    return "\n".join(parts)


def find_chrome():
    # The PATH name google-chrome is a wrapper that pins one debugging profile and
    # does not exit after print-to-pdf. The stable binary does.
    for path in ("/usr/bin/google-chrome-stable", "/usr/bin/chromium", "/usr/bin/chromium-browser"):
        if Path(path).is_file():
            return path
    for name in ("google-chrome-stable", "chromium", "chromium-browser", "google-chrome"):
        path = shutil.which(name)
        if path:
            return path
    return None


def print_pdf(chrome, html_path, pdf_path):
    profile = Path(tempfile.mkdtemp(prefix="chrome-print-"))
    try:
        subprocess.check_call([
            chrome,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-dev-shm-usage",
            f"--user-data-dir={profile}",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_path}",
            html_path.as_uri(),
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    finally:
        shutil.rmtree(profile, ignore_errors=True)


def page_index(pdf_path):
    text = subprocess.check_output(["pdftotext", "-layout", str(pdf_path), "-"], text=True, errors="replace")
    pages = text.split("\f")
    if pages and not pages[-1].strip():
        pages.pop()
    found = {}
    needles = ["contents"] + [key for key, _title, _rels in PROSE]
    for number, page in enumerate(pages, 1):
        for key in needles:
            mark = f"record {key}"
            if key not in found and mark in page.lower():
                found[key] = number
    return len(pages), found


def pdf_pages(path):
    info = subprocess.check_output(["pdfinfo", str(path)], text=True, errors="replace")
    for line in info.splitlines():
        if line.startswith("Pages:"):
            return int(line.split()[1])
    raise RuntimeError(f"no page count in {path}")


def ranges_from(found, total, cover_pages):
    ranges = {"cover": "1" if cover_pages == 1 else f"1–{cover_pages}"}
    points = []
    if "coversheet" in found:
        points.append(("coversheet", found["coversheet"]))
    if "contents" in found:
        points.append(("contents", found["contents"]))
    for key, _title, _rels in PROSE:
        if key != "coversheet" and key in found:
            points.append((key, found[key]))
    points.sort(key=lambda item: item[1])
    for index, (key, start) in enumerate(points):
        end = points[index + 1][1] - 1 if index + 1 < len(points) else total
        if end < start:
            end = start
        ranges[key] = f"{start}–{end}" if end != start else str(start)
    return ranges


def prepare_cover(chrome, work):
    if not COVER_FILE.is_file():
        raise FileNotFoundError(COVER_FILE)
    cover_pdf = work / "cover.pdf"
    print_pdf(chrome, COVER_FILE, cover_pdf)
    return cover_pdf, pdf_pages(cover_pdf)


def render_once(chrome, work, fours, ranges, cover_pdf, cover_pages):
    html_path = work / "body.html"
    body_pdf = work / "body.pdf"
    final_pdf = work / "america_report.pdf"
    html_path.write_text(document(fours, ranges, cover_pages), encoding="utf-8")
    print_pdf(chrome, html_path, body_pdf)
    subprocess.check_call(["pdfunite", str(cover_pdf), str(body_pdf), str(final_pdf)], stdout=subprocess.DEVNULL)
    total, found = page_index(final_pdf)
    return final_pdf, total, ranges_from(found, total, cover_pages), found


def assemble(chrome, work, fours):
    cover_pdf, cover_pages = prepare_cover(chrome, work)
    ranges = {"cover": "1" if cover_pages == 1 else f"1–{cover_pages}"}
    pdf_path = None
    total = 0
    found = {}
    for _pass in range(3):
        pdf_path, total, new_ranges, found = render_once(
            chrome, work, fours, ranges, cover_pdf, cover_pages
        )
        if new_ranges == ranges and "contents" in found and "constitution" in found and "military" in found:
            break
        ranges = new_ranges
    return pdf_path, total, ranges, found, cover_pages


def chosen_sources():
    chosen = []
    for title, rels in [(title, rels) for _key, title, rels in PROSE if rels]:
        blobs = []
        missing = []
        for rel in rels:
            text = load(rel)
            if text is None:
                missing.append(rel)
            else:
                blobs.append(text)
        chosen.append((title, blobs, missing))
    return chosen


def main(argv):
    parser = argparse.ArgumentParser(description="Plan or assemble the America report.")
    parser.add_argument("--check", action="store_true", help="Print the plan and exit.")
    parser.add_argument("--assemble", action="store_true", help="Write HTML and, if Chrome exists, a PDF.")
    parser.add_argument("--place", action="store_true", help="Put the PDF in the repo when it is under about 5 MB.")
    parser.add_argument("--card", type=int, default=0, help="How many org-chart pages hold 4 cards. Default tunes toward 190–200 pages.")
    parser.add_argument("--out", help="PDF or HTML path. The repo accepts only report/america_report.pdf.")
    args = parser.parse_args(argv)

    sources = chosen_sources()
    total_words = sum(words(text) for _title, blobs, _missing in sources for text in blobs)
    estimate = max(1, round(total_words / WORDS_PER_PAGE))
    print(f"America report plan: about {total_words} words of prose, about {estimate} prose pages, target {TARGET_LO} to {TARGET_HI} (cap {CAP_PAGES}).")
    print("The org chart is set in cards so the full allotment is used. Estimates use 450 words to a page and do not count the chart.")
    print("Top-level leader seats are included. Unit personnel are not.")
    for title, _blobs, missing in sources:
        suffix = f" missing: {', '.join(missing)}" if missing else ""
        print(f"- {title}{suffix}")
    print("- Cover file: america/report/cover.html (swap that file to change the cover)")
    print("- Armed forces org chart: america/06_military_org_chart/orgs_public.csv and leaders_public.csv")
    if not args.assemble and not args.place:
        print("Not built. Pass --assemble to write a file.")
        return 0

    chrome = find_chrome()
    if chrome is None:
        print("PDF renderer not found.", file=sys.stderr)
        return 1
    if shutil.which("pdftotext") is None or shutil.which("pdfinfo") is None or shutil.which("pdfunite") is None:
        print("poppler tools not found.", file=sys.stderr)
        return 1

    work = Path(tempfile.mkdtemp(prefix="america-report-"))
    org_count = len(read_csv(ORGS))
    rest = org_count - 2
    fours = args.card or max(0, rest - 3 * 156)
    while fours > 0 and layout_groups(org_count, fours) is None:
        fours -= 1
    best = None
    seen = set()
    for _attempt in range(5):
        if fours in seen or layout_groups(org_count, fours) is None:
            break
        seen.add(fours)
        pdf_path, total, ranges, found, cover_pages = assemble(chrome, work, fours)
        print(f"Trial fours {fours}: {total} pages.", flush=True)
        best = (pdf_path, total, ranges, found, fours, cover_pages)
        if args.card or TARGET_LO <= total <= TARGET_HI:
            break
        step = 3 * (total - 195)
        if step == 0:
            step = 3 if total > TARGET_HI else -3
        target = fours + step
        cap = max(0, (org_count - 2) // 4)
        target = max(0, min(cap, target))
        fours = target
        for delta in range(0, cap + 1):
            for candidate in (target + delta, target - delta):
                if 0 <= candidate <= cap and layout_groups(org_count, candidate) is not None:
                    fours = candidate
                    break
            else:
                continue
            break
    if best is None:
        print("No org-chart layout was printed.", file=sys.stderr)
        return 1
    pdf_path, total, ranges, found, fours, cover_pages = best
    print(f"Pages: {total}. Four-card pages: {fours}. Cover file pages: {cover_pages}.")
    print(f"Cover: {ranges.get('cover', '—')}. Cover sheet: {ranges.get('coversheet', '—')}. Contents: {ranges.get('contents', '—')}.")
    for key, title, _rels in PROSE:
        print(f"- {title}: {ranges.get(key, '—')}")
    if total > CAP_PAGES:
        print(f"Over the {CAP_PAGES}-page cap.", file=sys.stderr)
        return 1

    size = pdf_path.stat().st_size
    print(f"Bytes: {size}")
    if args.out:
        out = Path(args.out)
        resolved = out.resolve()
        allowed = REPO_PDF.resolve()
        if resolved != allowed and (REPO in resolved.parents or resolved == REPO):
            print("Refusing to write the report inside the repository.", file=sys.stderr)
            return 1
        if out.suffix.lower() == ".html":
            shutil.copyfile(work / "body.html", out)
        else:
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(pdf_path, out)
        print(f"PDF: {out}")
        return 0

    if not args.place:
        print(f"PDF: {pdf_path}")
        return 0

    if size < BYTE_LIMIT and TARGET_LO <= total <= TARGET_HI:
        shutil.copyfile(pdf_path, REPO_PDF)
        print(f"PDF: {REPO_PDF}")
        return 0
    if size >= BYTE_LIMIT:
        ARCHIVE.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(pdf_path, ARCHIVE)
        if REPO_PDF.exists():
            REPO_PDF.unlink()
        print(f"PDF: {ARCHIVE}")
        print("Over about 5 MB, so the repo keeps the build and not the file.")
        return 0
    print(f"Page count {total} is outside {TARGET_LO}–{TARGET_HI}. Nothing placed.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

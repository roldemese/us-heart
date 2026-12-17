#!/bin/sh
# Rebuild: ./make_pdf.sh  -> us_heart_gem_report.pdf
# Cover prints separately at full bleed and is joined to the body with pdfunite.
# The body is printed twice: pass 1 finds each chapter's page, pass 2 fills the contents page.
set -e; cd "$(dirname "$0")"
if [ ! -f ../../us_people_map/orgs.csv ]; then
  echo "make_pdf.sh: us_people_map/orgs.csv is not in this repo, so the data build cannot run." >&2
  exit 1
fi
CH="google-chrome --headless=new --no-sandbox --disable-gpu --no-pdf-header-footer"
render() { python3 scripts/build.py >/dev/null
  $CH --print-to-pdf=/tmp/gem_cover.pdf "file://$PWD/cover.html" 2>/dev/null
  $CH --print-to-pdf=/tmp/gem_body.pdf "file://$PWD/body.html" 2>/dev/null; }
rm -f raw/toc_pages.json; render
python3 scripts/toc_pages.py /tmp/gem_body.pdf
render
python3 scripts/toc_pages.py /tmp/gem_body.pdf >/dev/null   # re-check after the TOC filled in
pdfunite /tmp/gem_cover.pdf /tmp/gem_body.pdf us_heart_gem_report.pdf
pdfinfo us_heart_gem_report.pdf | grep Pages
rm -f previews/page-*.png
pdftoppm -r 60 -png us_heart_gem_report.pdf previews/page
python3 scripts/proof.py           # blank pages, text off the page, footer numbers, contents numbers
python3 scripts/privacy_scan.py | tail -1   # mail addresses and phone numbers

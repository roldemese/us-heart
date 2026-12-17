"""Scan body.html, cover.html, and the PDF text for mail addresses and phone numbers.

Prints each hit with a short location. A list of family words, union or state-work
terms, companion names, or emoji meanings is not stored in this repo.
"""
import re
import subprocess

pdf = subprocess.run(['pdftotext', 'us_heart_gem_report.pdf', '-'], capture_output=True, text=True)
srcs = {
    'body.html': open('body.html', encoding='utf-8').read(),
    'cover.html': open('cover.html', encoding='utf-8').read(),
    'pdf text': pdf.stdout or '',
}
email = re.compile(r'[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}', re.I)
phone = re.compile(r'\b\d{3}[-.]\d{3}[-.]\d{4}\b')
hits = 0
for name, text in srcs.items():
    for kind, pattern in (('mail', email), ('phone', phone)):
        for match in pattern.finditer(text):
            hits += 1
            start = max(0, match.start() - 40)
            print(f'{name}: {kind}: ...{text[start:match.end() + 40]!r}')
print('total hits:', hits)

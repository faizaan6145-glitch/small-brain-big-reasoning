# report/report.md -> report/report.pdf (run in Git Bash; needs Ubuntu's venv for Markdown and Edge for printing)
cd "$(dirname "$0")/.." || exit 1
{ echo '<!doctype html><meta charset="utf-8"><title>Small Brain, Big Reasoning: technical report</title><style>
@page{size:A4;margin:17mm 18mm}body{font:10.5pt/1.42 "Segoe UI",Arial,sans-serif;color:#1b1b1b}
h1{font-size:19pt;margin:0 0 4pt}h2{font-size:13pt;margin:13pt 0 4pt;break-after:avoid}p,ul,ol{margin:5pt 0}
table{border-collapse:collapse;margin:7pt 0;width:100%;break-inside:avoid}th,td{border-bottom:1px solid #bbb;padding:3pt 6pt;text-align:left}
th{border-bottom:1.5px solid #333}code{font:9.5pt Consolas,monospace}</style>'
  wsl.exe -d Ubuntu -e bash -c '~/sbbr/venv/bin/python -c "import sys;from markdown_it import MarkdownIt;print(MarkdownIt().enable(\"table\").render(sys.stdin.read()))"' < report/report.md; } > "$TEMP/report.html"
"/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" --headless --disable-gpu --user-data-dir="$(cygpath -w "$TEMP/edge_pdf")" --no-pdf-header-footer --print-to-pdf="$(cygpath -w "$PWD/report/report.pdf")" "file:///$(cygpath -m "$TEMP/report.html")" 2>/dev/null

"""Local classroom server. Run from the folder containing workflows.py."""
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from string import Template
from urllib.parse import parse_qs
import csv
from io import StringIO
from product import TITLE, PROMPT, FIELDS, evaluate, summarize

ROOT = Path(__file__).resolve().parent

def format_rupees(paise):
    sign = '-' if paise < 0 else ''
    return f'{sign}Rs. {abs(paise) / 100:.2f}'

STATUS_COLORS = [
    ('matched', 'Matched', '#1f8a5b'),
    ('short', 'Short', '#d9822b'),
    ('excess', 'Excess', '#2b7bba'),
    ('missing', 'Missing', '#c93b3b'),
]

def build_ring_html(kpi):
    counts = kpi['status_counts']
    total = kpi['total_payments']
    stops = []
    angle = 0.0
    if total > 0:
        for key, _, color in STATUS_COLORS:
            count = counts[key]
            if count > 0:
                next_angle = angle + (count * 360.0 / total)
                stops.append(f'{color} {angle:.1f}deg {next_angle:.1f}deg')
                angle = next_angle
    gradient = ', '.join(stops) if stops else '#dce4e4 0deg 360deg'
    matched_pct = round(counts['matched'] * 100 / total) if total > 0 else 0

    legend = ''
    for key, label, color in STATUS_COLORS:
        legend += (
            f'<div class="legend-item">'
            f'<span class="dot" style="background:{color}"></span>'
            f'<span>{escape(label)}: <strong>{counts[key]}</strong></span>'
            f'</div>'
        )

    settled_pct = kpi['settled_pct']
    return (
        f'<div class="ring-wrap">'
        f'<div class="ring-chart" style="background:conic-gradient({gradient})">'
        f'<div class="ring-hole"><strong>{matched_pct}%</strong><span>Matched</span></div>'
        f'</div>'
        f'<div class="ring-details">'
        f'<div class="ring-legend">{legend}</div>'
        f'<div class="progress-wrap">'
        f'<div class="progress-label">Settled vs Expected: <strong>{settled_pct}%</strong></div>'
        f'<div class="progress-track"><div class="progress-fill" style="width:{settled_pct}%"></div></div>'
        f'</div>'
        f'</div>'
        f'</div>'
    )

def build_filter_bar(active_status, kpi):
    counts = kpi['status_counts']
    options = [('all', f"All ({kpi['total_payments']})")]
    for key, label, _ in STATUS_COLORS:
        options.append((key, f'{label} ({counts[key]})'))
    buttons = ''
    for value, text in options:
        cls = 'filter-btn filter-active' if active_status == value else 'filter-btn'
        buttons += f'<button type="submit" form="ledger-form" name="status" value="{value}" class="{cls}">{escape(text)}</button>'
    return f'<div class="filter-bar">{buttons}</div>'

def render(values):
    inputs = []
    for key, label, hint, example in FIELDS:
        value = values.get(key, example)
        inputs.append(f'<label for="{key}">{escape(label)}</label><small>{escape(hint)}</small>'
                      f'<textarea id="{key}" name="{key}" rows="{min(6,max(2,example.count(chr(10))+1))}" required>{escape(value)}</textarea>')
    try:
        datasets = {}
        for key, label, _, example in FIELDS:
            rows = list(csv.reader(StringIO(values.get(key, example).strip()), strict=True))
            if not rows or len(rows)>200 or any(not row or any(not v.strip() for v in row) for row in rows):
                raise ValueError(f'{label}: enter 1 to 200 complete rows.')
            datasets[key] = rows
        tables = evaluate(datasets)
        kpi = summarize(datasets)
        active_status = values.get('status', 'all').lower()
        if active_status not in ('all', 'matched', 'short', 'excess', 'missing'):
            active_status = 'all'
        cards = [
            ('Total Expected', f"{kpi['total_expected']} p", format_rupees(kpi['total_expected']), False),
            ('Total Settled', f"{kpi['total_settled']} p", format_rupees(kpi['total_settled']), False),
            ('Net Difference', f"{kpi['net_difference']} p", format_rupees(kpi['net_difference']), kpi['net_difference'] != 0),
            ('Exceptions', str(kpi['exceptions']), 'payments need review', kpi['exceptions'] > 0),
            ('Duplicates Skipped', str(kpi['duplicates']), 'repeated event IDs', False),
        ]
        result = '<section class="summary-bar"><h2>Ledger Summary</h2><div class="kpi-grid">'
        for label, value, sub, highlight in cards:
            cls = 'kpi-card kpi-warn' if highlight else 'kpi-card'
            result += f'<div class="{cls}"><span class="kpi-label">{escape(label)}</span><strong class="kpi-value">{escape(value)}</strong><span class="kpi-sub">{escape(sub)}</span></div>'
        result += '</div>' + build_ring_html(kpi) + '</section>'
        for title, headers, rows in tables:
            filter_html = ''
            if title == 'All payments':
                filter_html = build_filter_bar(active_status, kpi)
                if active_status != 'all':
                    rows = [r for r in rows if r[-1] == active_status]
            result += '<section><h2>'+escape(title)+'</h2>'+filter_html+'<div class="scroll"><table><thead><tr>'+''.join('<th>'+escape(h)+'</th>' for h in headers)+'</tr></thead><tbody>'
            for row in rows:
                result += '<tr>'+''.join('<td>'+escape(str(v))+'</td>' for v in row)+'</tr>'
            result += '</tbody></table></div>'+('' if rows else '<p>No items to show.</p>')+'</section>'
    except (ValueError, csv.Error) as e:
        result = '<section role="alert"><h2>Check your input</h2><p>'+escape(str(e))+'</p></section>'
    return Template((ROOT/'index.html').read_text()).substitute(title=TITLE,prompt=PROMPT,fields=''.join(inputs),result=result)

class Handler(BaseHTTPRequestHandler):
    def respond(self, data, content_type):
        self.send_response(200)
        self.send_header('Content-Type',content_type)
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path=='/style.css':
            self.respond((ROOT/'style.css').read_bytes(),'text/css')
        elif self.path=='/':
            self.respond(render({}).encode(),'text/html; charset=utf-8')
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path!='/':
            return self.send_error(404)
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0 <= size <= 64000:
                return self.send_error(413)
            values=parse_qs(self.rfile.read(size).decode(),keep_blank_values=True)
        except (ValueError,UnicodeError):
            return self.send_error(400)
        self.respond(render({key:v[0] for key,v in values.items()}).encode(),'text/html; charset=utf-8')

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--port',type=int,default=8765)
    port=parser.parse_args().port
    server=HTTPServer(('127.0.0.1',port),Handler)
    print(f'{TITLE} is running at http://127.0.0.1:{port}. Press Ctrl+C to stop.',flush=True)
    server.serve_forever()

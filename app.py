"""Local classroom server. Run from the folder containing workflows.py."""
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from string import Template
from urllib.parse import parse_qs
import csv
from io import StringIO
from product import TITLE, PROMPT, FIELDS, evaluate, explain_payment

ROOT = Path(__file__).resolve().parent

def investigation_panel(payments, selected_ref):
    if not payments:
        return ''
    selected = payments[0]
    options = ''
    for row in payments:
        if row[0] == selected_ref:
            selected = row
    for row in payments:
        checked = ' selected' if row[0] == selected[0] else ''
        options += f'<option value="{escape(row[0], quote=True)}"{checked}>{escape(row[0])}</option>'
    ref, expected, settled, difference, status = selected
    return (
        '<section id="investigation" aria-labelledby="investigation-title">'
        '<p class="eyebrow">PAYMENT DETAILS</p><h2 id="investigation-title">Payment investigation dashboard</h2>'
        '<div class="selection"><div><label for="payment">Select payment</label>'
        f'<select id="payment" name="payment" form="ledger-form">{options}</select></div>'
        '<button type="submit" form="ledger-form">Investigate payment</button></div>'
        f'<p id="investigation-status" class="status {status.replace(" ", "-")}">{escape(status)}</p>'
        '<dl class="breakdown">'
        f'<div><dt>Expected</dt><dd>{expected}<small>paise</small></dd></div>'
        f'<div><dt>Settled</dt><dd>{settled}<small>paise</small></dd></div>'
        f'<div><dt>Difference</dt><dd>{difference}<small>paise</small></dd></div></dl>'
        f'<p id="investigation-explanation" class="explanation">{escape(explain_payment(selected))}</p>'
        '</section>'
    )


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
        result = investigation_panel(tables[1][2], values.get('payment'))
        for title, headers, rows in tables:
            result += '<section>'
            if title == 'Follow-up exceptions':
                result += '<p class="eyebrow">SMART EXCEPTION TRIAGE</p>'
            result += '<h2>'+escape(title)+'</h2>'
            if title == 'Follow-up exceptions':
                result += '<p class="section-note">Largest payout differences appear first. All amounts are in paise.</p>'
            result += '<div class="scroll"><table><thead><tr>'+''.join('<th>'+escape(h)+'</th>' for h in headers)+'</tr></thead><tbody>'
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

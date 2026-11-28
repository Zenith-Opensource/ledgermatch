"""Local classroom server. Run from the folder containing workflows.py."""
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from string import Template
from urllib.parse import parse_qs
import csv
from io import StringIO
from product import TITLE, PROMPT, FIELDS, evaluate, settlement_evidence

ROOT = Path(__file__).resolve().parent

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
        result = ''
        for title, headers, rows in tables:
            result += '<section><h2>'+escape(title)+'</h2><div class="scroll"><table><thead><tr>'+''.join('<th>'+escape(h)+'</th>' for h in headers)+'</tr></thead><tbody>'
            for row in rows:
                result += '<tr>'+''.join('<td>'+escape(str(v))+'</td>' for v in row)+'</tr>'
            result += '</tbody></table></div>'+('' if rows else '<p>No items to show.</p>')+'</section>'
            if title == 'Follow-up exceptions':
                result += '<section class="investigation"><h2>Exception investigation</h2>'
                if not rows:
                    result += '<p>No payment exceptions need investigation.</p>'
                for ref, expected, settled, difference, status in rows:
                    evidence = settlement_evidence(datasets, ref)
                    state = escape(str(status).lower())
                    result += '<details class="exception exception-'+state+'">'
                    result += '<summary><span>'+escape(str(ref))+'</span>'
                    result += '<span class="status '+state+'">'+escape(str(status))+'</span>'
                    result += '<span class="difference">'+escape(str(difference))+' paise</span></summary>'
                    result += '<div class="exception-body">'
                    result += '<dl class="exception-summary">'
                    result += '<div><dt>Expected</dt><dd>'+escape(str(expected))+' paise</dd></div>'
                    result += '<div><dt>Settled</dt><dd>'+escape(str(settled))+' paise</dd></div>'
                    result += '<div><dt>Difference</dt><dd>'+escape(str(difference))+' paise</dd></div>'
                    result += '<div><dt>Status</dt><dd>'+escape(str(status))+'</dd></div>'
                    result += '</dl>'
                    if not evidence['found']:
                        result += '<p class="missing-evidence">No matching settlement rows were found.</p>'
                    else:
                        result += '<div class="scroll evidence-scroll"><table class="evidence-table"><thead><tr><th>Line ID</th><th>Settlement reference</th><th>Amount (paise)</th></tr></thead><tbody>'
                        for row in evidence['rows']:
                            result += '<tr><td>'+escape(str(row['line_id']))+'</td><td>'+escape(str(row['reference']))+'</td><td>'+escape(str(row['amount']))+'</td></tr>'
                        result += '</tbody><tfoot><tr><th colspan="2">Evidence total</th><th>'+escape(str(evidence['aggregate']))+'</th></tr></tfoot></table></div>'
                    result += '</div></details>'
                result += '</section>'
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

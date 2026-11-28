"""Local classroom server. Run from the folder containing workflows.py."""
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from string import Template
from urllib.parse import parse_qs
import csv
from io import StringIO
from itertools import zip_longest
from product import TITLE, PROMPT, FIELDS, evaluate

ROOT = Path(__file__).resolve().parent
PAYMENT_STATUSES = ("matched", "short", "missing", "excess payout")


def render_entry_row(key, columns, row):
    cells = []
    for index, column in enumerate(columns):
        value = row[index] if index < len(row) else ""
        number = ' type="number" step="1"' if column.endswith("(paise)") else ""
        cells.append(
            f'<label class="entry-field"><span>{escape(column)}</span>'
            f'<input name="{key}-{index}"{number} value="{escape(value)}" '
            f'aria-label="{escape(column)}" required></label>'
        )
    return (
        '<div class="entry-row">' + "".join(cells)
        + '<button type="button" class="secondary remove-row" aria-label="Remove row">&times;</button></div>'
    )


def render_entry_box(key, label, columns, rows):
    entries = "".join(render_entry_row(key, columns, row) for row in (rows or [[]]))
    blank_row = render_entry_row(key, columns, [])
    return (
        f'<div class="input-box entry-box" role="group" aria-label="{escape(label)}">'
        f'<h3>{escape(label)}</h3>'
        f'<div class="entry-rows">{entries}</div>'
        f'<template>{blank_row}</template>'
        '<button type="button" class="secondary add-row"><span aria-hidden="true">+</span> Add row</button></div>'
    )


def render(values, *, form=None):
    form = form or {}
    reference = values.get("filter_reference", "")
    status = values.get("filter_status", "")
    amount_text = values.get("filter_amount", "")
    if values.get("clear_filters") == "1":
        reference = status = amount_text = ""

    status_options = ['<option value="">Any status</option>']
    for choice in PAYMENT_STATUSES:
        selected = " selected" if choice == status else ""
        status_options.append(f'<option value="{choice}"{selected}>{choice.capitalize()}</option>')

    inputs = []
    datasets = {}
    input_error = None
    for key, label, columns, example in FIELDS:
        submitted = [form.get(f"{key}-{index}", []) for index in range(len(columns))]
        try:
            if any(submitted):
                rows = list(zip_longest(*submitted, fillvalue=""))
            else:
                rows = list(csv.reader(StringIO(values.get(key, example).strip()), strict=True))
        except csv.Error as error:
            rows = []
            input_error = input_error or f"{label}: {error}."
        if not 1 <= len(rows) <= 200 or any(not row or any(not value.strip() for value in row) for row in rows):
            input_error = input_error or f"{label}: enter 1 to 200 complete rows."
        datasets[key] = rows
        inputs.append(render_entry_box(key, label, columns, rows[:200]))
    try:
        try:
            amount = int(amount_text) if amount_text.strip() else None
        except ValueError:
            raise ValueError("Filter amount must be a whole number in paise.") from None
        if input_error:
            raise ValueError(input_error)
        tables = evaluate(datasets, reference=reference, status_filter=status, amount=amount)
        result = ''
        for title, headers, rows in tables:
            result += '<section><h2>' + escape(title) + '</h2>'
            if title == "Follow-up exceptions":
                result += '<p class="table-note">Largest difference first</p>'
            result += '<div class="scroll"><table><thead><tr>'+''.join('<th>'+escape(h)+'</th>' for h in headers)+'</tr></thead><tbody>'
            for row in rows:
                result += '<tr>'+''.join('<td>'+escape(str(v))+'</td>' for v in row)+'</tr>'
            result += '</tbody></table></div>'+('' if rows else '<p>No items to show.</p>')+'</section>'
    except ValueError as e:
        result = '<section role="alert"><h2>Check your input</h2><p>'+escape(str(e))+'</p></section>'
    return Template((ROOT / "index.html").read_text(encoding="utf-8")).substitute(
        title=TITLE,
        prompt=PROMPT,
        fields="".join(inputs),
        reference=escape(reference),
        status_options="".join(status_options),
        amount=escape(amount_text),
        result=result,
    )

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
        page = render({key: items[0] for key, items in values.items()}, form=values)
        self.respond(page.encode(), "text/html; charset=utf-8")

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--port',type=int,default=8765)
    port=parser.parse_args().port
    server=HTTPServer(('127.0.0.1',port),Handler)
    print(f'{TITLE} is running at http://127.0.0.1:{port}. Press Ctrl+C to stop.',flush=True)
    server.serve_forever()

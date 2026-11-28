"""Local classroom server. Run from the folder containing workflows.py."""

from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from string import Template
from urllib.parse import parse_qs
import csv
from io import StringIO

from product import TITLE, PROMPT, FIELDS, evaluate

ROOT = Path(__file__).resolve().parent


def render(values):
    inputs = []

    for key, label, hint, example in FIELDS:
        value = values.get(key, example)

        inputs.append(
            f'<label for="{key}">{escape(label)}</label>'
            f'<small>{escape(hint)}</small>'
            f'<textarea id="{key}" name="{key}" '
            f'rows="{min(6, max(2, example.count(chr(10)) + 1))}" '
            f'required>{escape(value)}</textarea>'
        )

    try:
        datasets = {}

        for key, label, _, example in FIELDS:
            rows = list(
                csv.reader(
                    StringIO(values.get(key, example).strip()),
                    strict=True
                )
            )

            if (
                not rows
                or len(rows) > 200
                or any(
                    not row or any(not v.strip() for v in row)
                    for row in rows
                )
            ):
                raise ValueError(
                    f'{label}: enter 1 to 200 complete rows.'
                )

            datasets[key] = rows

        # Existing calculation logic
        tables = evaluate(datasets)

        # -------------------------------
        # NEW FEATURE: PAYMENT DASHBOARD
        # -------------------------------

        all_payments = tables[1][2]
        exceptions = tables[0][2]
        refund_rows = datasets['refunds']

        total_expected = sum(row[1] for row in all_payments)

        total_refunds = sum(
            int(row[2]) for row in refund_rows
        )

        matched = sum(
            1 for row in all_payments if row[4] == 'matched'
        )

        missing = sum(
            1 for row in all_payments if row[4] == 'missing'
        )

        short = sum(
            1 for row in all_payments if row[4] == 'short'
        )

        excess = sum(
            1 for row in all_payments if row[4] == 'excess'
        )

        metrics = [
            ('Total Expected', f'{total_expected:,} paise'),
            ('Reported Refunds', f'{total_refunds:,} paise'),
            ('Matched Payments', matched),
            ('Missing Payments', missing),
            ('Short Payments', short),
            ('Excess Payments', excess),
        ]

        result = """
        <section class="payment-dashboard">
            <h2>Payment Summary Dashboard</h2>

            <div style="
                display:grid;
                grid-template-columns:repeat(auto-fit,minmax(150px,1fr));
                gap:12px;
            ">
        """

        for label, value in metrics:
            result += f"""
                <div style="
                    padding:16px;
                    border:1px solid #d9dee8;
                    border-radius:10px;
                    background:#f7f9fc;
                ">
                    <p style="margin:0 0 8px;color:#555;">
                        {escape(str(label))}
                    </p>
                    <strong style="font-size:20px;">
                        {escape(str(value))}
                    </strong>
                </div>
            """

        result += """
            </div>
            <p style="margin-top:14px;">
                Payments requiring follow-up:
                <strong>""" + str(len(exceptions)) + """</strong>
            </p>
        </section>
        """

        # -------------------------------
        # ORIGINAL RESULT TABLES
        # -------------------------------

        for title, headers, rows in tables:
            result += (
                '<section><h2>' + escape(title) +
                '</h2><div class="scroll"><table><thead><tr>' +
                ''.join(
                    '<th>' + escape(h) + '</th>'
                    for h in headers
                ) +
                '</tr></thead><tbody>'
            )

            for row in rows:
                result += (
                    '<tr>' +
                    ''.join(
                        '<td>' + escape(str(v)) + '</td>'
                        for v in row
                    ) +
                    '</tr>'
                )

            result += (
                '</tbody></table></div>' +
                ('' if rows else '<p>No items to show.</p>') +
                '</section>'
            )

    except (ValueError, csv.Error) as e:
        result = (
            '<section role="alert"><h2>Check your input</h2><p>' +
            escape(str(e)) +
            '</p></section>'
        )

    return Template(
        (ROOT / 'index.html').read_text()
    ).substitute(
        title=TITLE,
        prompt=PROMPT,
        fields=''.join(inputs),
        result=result
    )


class Handler(BaseHTTPRequestHandler):

    def respond(self, data, content_type):
        self.send_response(200)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == '/style.css':
            self.respond(
                (ROOT / 'style.css').read_bytes(),
                'text/css'
            )

        elif self.path == '/':
            self.respond(
                render({}).encode(),
                'text/html; charset=utf-8'
            )

        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != '/':
            return self.send_error(404)

        try:
            size = int(self.headers.get('Content-Length', '0'))

            if not 0 <= size <= 64000:
                return self.send_error(413)

            values = parse_qs(
                self.rfile.read(size).decode(),
                keep_blank_values=True
            )

        except (ValueError, UnicodeError):
            return self.send_error(400)

        self.respond(
            render({key: v[0] for key, v in values.items()}).encode(),
            'text/html; charset=utf-8'
        )


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=8765)

    port = parser.parse_args().port

    server = HTTPServer(('127.0.0.1', port), Handler)

    print(
        f'{TITLE} is running at http://127.0.0.1:{port}. '
        'Press Ctrl+C to stop.',
        flush=True
    )

    server.serve_forever()

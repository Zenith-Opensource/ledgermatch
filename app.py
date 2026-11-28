"""Local classroom server. Run from the folder containing workflows.py."""
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from string import Template
from urllib.parse import parse_qs
import csv
import json
from io import StringIO
from product import TITLE, PROMPT, FIELDS, evaluate, normalized

ROOT = Path(__file__).resolve().parent
NOTES_FILE = ROOT / "followup_notes.json"


def load_notes():
    if not NOTES_FILE.exists():
        return []
    try:
        notes = json.loads(NOTES_FILE.read_text())
        return notes if isinstance(notes, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_notes(notes):
    NOTES_FILE.write_text(json.dumps(notes, indent=2))


def payment_references(values):
    refs = set()
    examples = {key: example for key, _, _, example in FIELDS}
    for key in ('events', 'settled', 'refunds'):
        text = values.get(key, examples.get(key, ''))
        for row in csv.reader(StringIO(text.strip()), strict=True):
            if row:
                if key == 'events':
                    column = 0
                elif key == 'settled':
                    column = 1
                else:
                    column = 0
                if len(row) > column and row[column].strip():
                    refs.add(normalized(row[column]))
    return refs


def note_section(values):
    notes = load_notes()
    references = sorted(payment_references(values))
    result = '<section class="notes-section"><h2>Follow-up Notes</h2>'
    result += '<form class="note-form" method="post" action="/" autocomplete="off">'
    result += '<input type="hidden" name="action" value="add_note">'
    for key, _, _, example in FIELDS:
        result += '<input type="hidden" name="'+escape(key)+'" value="'+escape(values.get(key, example))+'">'
    result += '<label for="note_ref">Payment reference</label><select id="note_ref" name="note_ref" required>'
    for ref in references:
        result += '<option value="'+escape(ref)+'">'+escape(ref)+'</option>'
    result += '</select><label for="note_text">Investigation note</label>'
    result += '<textarea id="note_text" name="note_text" rows="3" maxlength="500" required></textarea>'
    result += '<label for="note_status">Investigation status</label><select id="note_status" name="note_status"><option>Pending</option><option>Investigating</option><option>Resolved</option></select>'
    result += '<button type="submit">Add note</button></form>'

    if not notes:
        result += '<p class="empty-state">No follow-up notes yet.</p></section>'
        return result

    result += '<div class="notes-list">'
    for note in notes:
        status = escape(note.get('status', 'Pending'))
        result += '<form class="note-card" method="post" action="/">'
        result += '<input type="hidden" name="action" value="edit_note"><input type="hidden" name="note_id" value="'+escape(str(note['id']))+'">'
        for key, _, _, example in FIELDS:
            result += '<input type="hidden" name="'+escape(key)+'" value="'+escape(values.get(key, example))+'">'
        result += '<div class="note-card-head"><strong>'+escape(note['reference'])+'</strong><span class="status '+status.lower()+'">'+status+'</span></div>'
        result += '<label>Investigation note</label><textarea name="note_text" rows="2" maxlength="500" required>'+escape(note['text'])+'</textarea>'
        result += '<label>Status</label><select name="note_status">'
        for option in ('Pending','Investigating','Resolved'):
            selected = ' selected' if option == note.get('status') else ''
            result += '<option'+selected+'>'+option+'</option>'
        result += '</select><button type="submit">Save changes</button></form>'
    result += '</div></section>'
    return result


def render(values, message=None):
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
            if title == 'Overview':
                result += '<section class="overview"><h2>Overview</h2><div class="metric-grid">'
                for label, value in rows:
                    result += '<div class="metric"><span>'+escape(str(label))+'</span><strong>'+escape(str(value))+'</strong></div>'
                result += '</div></section>'
            else:
                css_title = title.lower().replace(' ', '-')
                result += '<section class="'+css_title+'"><h2>'+escape(title)+'</h2><div class="scroll"><table><thead><tr>'+''.join('<th>'+escape(h)+'</th>' for h in headers)+'</tr></thead><tbody>'
                for row in rows:
                    cells=[]
                    for index, value in enumerate(row):
                        text=escape(str(value))
                        if headers[index] in ('Result','Refund state','Status'):
                            text='<span class="status '+escape(str(value).lower())+'">'+text+'</span>'
                        cells.append('<td>'+text+'</td>')
                    result += '<tr>'+''.join(cells)+'</tr>'
                result += '</tbody></table></div>'+('' if rows else '<p class="empty-state">No items to show.</p>')+'</section>'
    except (ValueError, csv.Error) as e:
        result = '<section role="alert" class="error"><h2>Check your input</h2><p>'+escape(str(e))+'</p></section>'

    if message:
        result = '<div class="flash">'+escape(message)+'</div>'+result
    result += note_section(values)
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
        data={key:v[0] for key,v in values.items()}
        action=data.get('action')
        message=None
        if action in ('add_note','edit_note'):
            note_text=data.get('note_text','').strip()
            status=data.get('note_status','Pending')
            reference=data.get('note_ref','') if action=='add_note' else ''
            references=payment_references(data)
            if not note_text:
                message='Note cannot be empty.'
            elif status not in ('Pending','Investigating','Resolved'):
                message='Choose Pending, Investigating, or Resolved.'
            elif action=='add_note' and normalized(reference) not in references:
                message='Enter a valid payment reference.'
            else:
                notes=load_notes()
                if action=='add_note':
                    next_id=max([n.get('id',0) for n in notes] or [0])+1
                    notes.append({'id':next_id,'reference':normalized(reference),'text':note_text,'status':status})
                    message='Follow-up note added.'
                else:
                    note_id=int(data.get('note_id','0'))
                    for note in notes:
                        if note.get('id')==note_id:
                            note['text']=note_text
                            note['status']=status
                            break
                    message='Follow-up note updated.'
                save_notes(notes)
        self.respond(render(data,message).encode(),'text/html; charset=utf-8')


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--port',type=int,default=8765)
    port=parser.parse_args().port
    server=HTTPServer(('127.0.0.1',port),Handler)
    print(f'{TITLE} is running at http://127.0.0.1:{port}. Press Ctrl+C to stop.',flush=True)
    server.serve_forever()

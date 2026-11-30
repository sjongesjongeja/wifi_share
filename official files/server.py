from flask import Flask, request, send_from_directory, jsonify, redirect
from flask_cors import CORS
import os
import uuid

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'shared_files')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
CORS(app)

# In-memory store for shared links (simple)
shared_links = []  # each item: {'id': '...', 'type': 'url'/'file', 'title': '...', 'filename': '...'/ 'url': '...'}

@app.route('/')
def index():
    # Simple HTML page listing shared items and a form to upload files or add URL
    return '''<!doctype html>
<html>
<head><meta charset="utf-8"><title>Wifi Share</title></head>
<body>
<h1>Wifi Share - Bestanden &amp; URL's</h1>
<h2>Upload bestand</h2>
<form action="/upload" method="post" enctype="multipart/form-data">
 <input type="file" name="file">
 <input type="submit" value="Upload">
</form>
<h2>Deel URL</h2>
<form action="/add_url" method="post">
 <input type="text" name="url" placeholder="https://voorbeeld.nl" style="width:60%">
 <input type="text" name="title" placeholder="Titel (optioneel)">
 <input type="submit" value="Deel URL">
</form>
<hr>
<div id="items"></div>
<script>
async function refresh() {
 const r = await fetch('/items');
 const items = await r.json();
 const container = document.getElementById('items');
 container.innerHTML = '';
 items.forEach(i => {
   const el = document.createElement('div');
   if (i.type === 'file') {
     el.innerHTML = '<a href="/files/' + encodeURIComponent(i.filename) + '" download>' + i.title + '</a>';
   } else if (i.type === 'url') {
     el.innerHTML = '<a href="' + i.url + '" target="_blank">' + i.title + '</a>';
   }
   container.appendChild(el);
 });
}
refresh();
setInterval(refresh, 3000);
</script>
</body>
</html>'''

@app.route('/upload', methods=['POST'])
def upload():
    f = request.files.get('file')
    if not f:
        return 'Geen bestand', 400
    unique = str(uuid.uuid4()) + '_' + f.filename.replace(' ', '_')
    path = os.path.join(UPLOAD_FOLDER, unique)
    f.save(path)
    shared_links.insert(0, {'id': unique, 'type': 'file', 'title': f.filename, 'filename': unique})
    return redirect('/')

@app.route('/add_url', methods=['POST'])
def add_url():
    url = request.form.get('url')
    title = request.form.get('title') or url
    if not url:
        return 'Geen URL', 400
    uid = str(uuid.uuid4())
    shared_links.insert(0, {'id': uid, 'type': 'url', 'title': title, 'url': url})
    return redirect('/')

@app.route('/items')
def items():
    return jsonify(shared_links)

@app.route('/files/<path:filename>')
def files(filename):
    return send_from_directory(UPLOAD_FOLDER, filename, as_attachment=True)

if __name__ == '__main__':
    # Run on all interfaces so your phone can reach it. Default port 5000.
    app.run(host='0.0.0.0', port=5000)

from flask import Flask, request, send_from_directory, jsonify, redirect
from flask_cors import CORS
import os
import uuid

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'shared_files')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
CORS(app)

shared_links = []  # elk item: {'id', 'type', 'title', 'filename' of 'url'}

@app.route('/')
def index():
    return '''<!doctype html>
<html lang="nl">
<head>
  <meta charset="utf-8">
  <title>Wifi Share</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="icon" href="/static/ico_app-share.png">
  <style>
    body { background: #f8fafc; }
    .accent { background-color: #f59e0b; }
    .accent-text { color: #f59e0b; }
  </style>
</head>
<body class="min-h-screen flex flex-col items-center">

  <header class="w-full accent text-white shadow-lg">
    <div class="max-w-3xl mx-auto flex items-center justify-between p-4">
      <div class="flex items-center space-x-3">
        <img src="/static/ico_app-share.png" class="w-8 h-8" alt="Logo">
        <h1 class="text-xl font-bold">Wifi Share</h1>
      </div>
      <p class="text-sm opacity-80">Bestanden & Links Delen</p>
    </div>
  </header>

  <main class="flex-grow w-full max-w-3xl p-6">

    <!-- Upload Sectie -->
    <section class="bg-white p-6 rounded-2xl shadow mb-6">
      <h2 class="text-lg font-semibold mb-4 accent-text">📁 Upload bestanden</h2>
      <form action="/upload" method="post" enctype="multipart/form-data" class="flex items-center space-x-3">
        <input type="file" name="files" multiple class="border border-gray-300 rounded-lg p-2 w-full text-sm">
        <button type="submit" class="accent text-white font-semibold px-4 py-2 rounded-lg hover:opacity-90 transition">Uploaden</button>
      </form>
    </section>

    <!-- URL Sectie -->
    <section class="bg-white p-6 rounded-2xl shadow mb-6">
      <h2 class="text-lg font-semibold mb-4 accent-text">🔗 Deel een URL</h2>
      <form action="/add_url" method="post" class="flex flex-col sm:flex-row items-stretch sm:space-x-3 space-y-3 sm:space-y-0">
        <input type="text" name="url" placeholder="https://voorbeeld.nl" class="border border-gray-300 rounded-lg p-2 w-full text-sm">
        <input type="text" name="title" placeholder="Titel (optioneel)" class="border border-gray-300 rounded-lg p-2 w-full text-sm sm:w-1/3">
        <button type="submit" class="accent text-white font-semibold px-4 py-2 rounded-lg hover:opacity-90 transition">Delen</button>
      </form>
    </section>

    <!-- Gedeelde Items -->
    <section class="bg-white p-6 rounded-2xl shadow">
      <div class="flex justify-between items-center mb-4">
        <h2 class="text-lg font-semibold accent-text">📜 Gedeelde items</h2>
        <button onclick="clearFiles()" class="accent text-white font-semibold px-4 py-2 rounded-lg hover:opacity-90 transition">
          🗑 Alles wissen
        </button>
      </div>
      <div id="items" class="grid gap-3"></div>
    </section>

  </main>

  <footer class="w-full text-center text-gray-500 text-sm py-4">
    made by brommie
  </footer>

  <script>
    async function clearFiles() {
        if (!confirm("Weet je zeker dat je alle gedeelde bestanden wilt verwijderen?")) return;

        await fetch('/clear', {method:'POST'});
        refresh();
    }
    async function refresh() {
      const r = await fetch('/items');
      const items = await r.json();
      const container = document.getElementById('items');
      container.innerHTML = '';
      items.forEach(i => {
        const el = document.createElement('div');
        el.className = "p-4 border border-gray-200 rounded-xl flex justify-between items-center hover:shadow transition";
        if (i.type === 'file') {
          el.innerHTML = '<span class="font-medium text-gray-700">📄 ' + i.title + '</span>' +
                         '<a href="/files/' + encodeURIComponent(i.filename) + '" download class="accent text-white px-3 py-1 rounded-lg text-sm hover:opacity-90 transition">Download</a>';
        } else if (i.type === 'url') {
          el.innerHTML = '<span class="font-medium text-gray-700">🔗 ' + i.title + '</span>' +
                         '<a href="' + i.url + '" target="_blank" class="accent text-white px-3 py-1 rounded-lg text-sm hover:opacity-90 transition">Openen</a>';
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
    files = request.files.getlist('files')
    if not files:
        return 'Geen bestanden', 400
    
    for f in files:
        if f.filename == '':
            continue
        unique = f"{uuid.uuid4()}_{f.filename.replace(' ', '_')}"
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
    shared_links.insert(0, {'id': str(uuid.uuid4()), 'type': 'url', 'title': title, 'url': url})
    return redirect('/')

@app.route('/items')
def items():
    return jsonify(shared_links)

@app.route('/files/<path:filename>')
def files(filename):
    return send_from_directory(UPLOAD_FOLDER, filename, as_attachment=True)

@app.route('/clear', methods=['POST'])
def clear():
    global shared_links

    # verwijder bestanden
    for f in os.listdir(UPLOAD_FOLDER):
        try:
            os.remove(os.path.join(UPLOAD_FOLDER, f))
        except:
            pass

    # reset lijst
    shared_links = []

    return '', 204

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)


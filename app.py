import os, sqlite3, time
from flask import Flask, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, 'app.db')

UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.secret_key = 'dev'  # troque em produção

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            code TEXT UNIQUE NOT NULL,
            description TEXT,
            quantity INTEGER NOT NULL DEFAULT 0,
            price REAL NOT NULL DEFAULT 0.0,
            image_path TEXT
        );
    """)
    conn.commit()
    conn.close()

init_db()  # garante tabela na primeira execução

@app.get('/')
def index():
    conn = get_db()
    products = conn.execute("SELECT * FROM products ORDER BY id DESC").fetchall()
    conn.close()
    return render_template('index.html', products=products)

@app.post('/products')
def create_product():
    name = request.form.get('name', '').strip()
    code = request.form.get('code', '').strip()
    description = request.form.get('description', '').strip()
    quantity = request.form.get('quantity', '0').strip()
    price = request.form.get('price', '0').strip()
    file = request.files.get('image')

    errors = []
    if not name: errors.append('Nome é obrigatório.')
    if not code: errors.append('Código é obrigatório.')

    try:
        quantity = int(quantity)
        if quantity < 0: errors.append('Quantidade não pode ser negativa.')
    except ValueError:
        errors.append('Quantidade inválida.')

    try:
        price = float(price)
        if price < 0: errors.append('Valor não pode ser negativo.')
    except ValueError:
        errors.append('Valor inválido.')

    image_rel_path = None
    if file and file.filename:
        if allowed_file(file.filename):
            filename = secure_filename(f"{int(time.time())}_{file.filename}")
            save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(save_path)
            image_rel_path = f"uploads/{filename}"
        else:
            errors.append('Formato de imagem não suportado.')

    if errors:
        for e in errors:
            flash(e, 'danger')
        return redirect(url_for('index'))

    try:
        conn = get_db()
        conn.execute(
            "INSERT INTO products (name, code, description, quantity, price, image_path) VALUES (?, ?, ?, ?, ?, ?)",
            (name, code, description, quantity, price, image_rel_path)
        )
        conn.commit()
        flash('Produto cadastrado com sucesso!', 'success')
    except sqlite3.IntegrityError:
        flash('Código já cadastrado.', 'danger')
    finally:
        conn.close()

    return redirect(url_for('index'))

@app.post('/products/<int:pid>/delete')
def delete_product(pid):
    conn = get_db()
    row = conn.execute("SELECT image_path FROM products WHERE id = ?", (pid,)).fetchone()
    conn.execute("DELETE FROM products WHERE id = ?", (pid,))
    conn.commit()
    conn.close()

    # remove imagem associada, se existir
    if row and row['image_path']:
        try:
            os.remove(os.path.join(app.static_folder, row['image_path']))
        except OSError:
            pass

    flash('Produto removido.', 'info')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)

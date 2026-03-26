from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3, os, re
from functools import wraps

app = Flask(__name__)
app.secret_key = 'clave_secreta_portfolio_2025'
DB = 'portfolio.db'

# ══════════════════════════════════════════════
#  BASE DE DATOS
# ══════════════════════════════════════════════

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    c.executescript('''
        CREATE TABLE IF NOT EXISTS proyectos (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo      TEXT NOT NULL,
            descripcion TEXT NOT NULL,
            tecnologias TEXT NOT NULL,
            url_github  TEXT DEFAULT '',
            url_live    TEXT DEFAULT '',
            destacado   INTEGER DEFAULT 0,
            creado_en   TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS entradas (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo      TEXT NOT NULL,
            slug        TEXT NOT NULL UNIQUE,
            extracto    TEXT DEFAULT '',
            contenido   TEXT NOT NULL,
            publicado   INTEGER DEFAULT 0,
            creado_en   TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS habilidades (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre      TEXT NOT NULL,
            categoria   TEXT NOT NULL,
            nivel       INTEGER DEFAULT 80
        );

        CREATE TABLE IF NOT EXISTS mensajes (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre      TEXT NOT NULL,
            email       TEXT NOT NULL,
            mensaje     TEXT NOT NULL,
            leido       INTEGER DEFAULT 0,
            creado_en   TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS admins (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario     TEXT NOT NULL UNIQUE,
            clave       TEXT NOT NULL
        );
    ''')

    if not conn.execute("SELECT 1 FROM admins WHERE usuario='admin'").fetchone():
        conn.execute("INSERT INTO admins (usuario, clave) VALUES ('admin','admin123')")

    if conn.execute("SELECT COUNT(*) FROM proyectos").fetchone()[0] == 0:
        conn.executemany(
            "INSERT INTO proyectos (titulo,descripcion,tecnologias,url_github,url_live,destacado) VALUES (?,?,?,?,?,?)",
            [
                ('Tienda Online',
                 'Aplicación web de comercio electrónico con catálogo de productos, carrito de compra y gestión de pedidos.',
                 'Python, Flask, SQLite, HTML5, CSS3',
                 'https://github.com', '', 1),
                ('Blog Personal',
                 'Blog con sistema de entradas, categorías y comentarios. Panel de administración para gestionar el contenido.',
                 'Python, Flask, SQLite, Jinja2',
                 'https://github.com', '', 1),
                ('Gestor de Tareas',
                 'Aplicación de productividad para gestionar tareas personales con prioridades, fechas y estados.',
                 'Python, Flask, SQLite, JavaScript',
                 'https://github.com', '', 0),
            ]
        )

    if conn.execute("SELECT COUNT(*) FROM entradas").fetchone()[0] == 0:
        conn.executemany(
            "INSERT INTO entradas (titulo,slug,extracto,contenido,publicado) VALUES (?,?,?,?,?)",
            [
                ('Mi primer proyecto con Flask',
                 'primer-proyecto-flask',
                 'Cómo construí mi primera aplicación web con Python y Flask desde cero.',
                 'Aprender Flask fue un antes y un después en mi formación como desarrollador.\n\n'
                 'Empecé con un tutorial básico y acabé construyendo una aplicación web completa con base de datos, '
                 'formularios y panel de administración.\n\n'
                 'En este artículo explico los conceptos clave que aprendí: rutas, plantillas Jinja2, '
                 'conexión a SQLite y gestión de sesiones.',
                 1),
                ('HTML5 y CSS3: fundamentos que todo desarrollador debe dominar',
                 'html5-css3-fundamentos',
                 'Los lenguajes de marcas son la base de cualquier aplicación web. Aquí explico por qué son tan importantes.',
                 'Cuando empecé en el mundo del desarrollo web, pensaba que HTML y CSS eran lo más fácil.\n\n'
                 'Estaba equivocado. Un HTML bien estructurado y un CSS bien organizado marcan la diferencia '
                 'entre una aplicación mantenible y un caos de código.\n\n'
                 'En este artículo repaso los conceptos de HTML5 semántico, CSS3 con variables personalizadas '
                 'y diseño responsivo sin frameworks externos.',
                 1),
            ]
        )

    if conn.execute("SELECT COUNT(*) FROM habilidades").fetchone()[0] == 0:
        conn.executemany(
            "INSERT INTO habilidades (nombre,categoria,nivel) VALUES (?,?,?)",
            [
                ('Python','Backend',85), ('Flask','Backend',82), ('SQLite','Backend',80),
                ('HTML5','Frontend',88), ('CSS3','Frontend',85), ('JavaScript','Frontend',70),
                ('Linux','Sistemas',78), ('Redes','Sistemas',72),
                ('Git','Herramientas',80),
            ]
        )

    conn.commit()
    conn.close()

# ══════════════════════════════════════════════
#  AUTH
# ══════════════════════════════════════════════

def login_required(f):
    @wraps(f)
    def deco(*args, **kwargs):
        if not session.get('admin'):
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return deco

def slugify(text):
    text = text.lower()
    for a, b in [('á','a'),('é','e'),('í','i'),('ó','o'),('ú','u'),('ñ','n')]:
        text = text.replace(a, b)
    return re.sub(r'[^a-z0-9]+', '-', text).strip('-')

# ══════════════════════════════════════════════
#  RUTAS PÚBLICAS
# ══════════════════════════════════════════════

@app.route('/')
def index():
    db = get_db()
    proyectos   = db.execute("SELECT * FROM proyectos WHERE destacado=1 ORDER BY creado_en DESC").fetchall()
    entradas    = db.execute("SELECT * FROM entradas   WHERE publicado=1 ORDER BY creado_en DESC LIMIT 3").fetchall()
    habilidades = db.execute("SELECT * FROM habilidades ORDER BY categoria, nivel DESC").fetchall()
    db.close()
    return render_template('index.html', proyectos=proyectos, entradas=entradas, habilidades=habilidades)

@app.route('/proyectos')
def proyectos():
    db = get_db()
    todos = db.execute("SELECT * FROM proyectos ORDER BY destacado DESC, creado_en DESC").fetchall()
    db.close()
    return render_template('proyectos.html', proyectos=todos)

@app.route('/blog')
def blog():
    db = get_db()
    entradas = db.execute("SELECT * FROM entradas WHERE publicado=1 ORDER BY creado_en DESC").fetchall()
    db.close()
    return render_template('blog.html', entradas=entradas)

@app.route('/blog/<slug>')
def entrada(slug):
    db = get_db()
    e = db.execute("SELECT * FROM entradas WHERE slug=? AND publicado=1", (slug,)).fetchone()
    db.close()
    if not e:
        return redirect(url_for('blog'))
    return render_template('entrada.html', entrada=e)

@app.route('/contacto', methods=['GET','POST'])
def contacto():
    if request.method == 'POST':
        nombre  = request.form.get('nombre','').strip()
        email   = request.form.get('email','').strip()
        mensaje = request.form.get('mensaje','').strip()
        if nombre and email and mensaje:
            db = get_db()
            db.execute("INSERT INTO mensajes (nombre,email,mensaje) VALUES (?,?,?)", (nombre,email,mensaje))
            db.commit(); db.close()
            flash('Mensaje enviado correctamente.', 'ok')
            return redirect(url_for('contacto'))
        flash('Por favor, rellena todos los campos.', 'err')
    return render_template('contacto.html')

# ══════════════════════════════════════════════
#  ADMIN — AUTH
# ══════════════════════════════════════════════

@app.route('/admin/login', methods=['GET','POST'])
def admin_login():
    if request.method == 'POST':
        db = get_db()
        row = db.execute("SELECT * FROM admins WHERE usuario=? AND clave=?",
                         (request.form.get('usuario'), request.form.get('clave'))).fetchone()
        db.close()
        if row:
            session['admin'] = row['usuario']
            return redirect(url_for('admin_dashboard'))
        flash('Credenciales incorrectas.', 'err')
    return render_template('admin/login.html')

@app.route('/admin/logout')
def admin_logout():
    session.clear()
    return redirect(url_for('admin_login'))

# ══════════════════════════════════════════════
#  ADMIN — DASHBOARD
# ══════════════════════════════════════════════

@app.route('/admin')
@login_required
def admin_dashboard():
    db = get_db()
    stats = {
        'proyectos':  db.execute("SELECT COUNT(*) FROM proyectos").fetchone()[0],
        'entradas':   db.execute("SELECT COUNT(*) FROM entradas").fetchone()[0],
        'habilidades':db.execute("SELECT COUNT(*) FROM habilidades").fetchone()[0],
        'mensajes':   db.execute("SELECT COUNT(*) FROM mensajes").fetchone()[0],
        'no_leidos':  db.execute("SELECT COUNT(*) FROM mensajes WHERE leido=0").fetchone()[0],
    }
    ultimos = db.execute("SELECT * FROM mensajes ORDER BY creado_en DESC LIMIT 5").fetchall()
    db.close()
    return render_template('admin/dashboard.html', stats=stats, mensajes=ultimos)

# ══════════════════════════════════════════════
#  PROYECTOS CRUD
# ══════════════════════════════════════════════

@app.route('/admin/proyectos')
@login_required
def admin_proyectos():
    db = get_db()
    rows = db.execute("SELECT * FROM proyectos ORDER BY creado_en DESC").fetchall()
    db.close()
    return render_template('admin/proyectos.html', proyectos=rows)

@app.route('/admin/proyectos/nuevo', methods=['GET','POST'])
@login_required
def admin_proyecto_nuevo():
    if request.method == 'POST':
        db = get_db()
        db.execute(
            "INSERT INTO proyectos (titulo,descripcion,tecnologias,url_github,url_live,destacado) VALUES (?,?,?,?,?,?)",
            (request.form['titulo'], request.form['descripcion'], request.form['tecnologias'],
             request.form.get('url_github',''), request.form.get('url_live',''),
             1 if request.form.get('destacado') else 0))
        db.commit(); db.close()
        flash('Proyecto creado.', 'ok')
        return redirect(url_for('admin_proyectos'))
    return render_template('admin/proyecto_form.html', proyecto=None)

@app.route('/admin/proyectos/<int:id>/editar', methods=['GET','POST'])
@login_required
def admin_proyecto_editar(id):
    db = get_db()
    p = db.execute("SELECT * FROM proyectos WHERE id=?", (id,)).fetchone()
    if request.method == 'POST':
        db.execute(
            "UPDATE proyectos SET titulo=?,descripcion=?,tecnologias=?,url_github=?,url_live=?,destacado=? WHERE id=?",
            (request.form['titulo'], request.form['descripcion'], request.form['tecnologias'],
             request.form.get('url_github',''), request.form.get('url_live',''),
             1 if request.form.get('destacado') else 0, id))
        db.commit(); db.close()
        flash('Proyecto actualizado.', 'ok')
        return redirect(url_for('admin_proyectos'))
    db.close()
    return render_template('admin/proyecto_form.html', proyecto=p)

@app.route('/admin/proyectos/<int:id>/eliminar', methods=['POST'])
@login_required
def admin_proyecto_eliminar(id):
    db = get_db()
    db.execute("DELETE FROM proyectos WHERE id=?", (id,))
    db.commit(); db.close()
    flash('Proyecto eliminado.', 'ok')
    return redirect(url_for('admin_proyectos'))

# ══════════════════════════════════════════════
#  ENTRADAS CRUD
# ══════════════════════════════════════════════

@app.route('/admin/entradas')
@login_required
def admin_entradas():
    db = get_db()
    rows = db.execute("SELECT * FROM entradas ORDER BY creado_en DESC").fetchall()
    db.close()
    return render_template('admin/entradas.html', entradas=rows)

@app.route('/admin/entradas/nueva', methods=['GET','POST'])
@login_required
def admin_entrada_nueva():
    if request.method == 'POST':
        titulo = request.form['titulo']
        db = get_db()
        db.execute(
            "INSERT INTO entradas (titulo,slug,extracto,contenido,publicado) VALUES (?,?,?,?,?)",
            (titulo, slugify(titulo), request.form.get('extracto',''),
             request.form['contenido'], 1 if request.form.get('publicado') else 0))
        db.commit(); db.close()
        flash('Entrada creada.', 'ok')
        return redirect(url_for('admin_entradas'))
    return render_template('admin/entrada_form.html', entrada=None)

@app.route('/admin/entradas/<int:id>/editar', methods=['GET','POST'])
@login_required
def admin_entrada_editar(id):
    db = get_db()
    e = db.execute("SELECT * FROM entradas WHERE id=?", (id,)).fetchone()
    if request.method == 'POST':
        db.execute(
            "UPDATE entradas SET titulo=?,extracto=?,contenido=?,publicado=? WHERE id=?",
            (request.form['titulo'], request.form.get('extracto',''),
             request.form['contenido'], 1 if request.form.get('publicado') else 0, id))
        db.commit(); db.close()
        flash('Entrada actualizada.', 'ok')
        return redirect(url_for('admin_entradas'))
    db.close()
    return render_template('admin/entrada_form.html', entrada=e)

@app.route('/admin/entradas/<int:id>/eliminar', methods=['POST'])
@login_required
def admin_entrada_eliminar(id):
    db = get_db()
    db.execute("DELETE FROM entradas WHERE id=?", (id,))
    db.commit(); db.close()
    flash('Entrada eliminada.', 'ok')
    return redirect(url_for('admin_entradas'))

# ══════════════════════════════════════════════
#  HABILIDADES CRUD
# ══════════════════════════════════════════════

@app.route('/admin/habilidades')
@login_required
def admin_habilidades():
    db = get_db()
    rows = db.execute("SELECT * FROM habilidades ORDER BY categoria, nombre").fetchall()
    db.close()
    return render_template('admin/habilidades.html', habilidades=rows)

@app.route('/admin/habilidades/nueva', methods=['POST'])
@login_required
def admin_habilidad_nueva():
    db = get_db()
    db.execute("INSERT INTO habilidades (nombre,categoria,nivel) VALUES (?,?,?)",
               (request.form['nombre'], request.form['categoria'], int(request.form.get('nivel',80))))
    db.commit(); db.close()
    flash('Habilidad añadida.', 'ok')
    return redirect(url_for('admin_habilidades'))

@app.route('/admin/habilidades/<int:id>/editar', methods=['POST'])
@login_required
def admin_habilidad_editar(id):
    db = get_db()
    db.execute("UPDATE habilidades SET nombre=?,categoria=?,nivel=? WHERE id=?",
               (request.form['nombre'], request.form['categoria'], int(request.form.get('nivel',80)), id))
    db.commit(); db.close()
    flash('Habilidad actualizada.', 'ok')
    return redirect(url_for('admin_habilidades'))

@app.route('/admin/habilidades/<int:id>/eliminar', methods=['POST'])
@login_required
def admin_habilidad_eliminar(id):
    db = get_db()
    db.execute("DELETE FROM habilidades WHERE id=?", (id,))
    db.commit(); db.close()
    flash('Habilidad eliminada.', 'ok')
    return redirect(url_for('admin_habilidades'))

# ══════════════════════════════════════════════
#  MENSAJES
# ══════════════════════════════════════════════

@app.route('/admin/mensajes')
@login_required
def admin_mensajes():
    db = get_db()
    rows = db.execute("SELECT * FROM mensajes ORDER BY leido ASC, creado_en DESC").fetchall()
    db.execute("UPDATE mensajes SET leido=1"); db.commit(); db.close()
    return render_template('admin/mensajes.html', mensajes=rows)

@app.route('/admin/mensajes/<int:id>/eliminar', methods=['POST'])
@login_required
def admin_mensaje_eliminar(id):
    db = get_db()
    db.execute("DELETE FROM mensajes WHERE id=?", (id,))
    db.commit(); db.close()
    flash('Mensaje eliminado.', 'ok')
    return redirect(url_for('admin_mensajes'))

# ══════════════════════════════════════════════
#  ARRANQUE
# ══════════════════════════════════════════════

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)

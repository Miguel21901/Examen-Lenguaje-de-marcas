-- ============================================================
--  portfolio.sql — Esquema y datos de muestra
--  Proyecto: Portfolio/Blog personal — Luis
--  Base de datos: SQLite 3
-- ============================================================

CREATE TABLE IF NOT EXISTS proyectos (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo      TEXT    NOT NULL,
    descripcion TEXT    NOT NULL,
    tecnologias TEXT    NOT NULL,
    url_github  TEXT    DEFAULT '',
    url_live    TEXT    DEFAULT '',
    destacado   INTEGER DEFAULT 0,
    creado_en   TEXT    DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS entradas (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo    TEXT    NOT NULL,
    slug      TEXT    NOT NULL UNIQUE,
    extracto  TEXT    DEFAULT '',
    contenido TEXT    NOT NULL,
    publicado INTEGER DEFAULT 0,
    creado_en TEXT    DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS habilidades (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre    TEXT    NOT NULL,
    categoria TEXT    NOT NULL,
    nivel     INTEGER DEFAULT 80
);

CREATE TABLE IF NOT EXISTS mensajes (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre    TEXT    NOT NULL,
    email     TEXT    NOT NULL,
    mensaje   TEXT    NOT NULL,
    leido     INTEGER DEFAULT 0,
    creado_en TEXT    DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS admins (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario TEXT    NOT NULL UNIQUE,
    clave   TEXT    NOT NULL
);

-- Datos de muestra
INSERT INTO proyectos (titulo,descripcion,tecnologias,url_github,url_live,destacado) VALUES
('Tienda Online','Aplicación web de comercio electrónico con catálogo de productos, carrito de compra y gestión de pedidos.','Python, Flask, SQLite, HTML5, CSS3','https://github.com','',1),
('Blog Personal','Blog con sistema de entradas, categorías y comentarios. Panel de administración para gestionar el contenido.','Python, Flask, SQLite, Jinja2','https://github.com','',1),
('Gestor de Tareas','Aplicación de productividad para gestionar tareas personales con prioridades, fechas y estados.','Python, Flask, SQLite, JavaScript','https://github.com','',0);

INSERT INTO entradas (titulo,slug,extracto,contenido,publicado) VALUES
('Mi primer proyecto con Flask','primer-proyecto-flask','Cómo construí mi primera aplicación web con Python y Flask desde cero.','Aprender Flask fue un antes y un después en mi formación como desarrollador.\n\nEmpecé con un tutorial básico y acabé construyendo una aplicación web completa con base de datos, formularios y panel de administración.\n\nEn este artículo explico los conceptos clave que aprendí: rutas, plantillas Jinja2, conexión a SQLite y gestión de sesiones.',1),
('HTML5 y CSS3: fundamentos que todo desarrollador debe dominar','html5-css3-fundamentos','Los lenguajes de marcas son la base de cualquier aplicación web. Aquí explico por qué son tan importantes.','Cuando empecé en el mundo del desarrollo web, pensaba que HTML y CSS eran lo más fácil.\n\nEstaba equivocado. Un HTML bien estructurado y un CSS bien organizado marcan la diferencia entre una aplicación mantenible y un caos de código.\n\nEn este artículo repaso los conceptos de HTML5 semántico, CSS3 con variables personalizadas y diseño responsivo sin frameworks externos.',1);

INSERT INTO habilidades (nombre,categoria,nivel) VALUES
('Python','Backend',85),('Flask','Backend',82),('SQLite','Backend',80),
('HTML5','Frontend',88),('CSS3','Frontend',85),('JavaScript','Frontend',70),
('Linux','Sistemas',78),('Redes','Sistemas',72),('Git','Herramientas',80);

INSERT INTO admins (usuario,clave) VALUES ('admin','admin123');

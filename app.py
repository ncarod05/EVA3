import os
import secrets
import sqlite3
from flask import Flask, request, render_template_string, redirect, session, abort
from werkzeug.security import check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', secrets.token_hex(32))
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Lax',
)

def db_query(query, params=()):
    """Ejecuta consultas SQL parametrizadas para prevenir SQL Injection."""
    conn = sqlite3.connect('vulnerable.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute(query, params)
    result = cursor.fetchall()
    conn.commit()
    conn.close()
    return result

def get_csrf_token():
    """Genera o recupera el token CSRF asociado a la sesión actual."""
    if 'csrf_token' not in session:
        session['csrf_token'] = secrets.token_hex(32)
    return session['csrf_token']

@app.after_request
def agregar_cabeceras(resp):
    resp.headers['X-Frame-Options'] = 'DENY'
    resp.headers['X-Content-Type-Options'] = 'nosniff'
    resp.headers['Content-Security-Policy'] = "default-src 'self'"
    resp.headers['Permissions-Policy'] = 'geolocation=(), microphone=(), camera=()'
    resp.headers['Cross-Origin-Resource-Policy'] = 'same-origin'
    return resp

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        token = request.form.get('csrf_token', '')
        if not secrets.compare_digest(token, session.get('csrf_token', '')):
            abort(403)

        user = request.form.get('username', '').strip()
        pw = request.form.get('password', '')

        usuarios = db_query("SELECT * FROM usuarios WHERE username = ?", (user,))
        if usuarios and check_password_hash(usuarios[0]['password'], pw):
            session.clear()
            session['user_session'] = usuarios[0]['username']
            session['csrf_token'] = secrets.token_hex(32)
            return redirect('/dashboard')

        return "<h3>Acceso denegado</h3><a href='/login'>Volver</a>", 401

    template = '''
        <h2>Login del Sistema Académico</h2>
        <form method="post">
            <input type="hidden" name="csrf_token" value="{{ csrf_token }}">
            Usuario: <input type="text" name="username" required><br>
            Password: <input type="password" name="password" required><br>
            <input type="submit" value="Ingresar">
        </form>
    '''
    return render_template_string(template, csrf_token=get_csrf_token())

@app.route('/dashboard')
def dashboard():
    username = session.get('user_session')
    if not username:
        return redirect('/login')

    usuarios = db_query("SELECT * FROM usuarios WHERE username = ?", (username,))
    if not usuarios:
        session.clear()
        return redirect('/login')

    datos = usuarios[0]
    template = """
    <h1>Panel de {{ username }}</h1>
    <p><b>Rol:</b> {{ rol }}</p>
    <p><b>Biografía:</b> {{ bio }}</p>
    <hr>
    <h3>Actualizar Biografía</h3>
    <form action="/update_bio" method="POST">
        <input type="hidden" name="csrf_token" value="{{ csrf_token }}">
        <input type="text" name="nueva_bio" placeholder="Escribe algo..." required>
        <input type="submit" value="Guardar Cambios">
    </form>
    <br><a href="/logout">Cerrar Sesión</a>
    """
    return render_template_string(
        template,
        username=datos['username'],
        rol=datos['rol'],
        bio=datos['bio'],
        csrf_token=get_csrf_token(),
    )

@app.route('/update_bio', methods=['POST'])
def update_bio():
    username = session.get('user_session')
    if not username:
        return redirect('/login')

    token = request.form.get('csrf_token', '')
    if not secrets.compare_digest(token, session.get('csrf_token', '')):
        abort(403)

    nueva_bio = request.form.get('nueva_bio', '').strip()
    db_query("UPDATE usuarios SET bio = ? WHERE username = ?", (nueva_bio, username))
    return redirect('/dashboard')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

@app.route('/')
def home():
    return redirect('/login')

if __name__ == '__main__':
    app.run(debug=False, port=5000)
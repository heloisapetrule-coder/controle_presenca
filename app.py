from flask import Flask, render_template, request, redirect, send_file
from datetime import date
from io import BytesIO
from weasyprint import HTML
import os
import psycopg2
import psycopg2.extras

app = Flask(__name__)

# Conexão com PostgreSQL usando variável de ambiente DATABASE_URL
DATABASE_URL = os.environ.get("DATABASE_URL")

def get_conn():
    return psycopg2.connect(DATABASE_URL, cursor_factory=psycopg2.extras.DictCursor)

# Inicializa banco de dados
def init_db():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS registros (
            id SERIAL PRIMARY KEY,
            nome TEXT,
            entrada TEXT,
            saida TEXT,
            data DATE
        )
    """)
    conn.commit()
    cursor.close()
    conn.close()

init_db()

# Página principal
@app.route("/", methods=["GET", "POST"])
def index():
    data_atual = date.today()

    if request.method == "POST":
        nome = request.form["nome"]
        entrada = request.form["entrada"]
        saida = request.form["saida"]
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO registros (nome, entrada, saida, data) VALUES (%s, %s, %s, %s)",
            (nome, entrada, saida, data_atual)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return redirect("/")

    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM registros WHERE data = %s ORDER BY id", (data_atual,))
    registros = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template("index.html", registros=registros, data=data_atual)

# Editar registro
@app.route("/editar/<int:id>", methods=["POST"])
def editar(id):
    nome = request.form["nome"]
    entrada = request.form["entrada"]
    saida = request.form["saida"]
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE registros SET nome=%s, entrada=%s, saida=%s WHERE id=%s",
        (nome, entrada, saida, id)
    )
    conn.commit()
    cursor.close()
    conn.close()
    return redirect("/")

# Deletar registro
@app.route("/deletar/<int:id>")
def deletar(id):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM registros WHERE id=%s", (id,))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect("/")

# Gerar PDF
@app.route("/gerar_pdf")
def gerar_pdf():
    data_atual = date.today()
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM registros WHERE data = %s ORDER BY id", (data_atual,))
    registros = cursor.fetchall()
    cursor.close()
    conn.close()

    html = render_template("planilha.html", registros=registros, data=data_atual)
    pdf = HTML(string=html).write_pdf()
    return send_file(BytesIO(pdf), download_name=f"planilha_{data_atual}.pdf", as_attachment=True)

# Configura para Render
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    host = "0.0.0.0"
    app.run(host=host, port=port)
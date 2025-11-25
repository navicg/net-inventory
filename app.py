from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os

app = Flask(__name__)

# Inicializar o banco de dados
def init_db():
    conn = sqlite3.connect('inventario.db')
    c = conn.cursor()
    
    # Tabela de equipamentos
    c.execute('''CREATE TABLE IF NOT EXISTS equipamentos
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  tipo TEXT NOT NULL,
                  marca TEXT,
                  modelo TEXT,
                  numero_serie TEXT UNIQUE,
                  ip TEXT,
                  localizacao TEXT,
                  status TEXT DEFAULT 'Ativo',
                  data_cadastro TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    # Inserir alguns dados de exemplo
    c.execute("SELECT COUNT(*) FROM equipamentos")
    if c.fetchone()[0] == 0:
        equipamentos_exemplo = [
            ('Computador', 'Dell', 'Optiplex 7070', 'ABC123', '192.168.1.100', 'Sala TI', 'Ativo'),
            ('Monitor', 'LG', '24MK600', 'MON123', '', 'Sala TI', 'Ativo'),
            ('Impressora', 'HP', 'LaserJet Pro', 'IMP123', '192.168.1.50', 'Recepção', 'Ativo')
        ]
        c.executemany('''INSERT INTO equipamentos 
                        (tipo, marca, modelo, numero_serie, ip, localizacao, status)
                        VALUES (?, ?, ?, ?, ?, ?, ?)''', equipamentos_exemplo)
    
    conn.commit()
    conn.close()

# Rota principal - Lista equipamentos
@app.route('/')
def index():
    conn = sqlite3.connect('inventario.db')
    c = conn.cursor()
    c.execute("SELECT * FROM equipamentos ORDER BY id DESC")
    equipamentos = c.fetchall()
    conn.close()
    return render_template('index.html', equipamentos=equipamentos)

# Rota para adicionar equipamento
@app.route('/add', methods=['POST'])
def add_equipamento():
    tipo = request.form['tipo']
    marca = request.form['marca']
    modelo = request.form['modelo']
    numero_serie = request.form['numero_serie']
    ip = request.form['ip']
    localizacao = request.form['localizacao']
    
    conn = sqlite3.connect('inventario.db')
    c = conn.cursor()
    try:
        c.execute('''INSERT INTO equipamentos 
                    (tipo, marca, modelo, numero_serie, ip, localizacao)
                    VALUES (?, ?, ?, ?, ?, ?)''',
                 (tipo, marca, modelo, numero_serie, ip, localizacao))
        conn.commit()
    except sqlite3.IntegrityError:
        # Número de série duplicado
        pass
    finally:
        conn.close()
    
    return redirect(url_for('index'))

# Rota para deletar equipamento
@app.route('/delete/<int:id>')
def delete_equipamento(id):
    conn = sqlite3.connect('inventario.db')
    c = conn.cursor()
    c.execute("DELETE FROM equipamentos WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
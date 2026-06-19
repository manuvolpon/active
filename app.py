from flask import Flask, render_template, request, redirect, session, flash
import psycopg2

app = Flask(__name__)
app.secret_key = '123456'

def ligar_banco():
    banco = psycopg2.connect(
        host="localhost",
        dbname='AutenticacaDeUsuarios',
        user="postgres",
        password="senai",
        port="5432"
    )
    return banco


@app.route('/sobre')
def sobre():
    if "usuario_id" not in session:
        return redirect('/login')
    return render_template('about.html')

@app.route('/servico')
def servico():
    if "usuario_id" not in session:
        return redirect('/login')
    return render_template('services.html')

@app.route('/portfolio')
def portfolio():
    if "usuario_id" not in session:
        return redirect('/login')
    return render_template('portfolio.html')

@app.route('/contato')
def contato():
    if "usuario_id" not in session:
        return redirect('/login')
    return render_template('contact.html')

@app.route('/contato/enviar', methods=['POST'])
def enviar_contato():
    nome = request.form.get('nome')
    email = request.form.get('email')
    assunto = request.form.get('assunto')
    mensagem = request.form.get('mensagem')
    banco = ligar_banco()
    cursor = banco.cursor()
    cursor.execute("""
                   INSERT INTO contato (nome, email, assunto, mensagem) 
                   VALUES (%s, %s, %s, %s)
    """, (nome, email, assunto, mensagem))
    banco.commit()
    banco.close()
    return redirect('/contato')


@app.route('/cadastro')
def cadastro():
    return render_template('cadastrar.html')

@app.route('/cadastrar', methods=['POST'])
def cadastrar():
    nome = request.form.get('nome')
    sobrenome = request.form.get('sobrenome')
    email = request.form.get('email')
    senha = request.form.get('senha')
    confirmar_senha = request.form.get('confirmar_senha')

    if senha != confirmar_senha:
        flash('As senhas não coincidem.')
        return redirect('/cadastro')
    banco = ligar_banco()
    cursor = banco.cursor()
    cursor.execute("""
                   INSERT INTO usuario (nome, sobrenome, email, senha) 
                   VALUES (%s, %s, %s, %s)
    """, (nome,sobrenome, email, senha))
    banco.commit()
    banco.close()
    flash('Cadastro realizado com sucesso! Faça login.')
    return redirect('/login')


@app.route('/termos')
def termos():
    return render_template('termos.html')

@app.route('/privacidade')
def privacidade():
    return render_template('privacidade.html')

@app.route('/autenticar', methods=['POST'])
def autenticar():
    email = request.form.get('email')
    senha = request.form.get('senha')
    banco = ligar_banco()
    cursor = banco.cursor()
    cursor.execute("""
        SELECT id, nome
        FROM usuario
        WHERE email = %s AND senha = %s
    """, (email, senha))
    usuario = cursor.fetchone()
    banco.close()
    if usuario:
        session['usuario_id'] = usuario[0]
        session['usuario_nome'] = usuario[1]
        return redirect('/')
    else:
        flash('Login inválido. Verifique seu e-mail e senha.')
        return redirect('/login')

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/')
def inicio():
    if 'usuario_id' not in session:
        return redirect('/login')
    return render_template('index.html')

@app.route('/deslogar')
def logout():
    session.clear()
    return redirect('/login')

if __name__ == '__main__':
    app.run()

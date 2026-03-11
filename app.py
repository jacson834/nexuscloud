from flask import Flask, render_template, request, redirect, session, send_from_directory, url_for, flash, send_file, after_this_request
import os
import shutil
import tempfile
import json
import zipfile
from io import BytesIO
import datetime
import stat

app = Flask(__name__)
app.secret_key = "minha_chave_secreta"

UPLOAD_FOLDER = "uploads"
USERS_FILE = "users.json"

def load_users():
    if not os.path.exists(USERS_FILE):
        return {}
    with open(USERS_FILE, 'r') as f:
        return json.load(f)

def save_users(users):
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=4)

def formatar_tamanho(tamanho):
    for unidade in ['B', 'KB', 'MB', 'GB', 'TB']:
        if tamanho < 1024.0:
            return f"{tamanho:.1f} {unidade}"
        tamanho /= 1024.0
    return f"{tamanho:.1f} PB"

# Helper para garantir o caminho do usuário
def get_user_root():
    if "usuario" not in session:
        return None
    user_path = os.path.join(UPLOAD_FOLDER, session["usuario"])
    if not os.path.exists(user_path):
        os.makedirs(user_path)
    return user_path

@app.route("/", methods=["GET","POST"])
def login():

    erro = None
    if request.method == "POST":

        user = request.form["user"]
        senha = request.form["senha"]

        users = load_users()

        if user in users and users[user]["senha"] == senha:
            session["logado"] = True
            session["usuario"] = user
            session["role"] = users[user].get("role", "user")
            return redirect("/painel")
        
        erro = "Usuário ou senha inválidos"

    return render_template("login.html", erro=erro)


@app.route("/painel", methods=["GET","POST"])
def painel():

    if "logado" not in session:
        return redirect("/")

    if request.method == "POST":

        lista_arquivos = request.files.getlist("arquivo")
        # Pega o caminho atual do formulário (hidden input)
        path_atual = request.form.get("path", "")
        
        # Define o caminho base (padrão é a raiz UPLOAD_FOLDER)
        # Segurança básica para evitar sair da pasta uploads
        if ".." in path_atual or path_atual.startswith("/"):
            path_atual = ""
        
        user_root = get_user_root()
        caminho_base = os.path.join(user_root, path_atual)

        if not os.path.exists(caminho_base):
            caminho_base = user_root

        for arquivo in lista_arquivos:
            if arquivo.filename:
                caminho = os.path.join(caminho_base, arquivo.filename)
                arquivo.save(caminho)
        
        flash("Arquivo(s) enviado(s) com sucesso!", "success")
        return "OK"

    # Lógica de Visualização (GET)
    req_path = request.args.get('path', '')
    
    # Parâmetros de Ordenação
    sort_by = request.args.get('sort', 'name')
    order = request.args.get('order', 'asc')

    # Segurança: remove tentativas de voltar diretório
    if ".." in req_path or req_path.startswith("/"):
        req_path = ""

    # Calcular Breadcrumbs
    breadcrumbs = [{'name': 'Início', 'path': ''}]
    if req_path:
        parts = req_path.replace('\\', '/').split('/')
        acc_path = ""
        for part in parts:
            if not part: continue
            acc_path = f"{acc_path}/{part}" if acc_path else part
            breadcrumbs.append({'name': part, 'path': acc_path})

    user_root = get_user_root()
    abs_path = os.path.join(user_root, req_path)
    
    # Se o caminho não existir, volta para a raiz
    if not os.path.exists(abs_path):
        req_path = ""
        abs_path = user_root

    lista_arquivos = os.listdir(abs_path)
    arquivos = []
    
    for nome in lista_arquivos:
        full_path = os.path.join(abs_path, nome)
        
        try:
            st = os.stat(full_path)
        except OSError:
            continue

        is_dir = stat.S_ISDIR(st.st_mode)
        
        # Coletar metadados para ordenação
        raw_size = st.st_size if not is_dir else 0
        mod_time = st.st_mtime
        
        # Formatar datas e permissões
        dt_mod = datetime.datetime.fromtimestamp(mod_time).strftime('%d/%m/%Y %H:%M')
        dt_create = datetime.datetime.fromtimestamp(st.st_ctime).strftime('%d/%m/%Y %H:%M')
        perms = stat.filemode(st.st_mode)

        if is_dir:
            tipo = 'pasta'
        else:
            ext = nome.split('.')[-1].lower() if '.' in nome else ''
            tipo = 'outro'
            if ext in ['jpg', 'jpeg', 'png', 'gif', 'webp']: tipo = 'imagem'
            elif ext == 'pdf': tipo = 'pdf'
            elif ext in ['txt', 'md', 'py', 'js', 'html', 'css']: tipo = 'texto'
            elif ext in ['mp3', 'wav', 'ogg', 'flac', 'aac']: tipo = 'audio'
            elif ext in ['mp4', 'mkv', 'avi', 'mov', 'wmv']: tipo = 'video'
        
        # Para links, precisamos do caminho relativo completo
        caminho_relativo = os.path.join(req_path, nome).replace("\\", "/")
        
        # Obter tamanho
        tamanho = formatar_tamanho(raw_size) if not is_dir else '-'
        arquivos.append({
            'nome': nome, 'tipo': tipo, 'caminho_relativo': caminho_relativo, 'tamanho': tamanho,
            'raw_size': raw_size, 'mod_time': mod_time,
            'dt_mod': dt_mod, 'dt_create': dt_create, 'perms': perms
        })

    # --- Lógica de Ordenação ---
    reverse = (order == 'desc')
    if sort_by == 'size':
        sort_key = lambda x: x.get('raw_size', 0)
    elif sort_by == 'date':
        sort_key = lambda x: x.get('mod_time', 0)
    else: # 'name'
        sort_key = lambda x: x['nome'].lower()
    
    # Ordena pela chave escolhida, e depois coloca as pastas no topo (stable sort)
    arquivos.sort(key=sort_key, reverse=reverse)
    arquivos.sort(key=lambda x: x['tipo'] == 'pasta', reverse=True)

    # Calcular caminho pai para o botão "Voltar"
    parent_path = os.path.dirname(req_path) if req_path else None

    # Calcular uso de disco do usuário
    user_usage_raw = 0
    if os.path.exists(user_root):
        for dirpath, _, filenames in os.walk(user_root):
            for f in filenames:
                fp = os.path.join(dirpath, f)
                if not os.path.islink(fp):
                    user_usage_raw += os.path.getsize(fp)
    
    user_usage_formatted = formatar_tamanho(user_usage_raw)
    # Cota de 5GB como exemplo
    user_quota = 5 * 1024 * 1024 * 1024 
    usage_percent = (user_usage_raw / user_quota) * 100 if user_quota > 0 else 0

    is_admin = session.get("role") == "admin"
    return render_template("painel.html", arquivos=arquivos, current_path=req_path, parent_path=parent_path,
                           sort_by=sort_by, order=order, is_admin=is_admin, usuario=session["usuario"],
                           breadcrumbs=breadcrumbs, user_usage_formatted=user_usage_formatted,
                           usage_percent=min(100, usage_percent), quota_formatted=formatar_tamanho(user_quota))

@app.route("/download/<path:nome>")
def download(nome):

    if "logado" not in session:
        return redirect("/")

    user_root = get_user_root()
    return send_from_directory(user_root, nome, as_attachment=True)


@app.route('/download_folder/<path:folder_path>')
def download_folder(folder_path):
    if "logado" not in session:
        return redirect("/")

    # Segurança: Garante que o caminho está dentro da pasta de uploads
    base_dir = os.path.abspath(get_user_root())
    target_folder_abs = os.path.abspath(os.path.join(base_dir, folder_path))

    if not target_folder_abs.startswith(base_dir) or not os.path.isdir(target_folder_abs):
        flash("Pasta não encontrada ou inválida.", "error")
        return redirect(url_for('painel'))

    # Cria um diretório temporário para o arquivo zip
    temp_dir = tempfile.mkdtemp()
    folder_name = os.path.basename(target_folder_abs)
    archive_path_base = os.path.join(temp_dir, folder_name)

    try:
        # Cria o arquivo zip a partir da pasta de destino
        archive_path = shutil.make_archive(archive_path_base, 'zip', target_folder_abs)

        @after_this_request
        def cleanup(response):
            try:
                # Limpa o diretório temporário após o envio da requisição
                shutil.rmtree(temp_dir)
            except Exception as e:
                app.logger.error(f"Erro ao limpar o diretório temporário {temp_dir}: {e}")
            return response

        # Envia o arquivo para download
        return send_file(archive_path, as_attachment=True, download_name=f'{folder_name}.zip')
    except Exception as e:
        shutil.rmtree(temp_dir)
        app.logger.error(f"Erro ao criar o arquivo zip: {e}")
        flash(f"Erro ao criar o arquivo zip.", "error")
        return redirect(url_for('painel', path=os.path.dirname(folder_path)))


@app.route("/view/<path:nome>")
def view_file(nome):

    if "logado" not in session:
        return redirect("/")

    user_root = get_user_root()
    return send_from_directory(user_root, nome)


# @app.route("/delete/<path:nome>")
# def delete(nome):
# 
#     if "logado" not in session:
#         return redirect("/")
# 
#     user_root = get_user_root()
#     caminho = os.path.join(user_root, nome)
# 
#     if os.path.exists(caminho):
#         os.remove(caminho)
#         flash("Arquivo deletado com sucesso!", "success")
# 
#     return redirect("/painel")


@app.route("/criar_pasta", methods=["POST"])
def criar_pasta():

    if "logado" not in session:
        return redirect("/")

    # Pega o caminho atual onde a pasta será criada
    path_atual = request.form.get("path", "")
    nome_pasta = request.form.get("nome_pasta")

    if nome_pasta:
        if ".." in path_atual: path_atual = ""
        
        nome_pasta = os.path.basename(nome_pasta)
        user_root = get_user_root()
        caminho = os.path.join(user_root, path_atual, nome_pasta)

        if not os.path.exists(caminho):
            os.makedirs(caminho)
            flash(f"Pasta '{nome_pasta}' criada com sucesso!", "success")

    return "OK"


@app.route("/rename", methods=["POST"])
def rename():
    if "logado" not in session:
        return redirect("/")

    path_atual = request.form.get("path", "")
    old_name = request.form.get("old_name")
    new_name = request.form.get("new_name")

    if old_name and new_name:
        # Segurança básica
        user_root = get_user_root()
        safe_path = os.path.join(user_root, path_atual).replace("..", "")
        src = os.path.join(safe_path, old_name)
        dst = os.path.join(safe_path, new_name)

        if os.path.exists(src) and not os.path.exists(dst):
            os.rename(src, dst)
            flash(f"Renomeado para '{new_name}' com sucesso!", "success")
    
    return "OK"

@app.route("/move", methods=["POST"])
def move_item():
    if "logado" not in session:
        return "Unauthorized", 401

    item_path = request.form.get("item_path")
    target_folder = request.form.get("target_folder")

    if item_path and target_folder is not None:
        user_root = get_user_root()
        
        # Sanitização básica (remover ..) e construção dos caminhos absolutos
        safe_item_path = os.path.join(user_root, item_path).replace("..", "")
        safe_target_path = os.path.join(user_root, target_folder).replace("..", "")

        # O destino final é a pasta alvo + o nome do arquivo original
        filename = os.path.basename(safe_item_path)
        final_dest_path = os.path.join(safe_target_path, filename)

        if not os.path.exists(safe_item_path):
             return "Item não encontrado", 404
        
        if os.path.exists(safe_item_path) and os.path.isdir(safe_target_path):
            shutil.move(safe_item_path, final_dest_path)
            flash(f"Movido para '{os.path.basename(target_folder)}' com sucesso!", "success")
            return "OK"
    
    return "Erro ao mover", 400

@app.route("/change_password", methods=["POST"])
def change_password():
    if "logado" not in session:
        return "Unauthorized", 401
    
    usuario = session["usuario"]
    old_pass = request.form.get("old_password")
    new_pass = request.form.get("new_password")
    
    users = load_users()
    
    if users[usuario]["senha"] == old_pass:
        users[usuario]["senha"] = new_pass
        save_users(users)
        flash("Senha alterada com sucesso!", "success")
        return "OK"
    else:
        return "Senha atual incorreta", 400

@app.route("/bulk_action", methods=["POST"])
def bulk_action():
    if "logado" not in session:
        return redirect("/")

    action = request.form.get("action")
    files = request.form.getlist("selected_files")
    path_atual = request.form.get("path", "")
    
    if not files:
        flash("Nenhum arquivo selecionado.", "error")
        return redirect(url_for('painel', path=path_atual))

    user_root = get_user_root()
    # Sanitização básica do caminho atual
    safe_current_path = path_atual.replace("..", "").strip("/\\")
    abs_base_path = os.path.join(user_root, safe_current_path)

    if not os.path.exists(abs_base_path):
         flash("Caminho inválido.", "error")
         return redirect(url_for('painel'))

    if action == "delete":
        deleted_count = 0
        for name in files:
            safe_name = os.path.basename(name)
            full_path = os.path.join(abs_base_path, safe_name)
            
            if os.path.exists(full_path):
                try:
                    if os.path.isdir(full_path):
                        shutil.rmtree(full_path)
                    else:
                        os.remove(full_path)
                    deleted_count += 1
                except Exception as e:
                    print(f"Erro ao deletar {safe_name}: {e}")

        flash(f"{deleted_count} itens excluídos.", "success")

    elif action == "download":
        try:
            memory_file = BytesIO()
            with zipfile.ZipFile(memory_file, 'w', zipfile.ZIP_DEFLATED) as zf:
                for name in files:
                    safe_name = os.path.basename(name)
                    full_path = os.path.join(abs_base_path, safe_name)
                    if os.path.exists(full_path):
                         if os.path.isfile(full_path):
                             zf.write(full_path, safe_name)
                         elif os.path.isdir(full_path):
                             for root, dirs, files_in_dir in os.walk(full_path):
                                 for file in files_in_dir:
                                     abs_file = os.path.join(root, file)
                                     rel_file = os.path.relpath(abs_file, abs_base_path)
                                     zf.write(abs_file, rel_file)

            memory_file.seek(0)
            return send_file(memory_file, download_name="arquivos_selecionados.zip", as_attachment=True)
        except Exception as e:
            flash(f"Erro ao criar zip: {e}", "error")

    return redirect(url_for('painel', path=path_atual))

# --- ROTAS DE ADMINISTRAÇÃO ---

@app.route("/admin")
def admin_panel():
    if "logado" not in session or session.get("role") != "admin":
        return redirect("/painel")
    
    users = load_users()
    usage = {}
    usage_raw = {}

    for username in users:
        user_path = os.path.join(UPLOAD_FOLDER, username)
        total_size = 0
        if os.path.exists(user_path):
            for dirpath, _, filenames in os.walk(user_path):
                for f in filenames:
                    fp = os.path.join(dirpath, f)
                    if not os.path.islink(fp):
                        total_size += os.path.getsize(fp)
        usage[username] = formatar_tamanho(total_size)
        usage_raw[username] = total_size

    return render_template("admin.html", users=users, usage=usage, usage_raw=usage_raw)

@app.route("/admin/add_user", methods=["POST"])
def add_user():
    if "logado" not in session or session.get("role") != "admin":
        return redirect("/")
    
    username = request.form.get("username")
    password = request.form.get("password")
    role = request.form.get("role", "user")

    users = load_users()
    if username in users:
        flash("Usuário já existe!", "error")
    else:
        users[username] = {"senha": password, "role": role}
        save_users(users)
        flash("Usuário criado com sucesso!", "success")
    
    return redirect("/admin")

@app.route("/admin/delete_user/<username>")
def delete_user(username):
    if "logado" not in session or session.get("role") != "admin":
        return redirect("/")
    
    users = load_users()
    if username in users and username != "admin": # Impede deletar o admin principal se quiser
        del users[username]
        save_users(users)
        flash("Usuário removido.", "success")
    else:
        flash("Não é possível remover este usuário.", "error")

    return redirect("/admin")

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")


if __name__ == "__main__":

    if not os.path.exists("uploads"):
        os.makedirs("uploads")

    app.run(debug=True, host="0.0.0.0")
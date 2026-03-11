# ☁️ NexusCloud

> Um gerenciador de arquivos self-hosted moderno, seguro e elegante construído com Python (Flask).

![Status](https://img.shields.io/badge/Status-Desenvolvimento-blue)
![Python](https://img.shields.io/badge/Python-3.x-yellow)
![Flask](https://img.shields.io/badge/Framework-Flask-green)

O **NexusCloud** é uma solução completa para armazenamento e gerenciamento de arquivos em nuvem privada. Com uma interface moderna baseada em Glassmorphism, ele oferece recursos avançados como upload drag-and-drop, visualização de mídia, gerenciamento de usuários e cotas de disco.

## ✨ Funcionalidades

### 🚀 Gerenciamento de Arquivos
*   **Upload Drag & Drop:** Arraste arquivos para fazer upload ou para movê-los entre pastas.
*   **CRUD Completo:** Criar pastas, Renomear, Mover e Excluir arquivos/pastas.
*   **Ações em Massa:** Selecione múltiplos itens para baixar (ZIP) ou excluir de uma vez.
*   **Pré-visualização:** Visualize imagens, vídeos, áudios e códigos (TXT, PY, JS) direto no navegador.
*   **Busca e Filtros:** Pesquisa em tempo real e filtro por tipo de arquivo (Imagem, Vídeo, PDF, etc.).

### 🛡️ Segurança e Usuários
*   **Autenticação:** Sistema de login seguro.
*   **Multi-usuário:** Cada usuário possui sua própria pasta isolada.
*   **Admin Panel:** Painel administrativo para criar/remover usuários e monitorar uso de disco.
*   **Cotas de Disco:** Barra de progresso visual mostrando o consumo de armazenamento do usuário.
*   **Alteração de Senha:** Usuários podem alterar suas próprias senhas.

### 🎨 Interface (UI/UX)
*   **Design Moderno:** Estilo Glassmorphism utilizando Tailwind CSS.
*   **Modo Escuro:** Alternância entre tema claro e escuro persistente.
*   **Responsivo:** Funciona perfeitamente em desktops e dispositivos móveis.
*   **QR Code:** Gere QR Codes para compartilhar acesso rápido via mobile.
*   **Breadcrumbs:** Navegação facilitada por trilhas no topo.

## 🛠️ Instalação

1. **Clone o repositório:**
   ```bash
   git clone https://github.com/jacson834/nexuscloud.git
   cd nexuscloud
   ```

2. **Crie um ambiente virtual (Recomendado):**
   ```bash
   # Windows
   python -m venv venv
   .\venv\Scripts\activate

   # Linux/Mac
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Execute a aplicação:**
   ```bash
   python app.py
   ```

5. **Acesse:**
   Abra o navegador em `http://localhost:5000`

## 🔑 Acesso Inicial

O sistema vem configurado com um usuário administrador padrão (definido em `users.json`). **Recomenda-se alterar a senha imediatamente após o primeiro login.**

*   **Usuário:** `admin`
*   **Senha:** `1234`

## 📸 Screenshots

*(Adicione screenshots da sua aplicação aqui futuramente)*

## 🔧 Tecnologias Utilizadas

*   **Backend:** Python, Flask
*   **Frontend:** HTML5, Tailwind CSS (CDN), FontAwesome (CDN)
*   **Scripting:** JavaScript (Vanilla)
*   **Utilitários:** Chart.js (Gráficos), QRCode.js

## 🤝 Contribuição

Contribuições são bem-vindas! Sinta-se à vontade para abrir issues ou enviar pull requests.

1. Faça um Fork do projeto
2. Crie sua Feature Branch (`git checkout -b feature/MinhaFeature`)
3. Commit suas mudanças (`git commit -m 'Adiciona MinhaFeature'`)
4. Push para a Branch (`git push origin feature/MinhaFeature`)
5. Abra um Pull Request

## 📝 Licença

Este projeto está sob a licença MIT.
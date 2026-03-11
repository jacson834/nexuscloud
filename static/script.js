const fileInput = document.getElementById('fileInput');
const dropArea = document.getElementById('dropArea');
const currentPath = document.getElementById('currentPath');
const progressContainer = document.getElementById('progressContainer');
const progressBar = document.getElementById('progressBar');
const progressText = document.getElementById('progressText');
const searchInput = document.getElementById('searchInput');
const typeFilter = document.getElementById('typeFilter');

// Função para mostrar Toast notification
function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    const toastMessage = document.getElementById('toastMessage');
    const icon = toast.querySelector('i');
    const iconWrapper = toast.querySelector('div > div');

    if (!toast || !toastMessage) return;

    toastMessage.textContent = message;

    if (type === 'error') {
        icon.className = 'fa-solid fa-exclamation text-red-500';
        iconWrapper.className = 'w-8 h-8 rounded-full bg-red-100 dark:bg-red-900/30 flex items-center justify-center';
    } else {
        icon.className = 'fa-solid fa-check text-green-500';
        iconWrapper.className = 'w-8 h-8 rounded-full bg-green-100 dark:bg-green-900/30 flex items-center justify-center';
    }

    toast.classList.remove('translate-y-20', 'opacity-0');
    setTimeout(() => {
        toast.classList.add('translate-y-20', 'opacity-0');
    }, 3000);
}

function uploadFiles(files) {
    const formData = new FormData();
    
    for (let i = 0; i < files.length; i++) {
        formData.append('arquivo', files[i]);
    }
    formData.append('path', currentPath.value);

    // Mostrar e resetar a barra de progresso
    progressContainer.classList.remove('hidden');
    progressBar.style.width = '0%';
    progressText.innerText = '0%';

    const xhr = new XMLHttpRequest();
    
    // Evento de progresso
    xhr.upload.onprogress = function(e) {
        if (e.lengthComputable) {
            const percent = (e.loaded / e.total) * 100;
            progressBar.style.width = percent + '%';
            progressText.innerText = Math.round(percent) + '%';
        }
    };

    xhr.onload = function() {
        if (xhr.status === 200) {
            window.location.reload();
        } else {
            showToast('Erro ao enviar arquivo.', 'error');
            progressContainer.classList.add('hidden');
        }
    };

    xhr.open('POST', '/painel', true);
    xhr.send(formData);
}

function toggleCreateFolderModal() {
    const modal = document.getElementById('createFolderModal');
    modal.classList.toggle('hidden');
    const input = document.getElementById('newFolderName');
    
    if (!modal.classList.contains('hidden')) {
        input.value = '';
        setTimeout(() => input.focus(), 100);
    }
}

function submitCreateFolder() {
    const nome = document.getElementById('newFolderName').value;
    
    // Regex para caracteres proibidos em sistemas de arquivos (Windows/Linux)
    const invalidChars = /[<>:"/\\|?*]/;

    if (nome) {
        if (invalidChars.test(nome)) {
            showToast("O nome contém caracteres inválidos: < > : \" / \\ | ? *", "error");
            return;
        }

        const formData = new FormData();
        formData.append("nome_pasta", nome);
        formData.append("path", currentPath.value);
        
        const xhr = new XMLHttpRequest();
        xhr.onload = function() {
            if (xhr.status === 200) {
                window.location.reload();
            } else {
                showToast("Erro ao criar pasta.", "error");
            }
        };
        xhr.open("POST", "/criar_pasta", true);
        xhr.send(formData);
    } else {
        showToast("Digite um nome para a pasta.", "error");
    }
}

function toggleRenameModal() {
    const modal = document.getElementById('renameModal');
    modal.classList.toggle('hidden');
    const input = document.getElementById('renameNewName');
    
    if (!modal.classList.contains('hidden')) {
        setTimeout(() => {
            input.focus();
            input.select();
        }, 100);
    }
}

function renameItem(oldName) {
    document.getElementById('renameOldName').value = oldName;
    document.getElementById('renameNewName').value = oldName;
    toggleRenameModal();
}

function submitRename() {
    const oldName = document.getElementById('renameOldName').value;
    const newName = document.getElementById('renameNewName').value;
    
    // Regex para caracteres proibidos
    const invalidChars = /[<>:"/\\|?*]/;

    if (newName && newName !== oldName) {
        if (invalidChars.test(newName)) {
            showToast("O nome contém caracteres inválidos: < > : \" / \\ | ? *", "error");
            return;
        }

        const formData = new FormData();
        formData.append("old_name", oldName);
        formData.append("new_name", newName);
        formData.append("path", currentPath.value);
        
        const xhr = new XMLHttpRequest();
        xhr.onload = function() {
            if (xhr.status === 200) {
                window.location.reload();
            } else {
                showToast("Erro ao renomear.", "error");
            }
        };
        xhr.open("POST", "/rename", true);
        xhr.send(formData);
    } else {
        toggleRenameModal(); // Fecha se não houve mudança ou está vazio
    }
}

// --- ALTERAR SENHA ---
function togglePasswordModal() {
    const modal = document.getElementById('passwordModal');
    modal.classList.toggle('hidden');
    document.getElementById('oldPassword').value = '';
    document.getElementById('newPassword').value = '';
}

function submitPasswordChange() {
    const oldPass = document.getElementById('oldPassword').value;
    const newPass = document.getElementById('newPassword').value;

    if (!oldPass || !newPass) {
        showToast("Preencha todos os campos", "error");
        return;
    }

    const formData = new FormData();
    formData.append("old_password", oldPass);
    formData.append("new_password", newPass);

    const xhr = new XMLHttpRequest();
    xhr.onload = function() {
        if (xhr.status === 200) {
            window.location.reload();
        } else {
            showToast(xhr.responseText || "Erro ao alterar senha", "error");
        }
    };
    xhr.open("POST", "/change_password", true);
    xhr.send(formData);
}

let qrGenerated = false;
function toggleQRCode() {
    const modal = document.getElementById('qrModal');
    modal.classList.toggle('hidden');
    
    if (!qrGenerated && !modal.classList.contains('hidden')) {
        new QRCode(document.getElementById("qrcode"), {
            text: window.location.href,
            width: 200,
            height: 200
        });
        qrGenerated = true;
    }
}

// --- TEMA DARK ---
function toggleTheme() {
    const html = document.documentElement;
    if (html.classList.contains('dark')) {
        html.classList.remove('dark');
        localStorage.setItem('theme', 'light');
    } else {
        html.classList.add('dark');
        localStorage.setItem('theme', 'dark');
    }
}

// Carregar tema salvo
if (localStorage.getItem('theme') === 'dark') {
    document.documentElement.classList.add('dark');
}

// --- VIEW TOGGLE (LIST/GRID) ---
function toggleView() {
    const container = document.getElementById('fileContainer');
    const viewIcon = document.getElementById('viewIcon');
    
    // Classes da grid: sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4
    if (container.classList.contains('sm:grid-cols-2')) {
        // Mudar para Lista
        container.classList.remove('sm:grid-cols-2', 'lg:grid-cols-3', 'xl:grid-cols-4');
        container.className += ' grid-cols-1 gap-4'; // Garante classes de lista
        if(viewIcon) viewIcon.className = 'fa-solid fa-list';
        localStorage.setItem('viewMode', 'list');
    } else {
        // Mudar para Grade
        container.classList.remove('grid-cols-1', 'gap-4');
        container.classList.add('sm:grid-cols-2', 'lg:grid-cols-3', 'xl:grid-cols-4', 'gap-5');
        if(viewIcon) viewIcon.className = 'fa-solid fa-border-all';
        localStorage.setItem('viewMode', 'grid');
    }
}
// Carregar view salva
if (localStorage.getItem('viewMode') === 'list') {
    const container = document.getElementById('fileContainer');
    const viewIcon = document.getElementById('viewIcon');
    container.classList.remove('sm:grid-cols-2', 'lg:grid-cols-3', 'xl:grid-cols-4', 'gap-5');
    container.classList.add('grid-cols-1', 'gap-4');
    if(viewIcon) viewIcon.className = 'fa-solid fa-list';
}

// --- PREVIEW ---
function openPreview(tipo, url) {
    const modal = document.getElementById('previewModal');
    const img = document.getElementById('previewImage');
    const vid = document.getElementById('previewVideo');
    const txtContainer = document.getElementById('previewTextContainer');
    const txt = document.getElementById('previewText');
    
    // Reseta display
    img.classList.add('hidden');
    vid.classList.add('hidden');
    if(txtContainer) txtContainer.classList.add('hidden');
    
    modal.classList.remove('hidden');
    
    if (tipo === 'imagem') {
        img.src = '/view/' + url;
        img.classList.remove('hidden');
    } else if (tipo === 'video') {
        vid.src = '/view/' + url;
        vid.classList.remove('hidden');
    } else if (tipo === 'texto') {
        if (txtContainer) {
            txtContainer.classList.remove('hidden');
            txt.textContent = "Carregando..."; // Feedback imediato
            
            // Busca o conteúdo do arquivo
            fetch('/view/' + url)
                .then(response => {
                    if (!response.ok) throw new Error("Erro ao carregar arquivo");
                    return response.text();
                })
                .then(text => {
                    txt.textContent = text;
                })
                .catch(err => {
                    txt.textContent = "Erro ao carregar pré-visualização.";
                });
        }
    }
}

function closePreview() {
    document.getElementById('previewModal').classList.add('hidden');
    document.getElementById('previewVideo').pause(); // Para o vídeo ao fechar
    document.getElementById('previewVideo').src = "";
}

// --- DETALHES DO ARQUIVO ---
function openDetails(btn) {
    const data = btn.dataset;
    document.getElementById('detailName').textContent = data.name;
    document.getElementById('detailType').textContent = data.type.toUpperCase();
    document.getElementById('detailSize').textContent = data.size;
    document.getElementById('detailMod').textContent = data.mod;
    document.getElementById('detailCreate').textContent = data.create;
    document.getElementById('detailPerms').textContent = data.perms;
    
    document.getElementById('detailsModal').classList.remove('hidden');
}

function closeDetails() {
    document.getElementById('detailsModal').classList.add('hidden');
}

// --- BUSCA / FILTRO ---
function applyFilters() {
    const term = searchInput ? searchInput.value.toLowerCase() : '';
    const type = typeFilter ? typeFilter.value : 'all';
    const items = document.querySelectorAll('.file-item');

    items.forEach(item => {
        const name = item.querySelector('.file-name').innerText.toLowerCase();
        const itemType = item.dataset.type;

        const matchesSearch = name.includes(term);
        const matchesType = type === 'all' || itemType === type;

        if (matchesSearch && matchesType) {
            item.classList.remove('hidden');
        } else {
            item.classList.add('hidden');
        }
    });
}

if (searchInput) {
    searchInput.addEventListener('input', applyFilters);
}

if (typeFilter) {
    typeFilter.addEventListener('change', applyFilters);
}

fileInput.addEventListener('change', () => {
    uploadFiles(fileInput.files);
});

dropArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropArea.classList.add('border-blue-500', 'bg-blue-50', 'dark:bg-blue-900/20');
});

dropArea.addEventListener('dragleave', () => {
    dropArea.classList.remove('border-blue-500', 'bg-blue-50', 'dark:bg-blue-900/20');
});

dropArea.addEventListener('drop', (e) => {
    e.preventDefault();
    dropArea.classList.remove('border-blue-500', 'bg-blue-50', 'dark:bg-blue-900/20');
    uploadFiles(e.dataTransfer.files);
});

// Clique na área de drop
dropArea.addEventListener('click', () => {
    fileInput.click();
});

// --- DRAG AND DROP INTERNO (Mover Arquivos) ---

function handleDragStart(e) {
    // Armazena o caminho do item que está sendo arrastado
    e.dataTransfer.setData("text/plain", e.currentTarget.dataset.path);
    e.dataTransfer.effectAllowed = "move";
    // Opcional: mudar opacidade visualmente
    e.currentTarget.style.opacity = '0.5';
}

function handleDragOver(e) {
    e.preventDefault(); // Necessário para permitir o drop
    e.dataTransfer.dropEffect = "move";
    
    // Adiciona feedback visual na pasta alvo
    const card = e.currentTarget;
    if (!card.classList.contains('ring-2')) {
        card.classList.add('ring-2', 'ring-blue-500', 'bg-blue-50', 'dark:bg-blue-900/30');
    }
}

function handleDragLeave(e) {
    // Remove feedback visual
    const card = e.currentTarget;
    card.classList.remove('ring-2', 'ring-blue-500', 'bg-blue-50', 'dark:bg-blue-900/30');
}

function handleDrop(e) {
    e.preventDefault();
    const card = e.currentTarget;
    
    // Remove feedback visual e restaura opacidade (será recarregado, mas por garantia)
    card.classList.remove('ring-2', 'ring-blue-500', 'bg-blue-50', 'dark:bg-blue-900/30');
    document.querySelectorAll('.file-item').forEach(el => el.style.opacity = '1');

    const itemPath = e.dataTransfer.getData("text/plain");
    const targetFolder = card.dataset.path;

    // Previne mover uma pasta para dentro dela mesma
    if (itemPath === targetFolder) return;

    const formData = new FormData();
    formData.append("item_path", itemPath);
    formData.append("target_folder", targetFolder);

    const xhr = new XMLHttpRequest();
    xhr.onload = function() {
        if (xhr.status === 200) {
            window.location.reload();
        } else {
            showToast("Erro ao mover item.", "error");
        }
    };
    xhr.open("POST", "/move", true);
    xhr.send(formData);
}

// --- SELECIONAR TUDO ---
function selectAll() {
    const allCheckboxes = document.querySelectorAll('.file-checkbox');
    if (allCheckboxes.length === 0) return;

    const checkedCheckboxes = document.querySelectorAll('.file-checkbox:checked');
    // Se nem todos estiverem selecionados, selecione todos. Caso contrário, desmarque todos.
    const shouldSelectAll = checkedCheckboxes.length < allCheckboxes.length;

    allCheckboxes.forEach(cb => {
        cb.checked = shouldSelectAll;
    });

    updateBulkSelection();
}

// --- AÇÕES EM MASSA ---
function updateBulkSelection() {
    const checkboxes = document.querySelectorAll('.file-checkbox:checked');
    const count = checkboxes.length;
    const actionBar = document.getElementById('bulkActionBar');
    const countDisplay = document.getElementById('selectedCount');

    if (count > 0) {
        actionBar.classList.remove('hidden');
        countDisplay.textContent = count;
    } else {
        actionBar.classList.add('hidden');
    }
}

function clearSelection() {
    document.querySelectorAll('.file-checkbox').forEach(cb => cb.checked = false);
    updateBulkSelection();
}

function submitBulkAction(action) {
    const checkboxes = document.querySelectorAll('.file-checkbox:checked');
    if (checkboxes.length === 0) return;

    if (action === 'delete' && !confirm(`Tem certeza que deseja excluir ${checkboxes.length} itens?`)) {
        return;
    }

    const form = document.getElementById('bulkActionForm');
    const filesContainer = document.getElementById('bulkFilesInputs');
    document.getElementById('bulkActionInput').value = action;

    filesContainer.innerHTML = '';
    checkboxes.forEach(cb => {
        const input = document.createElement('input');
        input.type = 'hidden';
        input.name = 'selected_files';
        input.value = cb.value;
        filesContainer.appendChild(input);
    });

    form.submit();
    
    // Opcional: limpar seleção após envio (o reload da página já fará isso)
    if (action === 'download') {
        setTimeout(clearSelection, 1000);
    }
}
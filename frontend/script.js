const API_URL = 'http://localhost:8000';
let currentLoadedAssets = [];

document.addEventListener('DOMContentLoaded', () => {
    checkLoginState();

    const fileInput = document.getElementById('fileInput');
    const searchInput = document.getElementById('searchInput');
    const searchBtn = document.getElementById('searchBtn');

    fileInput.addEventListener('change', handleFileUpload);
    
    searchBtn.addEventListener('click', () => {
        const query = searchInput.value.trim();
        if (query) {
            searchAssets(query);
        } else {
            loadAssets();
        }
    });

    searchInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            const query = searchInput.value.trim();
            if (query) {
                searchAssets(query);
            } else {
                loadAssets();
            }
        }
    });

    // Filter Buttons Logic
    document.querySelectorAll('.filter-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            // Update active state
            document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
            e.target.classList.add('active');
            
            const filterType = e.target.getAttribute('data-filter');
            applyFilter(filterType);
        });
    });
});

function checkLoginState() {
    const isLoggedIn = localStorage.getItem('isLoggedIn');
    const userName = localStorage.getItem('userName') || 'User';
    
    if (isLoggedIn === 'true') {
        document.getElementById('loginOverlay').classList.remove('active');
        document.getElementById('appContent').style.display = 'block';
        document.getElementById('userInfo').textContent = `Welcome, ${userName}`;
        loadAssets();
    } else {
        document.getElementById('loginOverlay').classList.add('active');
        document.getElementById('appContent').style.display = 'none';
    }
}

window.handleLogin = function(event) {
    event.preventDefault();
    const name = document.getElementById('loginName').value;
    const email = document.getElementById('loginEmail').value;
    
    if (name && email) {
        localStorage.setItem('isLoggedIn', 'true');
        localStorage.setItem('userName', name);
        checkLoginState();
    }
}

window.handleGoogleLogin = function() {
    localStorage.setItem('isLoggedIn', 'true');
    localStorage.setItem('userName', 'Google User');
    checkLoginState();
}

window.handleLogout = function() {
    localStorage.removeItem('isLoggedIn');
    localStorage.removeItem('userName');
    checkLoginState();
}

function applyFilter(type) {
    if (type === 'all') {
        renderAssets(currentLoadedAssets);
    } else if (type === 'other') {
        const filtered = currentLoadedAssets.filter(asset => 
            !asset.file_type || (
                !asset.file_type.includes('image') && 
                !asset.file_type.includes('video') && 
                !asset.file_type.includes('pdf') && 
                !asset.file_type.includes('presentation') &&
                !asset.file_type.includes('powerpoint')
            )
        );
        renderAssets(filtered);
    } else {
        const filtered = currentLoadedAssets.filter(asset => 
            asset.file_type && asset.file_type.includes(type)
        );
        renderAssets(filtered);
    }
}

function showStatus(message, type = 'loading') {
    const statusEl = document.getElementById('statusMessage');
    statusEl.textContent = message;
    statusEl.className = `status-container status-${type}`;
    
    if (type !== 'loading') {
        setTimeout(() => {
            statusEl.style.display = 'none';
        }, 5000);
    }
}

async function handleFileUpload(event) {
    const file = event.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    showStatus('Uploading and analyzing asset with AI...', 'loading');

    try {
        const response = await fetch(`${API_URL}/upload`, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) throw new Error('Upload failed');

        const result = await response.json();
        showStatus('Asset uploaded and tagged successfully!', 'success');
        
        // Clear input
        event.target.value = '';
        
        // Reload assets
        loadAssets();
    } catch (error) {
        console.error('Error:', error);
        showStatus('Failed to upload asset.', 'error');
    }
}

async function loadAssets() {
    document.getElementById('galleryTitle').textContent = 'Recent Assets';
    resetFilters();
    try {
        const response = await fetch(`${API_URL}/assets`);
        const assets = await response.json();
        currentLoadedAssets = assets;
        renderAssets(assets);
    } catch (error) {
        console.error('Error loading assets:', error);
        document.getElementById('assetsGrid').innerHTML = '<p style="color:var(--text-secondary)">Failed to load assets. Ensure backend is running.</p>';
    }
}

async function searchAssets(query) {
    document.getElementById('galleryTitle').textContent = `Search Results for "${query}"`;
    document.getElementById('assetsGrid').innerHTML = '<p style="color:var(--text-secondary)">Searching with AI...</p>';
    resetFilters();
    try {
        const response = await fetch(`${API_URL}/search?q=${encodeURIComponent(query)}`);
        const assets = await response.json();
        currentLoadedAssets = assets;
        renderAssets(assets);
    } catch (error) {
        console.error('Error searching assets:', error);
        document.getElementById('assetsGrid').innerHTML = '<p style="color:var(--text-secondary)">Search failed.</p>';
    }
}

function resetFilters() {
    document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
    document.querySelector('[data-filter="all"]').classList.add('active');
}

function renderAssets(assets) {
    const grid = document.getElementById('assetsGrid');
    grid.innerHTML = '';

    if (assets.length === 0) {
        grid.innerHTML = '<p style="color:var(--text-secondary)">No assets found.</p>';
        return;
    }

    assets.forEach(asset => {
        const card = document.createElement('div');
        card.className = 'asset-card';

        // Determine preview
        let previewHtml = '';
        const isImage = asset.file_type && asset.file_type.startsWith('image/');
        
        if (isImage) {
            previewHtml = `<img src="${API_URL}/files/${asset.id}" alt="${asset.filename}" loading="lazy">`;
        } else if (asset.file_type && asset.file_type.startsWith('video/')) {
            previewHtml = `<video src="${API_URL}/files/${asset.id}" style="width:100%; height:100%; object-fit:cover;" onmouseover="this.play()" onmouseout="this.pause()" muted loop></video>`;
        } else if (asset.file_type === 'application/pdf') {
            previewHtml = `<div class="icon-preview">📄</div>`;
        } else if (asset.file_type && (asset.file_type.includes('presentation') || asset.file_type.includes('powerpoint'))) {
            previewHtml = `<div class="icon-preview">📊</div>`;
        } else {
            previewHtml = `<div class="icon-preview">📁</div>`;
        }

        // Tags
        const tagsHtml = asset.tags && asset.tags.length > 0 && asset.tags[0] !== ""
            ? asset.tags.slice(0, 10).map(tag => `<span class="tag">${tag}</span>`).join('')
            : '<span class="tag">untagged</span>';

        const date = new Date(asset.upload_date).toLocaleDateString();
        
        const deleteBtnHtml = `<button class="delete-btn" onclick="deleteAsset(${asset.id}, event)" title="Delete Asset">🗑️</button>`;

        card.innerHTML = `
            <div class="asset-preview">
                ${previewHtml}
            </div>
            <div class="asset-info">
                <div style="display: flex; justify-content: space-between; align-items: flex-start; gap: 0.5rem;">
                    <div class="asset-name" title="${asset.filename}" style="flex: 1; word-break: break-all;">${asset.filename}</div>
                    ${deleteBtnHtml}
                </div>
                <div class="asset-meta">
                    <span>${date}</span>
                    ${asset.distance ? `<span>Sim: ${(1/asset.distance).toFixed(2)}</span>` : ''}
                </div>
                <div class="asset-tags-container" style="display: flex; gap: 0.5rem; align-items: flex-start;">
                    <div class="asset-tags" style="flex: 1;">
                        ${tagsHtml}
                    </div>
                </div>
            </div>
        `;

        grid.appendChild(card);
    });
}

window.deleteAsset = async function(assetId, event) {
    event.stopPropagation();
    if (confirm('Are you sure you want to delete this asset completely?')) {
        try {
            const response = await fetch(`${API_URL}/files/${assetId}`, { method: 'DELETE' });
            if (response.ok) {
                currentLoadedAssets = currentLoadedAssets.filter(a => a.id !== assetId);
                const activeFilterBtn = document.querySelector('.filter-btn.active');
                if (activeFilterBtn) {
                    applyFilter(activeFilterBtn.getAttribute('data-filter'));
                } else {
                    renderAssets(currentLoadedAssets);
                }
            } else {
                alert('Failed to delete asset');
            }
        } catch (e) {
            console.error(e);
            alert('Error deleting asset');
        }
    }
};

window.goHome = function() {
    document.getElementById('searchInput').value = '';
    loadAssets();
    window.scrollTo({ top: 0, behavior: 'smooth' });
};

window.goBack = function() {
    if (document.getElementById('searchInput').value !== '') {
        window.goHome();
    } else {
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }
};

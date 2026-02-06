async def login() {
    const appleId = document.getElementById('apple-id').value;
    const password = document.getElementById('password').value;

    const response = await fetch('/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ apple_id: appleId, password: password })
    });

    const data = await response.json();
    if (data.status === '2fa_required') {
        const code = prompt("Enter 2FA Code:");
        const res2fa = await fetch('/auth/2fa', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ code: code })
        });
        const status2fa = await res2fa.json();
        if (status2fa.status === 'authenticated' || status2fa.status === 'success') {
            loadDashboard();
        }
    } else if (data.status === 'authenticated') {
        loadDashboard();
    }
}

async def loadDashboard() {
    document.getElementById('login-section').style.display = 'none';
    document.getElementById('transfer-section').style.display = 'flex';
    document.getElementById('auth-status').innerText = 'Authenticated';

    fetchAlbums();
}

async def fetchAlbums() {
    const icloudRes = await fetch('/icloud/albums');
    const icloudData = await icloudRes.json();
    const icloudList = document.getElementById('icloud-albums');
    icloudData.albums.forEach(album => {
        const li = document.createElement('li');
        li.innerText = album;
        icloudList.appendChild(li);
    });

    // QuMagie initialization might need a path, using default for now
    await fetch('/qumagie/init');
    const qumagieRes = await fetch('/qumagie/albums');
    const qumagieData = await qumagieRes.json();
    const qumagieList = document.getElementById('qumagie-albums');
    qumagieData.albums.forEach(album => {
        const li = document.createElement('li');
        li.innerText = album.name;
        qumagieList.appendChild(li);
    });
}

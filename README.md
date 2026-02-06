# iCloud to QuMagie Migration Tool

This tool helps migrate photos and videos from iCloud to a QNAP NAS running QuMagie, with a focus on album-based selection and shooting date filtering.

## 1. Project Structure

- `main.py`: FastAPI server and API endpoints.
- `icloud_client.py`: Logic for iCloud authentication and asset management.
- `qumagie_client.py`: Logic for reading QuMagie's `gallery.db`.
- `static/`: Web frontend (HTML/CSS/JS).
- `Dockerfile`: Container configuration for NAS deployment.

## 2. Key Features

### iCloud Integration
- **Two-Factor Authentication**: Support for 2FA with session persistence.
- **Album & Date Discovery**: Real-time fetching of iCloud albums and grouping assets by date.

### QuMagie Integration
- **Direct Database Access**: Queries the SQLite database used by QuMagie (`gallery.db`) on the NAS.
- **Bi-directional Mapping**: Foundation for moving assets between both platforms.

### Web UI
- Responsive dashboard to view iCloud and QuMagie albums side-by-side and select dates for transfer.

## 3. Deployment Instructions

To run this on your QNAP NAS:

1. **Build the Docker Image**:
   ```bash
   docker build -t icloud2qumagie .
   ```

2. **Run the Container**:
   You need to mount your iCloud sessions and your NAS system directory to the container.
   ```bash
   docker run -d \
     -p 8000:8000 \
     -v /share/CACHEDEV1_DATA:/share/CACHEDEV1_DATA:ro \
     -v ./icloud_sessions:/app/icloud_sessions \
     --name migration-tool \
     icloud2qumagie
   ```

3. **Access the Tool**:
   Open `http://<your-nas-ip>:8000/static/index.html` in your browser.

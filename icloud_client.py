import os
import json
import logging
from pyicloud import PyiCloudService
from pyicloud.exceptions import PyiCloud2SARequiredError

logger = logging.getLogger(__name__)

class iCloudClient:
    def __init__(self, apple_id, password, cookie_directory="./icloud_sessions"):
        self.apple_id = apple_id
        self.password = password
        self.cookie_directory = cookie_directory
        if not os.path.exists(self.cookie_directory):
            os.makedirs(self.cookie_directory)
        
        self.api = PyiCloudService(
            apple_id, 
            password, 
            cookie_directory=self.cookie_directory
        )

    def handle_2fa(self, code=None):
        """
        Handles the 2FA process. 
        If code is None, it checks if 2FA is needed and returns status.
        If code is provided, it attempts to validate the code.
        """
        if self.api.requires_2fa:
            if code is None:
                logger.info("Two-factor authentication required.")
                return {"status": "2fa_required", "devices": self.api.trusted_devices}
            
            result = self.api.validate_2fa_code(code)
            if not result:
                logger.error("Failed to verify 2FA code")
                return {"status": "error", "message": "Failed to verify 2FA code"}
            
            if not self.api.is_trusted_session:
                logger.info("Session is not trusted. Requesting trust...")
                self.api.trust_session()
            
            return {"status": "success"}
        return {"status": "authenticated"}

    def get_albums(self):
        """Returns a list of photo albums."""
        return self.api.photos.albums.keys()

    def get_album_assets_by_date(self, album_name, start_date=None, end_date=None):
        """
        Fetches assets in an album and returns a summary of dates.
        In a real scenario, we might want to group by YYYY-MM-DD.
        """
        album = self.api.photos.albums.get(album_name)
        if not album:
            return []
        
        # This can be slow for large albums, so we should return a generator or a summary
        # For the UI, we just need the counts per date.
        date_counts = {}
        for photo in album:
            # photo.created is a datetime object
            date_str = photo.created.strftime("%Y-%m-%d")
            date_counts[date_str] = date_counts.get(date_str, 0) + 1
            
        return date_counts

    def download_photo(self, photo_id, destination_path):
        """Downloads a specific photo."""
        # This will be implemented in detail later
        pass

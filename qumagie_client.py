import sqlite3
import os
import logging

logger = logging.getLogger(__name__)

class QuMagieClient:
    def __init__(self, db_path):
        """
        db_path: Path to gallery.db on the NAS
        """
        self.db_path = db_path

    def _get_connection(self):
        if not os.path.exists(self.db_path):
            raise FileNotFoundError(f"QuMagie database not found at {self.db_path}")
        return sqlite3.connect(self.db_path)

    def get_albums(self):
        """
        Retrieves manual albums from QuMagie's database.
        The table structure usually involves 'album' and potentially 'album_item'.
        Based on community info, manual albums are often in the 'album' table.
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                # Note: Table names might vary by version, typical table is 'album'
                # We fetch album name and ID.
                cursor.execute("SELECT album_id, album_name FROM album WHERE is_manual=1")
                rows = cursor.fetchall()
                return [{"id": row[0], "name": row[1]} for row in rows]
        except Exception as e:
            logger.error(f"Error reading QuMagie database: {e}")
            return []

    def get_album_assets_by_date(self, album_id):
        """
        Summary of asset counts by shooting date within a QuMagie album.
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                # Join album_item with media_file to get shooting date
                # Table names and column names are estimates based on standard QNAP patterns
                query = """
                SELECT date(m.shooting_time, 'unixepoch'), count(*)
                FROM album_item ai
                JOIN media_file m ON ai.file_id = m.file_id
                WHERE ai.album_id = ?
                GROUP BY 1
                """
                cursor.execute(query, (album_id,))
                rows = cursor.fetchall()
                return {row[0]: row[1] for row in rows if row[0]}
        except Exception as e:
            logger.error(f"Error reading QuMagie database assets: {e}")
            return {}

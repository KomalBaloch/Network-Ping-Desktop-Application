import oracledb
from .encryption import CredentialManager
import cryptography.hazmat.backends.openssl



class Database:
    def __init__(self):
        self.conn = None

    def connect(self):
        try:
            cm = CredentialManager()
            user, password, dsn = cm.decrypt_credentials()

            self.conn = oracledb.connect(
                user=user,
                password=password,
                dsn=dsn
                
            )
            return True

        except Exception as e:
            raise Exception(f"Database Connection Error: {str(e)}")

    def get_all_ips(self):
        try:
            if self.conn is None:
                self.connect()

            cursor = self.conn.cursor()
            cursor.execute("SELECT IP_ID, IP_ADDRESS FROM NETWORK_IPS ORDER BY IP_ID")
            return cursor.fetchall()

        except Exception as e:
            raise Exception(f"Error fetching IPs: {str(e)}")
        
    def insert_log(self, ip, status, ms, timestamp):
        try:
            if self.conn is None:
               self.connect()

            cursor = self.conn.cursor()

            query = """
                 INSERT INTO NETWORK_PING_LOGS (IP_ID, STATUS, RESPONSE_MS, TIMESTAMP)
                 VALUES (:1, :2, :3, :4)
            """

            cursor.execute(query, (ip, status, ms, timestamp))
            self.conn.commit()
  
        except Exception as e:
              raise Exception(f"Error inserting log: {str(e)}")
        
    def get_summary_stats(self):
        cursor = self.conn.cursor()

        query = """
           SELECT
               (SELECT COUNT(*) FROM NETWORK_IPS) AS total_ips,
               (SELECT COUNT(*) FROM NETWORK_PING_LOGS WHERE TRUNC(timestamp) = TRUNC(SYSDATE)) AS todays_logs,
               (SELECT ROUND(AVG(response_ms), 2) FROM NETWORK_PING_LOGS WHERE status='Connected') AS avg_ms,
               (SELECT ROUND((SUM(CASE WHEN status='Connected' THEN 1 END) /
                              COUNT(*)) * 100,2)
               FROM NETWORK_PING_LOGS) AS success_rate
           FROM dual
        """

        cursor.execute(query)
        return cursor.fetchone()

    def count_ips(self):
        try:
            if self.conn is None:
                self.connect()
            cursor = self.conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM NETWORK_IPS")
            return cursor.fetchone()[0]
        except Exception as e:
            raise Exception(f"Error counting IPs: {str(e)}")

    def count_logs(self):
        try:
            if self.conn is None:
                self.connect()
            cursor = self.conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM NETWORK_PING_LOGS")
            return cursor.fetchone()[0]
        except Exception as e:
            raise Exception(f"Error counting logs: {str(e)}")

    def count_status(self):
        try:
            if self.conn is None:
                self.connect()
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT 
                    SUM(CASE WHEN STATUS='Connected' THEN 1 ELSE 0 END),
                    SUM(CASE WHEN STATUS!='Connected' THEN 1 ELSE 0 END)
                FROM NETWORK_PING_LOGS
            """)
            return cursor.fetchone()
        except Exception as e:
            raise Exception(f"Error counting status: {str(e)}")

    def avg_response_by_ip(self):
        try:
            if self.conn is None:
                self.connect()
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT ip_address, AVG(response_ms)
                FROM NETWORK_IPS i
                JOIN NETWORK_PING_LOGS l ON i.ip_id = l.ip_id
                WHERE l.response_ms > 0
                GROUP BY ip_address
                FETCH FIRST 8 ROWS ONLY
            """)
            return cursor.fetchall()
        except Exception as e:
            raise Exception(f"Error fetching average response: {str(e)}")

    def get_latest_logs(self):
        try:
            if self.conn is None:
                self.connect()
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT i.ip_address, l.status, l.response_ms, l.timestamp
                FROM NETWORK_PING_LOGS l
                JOIN NETWORK_IPS i ON l.ip_id = i.ip_id
                ORDER BY l.log_id DESC
                FETCH FIRST 20 ROWS ONLY
            """)
            return cursor.fetchall()
        except Exception as e:
            raise Exception(f"Error fetching latest logs: {str(e)}")

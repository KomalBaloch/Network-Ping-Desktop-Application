
# Network Ping Monitoring Application

A professional PyQt6-based desktop application developed as an official project at SSGC (Sui Southern Gas Company).
The goal is to monitoring network hosts, automating periodic ping tasks, securely managing credentials, and analyzing connectivity through charts and dashboards.

---

## 🚀 Features

### **1. Scheduler Module**
- Add/manage IPs for automated pinging.
- APScheduler-based background jobs.
- Clean thread lifecycle.
- Oracle DB logging.
- No CMD popup (Windows-safe `subprocess.CREATE_NO_WINDOW`).

---

### **2. Reports / Dashboard Module**
- Professional dashboard UI showing:
  - Total Registered IPs
  - Total Logs
  - Connected vs Disconnected Counts
  - Average Response Times (Top 8)
  - Latest 20 Logs Table
- Implemented using PyQt6 Charts.

---

### **3. Secure Credential Handling**
- Encrypted credentials using `cryptography.Fernet`.
- Uses `credentials.enc` + `secret.key`.
- Auto-detects PyInstaller mode (`sys._MEIPASS`).

---

## 🔑 Generating Encrypted Credentials (Before First Run)

This project does not store plain-text database credentials inside the code.
Instead, you must generate your own encrypted credential files:

```
resources/secret.key
resources/credentials.enc
```

A helper script is already included for this.

### ➡️ Step 1: Add your Oracle credentials

Open the file:

```
credentials_generate.py
```

Update these values:

```
ORACLE_USER = "your_user"
ORACLE_PASSWORD = "your_password"
ORACLE_DSN = "host:port/service"
```

### ➡️ Step 2: Generate the encrypted files

From the project root directory, run:

```
python credentials_generate.py
```

This will create:

```
resources/secret.key
resources/credentials.enc
```

These files are required for the application to decrypt credentials at runtime.

---

### **4. PyInstaller-Safe Paths**
```python
if getattr(sys, "frozen", False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
```

---

## 🛠️ Tech Stack

| Component         | Technology             |
|------------------|------------------------|
| Lanaguage         | Python                 |
| UI Framework      | PyQt6                 |
| Charts            | PyQt6-Charts          |
| Background Jobs   | APScheduler            |
| Database          | OracleDB (python-oracledb) |
| Encryption        | cryptography (Fernet)  |
| Packaging         | PyInstaller            |
| OS Support        | Windows                |

---

## 📂 Project Structure

```
app/
│  main.py
│  credentials_generate.py
│
├── core/
│     db.py
│     ping.py
│     encryption.py
│
├── gui/
│     main_window.py
│     scheduler_tab.py
│     reports_tab.py
│
resources/
    secret.key
    credentials.enc
    icons/
```

---

## ⚙️ Running the App (Source Code)

### Install dependencies
```
pip install -r requirements.txt
```

### Run
```
python app/main.py
```

---

## 🏗️ Building EXE (Final Working Command)

```
pyinstaller --noconfirm -w ^
 --distpath "D:\NetworkAppBuild" ^
 --workpath "D:\NetworkAppBuild\build" ^
 --name NetworkPingApp ^
 --add-data "resources;resources" ^
 --collect-all cryptography ^
 --icon=resources/icons/ssgc.png ^
 app/main.py
```

### Why this works:
- Bundles full cryptography including OpenSSL backend needed by python-oracledb thin mode.
- Prevents DPY‑3016 error.
- Avoids flashing CMD windows using:
```python
creationflags=subprocess.CREATE_NO_WINDOW
```

---

## 🔒 Security Notes
- Never regenerate `secret.key`.
- Keep `credentials.enc` secure.
- Do not commit real DB credentials.

---

## ❤️ 👩‍💻 Author (SSGC Project)
A network automation & Python enthusiast.


**Developed by [Komal Sakhidad](https://www.linkedin.com/in/KomalBaloch)**  
💻 Python & JavaScript Developer  
📩 For queries or collaboration: **komalbalochhasni@gmail.com**  
🌐 [GitHub](https://github.com/KomalBaloch/) • [LinkedIn](https://www.linkedin.com/in/KomalBaloch) 

---

## 📝 License
MIT License.


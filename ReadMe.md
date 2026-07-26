**Subject: Setup Instructions & Recent Changes Integration**

---

### For the Team Member (Project Setup)

To incorporate the changes made yesterday into the current project, follow these steps:

1. **Database Setup**

   * Once you start the backend, a database file will be created automatically.
   * Open this file using any SQLite viewer (e.g., DB Browser for SQLite).
   * You can inspect and manage the data directly from there.

2. **Running the Project**

   * Open **two terminals**:

     **Terminal 1 (Backend):**

     ```bash
     python backend.py
     ```

     **Terminal 2 (Frontend):**

     ```bash
     npm run dev
     ```

---

### For Setup (Environment & Dependencies)

#### Create Virtual Environment (Python 3.11)

```bash
py -3.11 -m venv venv
venv\Scripts\activate
```

#### Install Required Packages

```bash
pip install fastapi uvicorn transformers torch deep-translator
```

---

### Notes

* Ensure Python 3.11 is used (not 3.14 or newer).
* First backend run may take time due to model loading.
* Keep both backend and frontend running simultaneously for full functionality.

---

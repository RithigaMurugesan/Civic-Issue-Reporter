# 🏛️ CivicReport Pro — AI-Based Civic Issue Reporting System

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.36+-red?style=flat&logo=streamlit)
![SQLite](https://img.shields.io/badge/Database-SQLite-green?style=flat&logo=sqlite)
![License](https://img.shields.io/badge/License-MIT-yellow?style=flat)

A full-stack civic complaint management web application built with **Python** and **Streamlit**. Citizens can register, report public infrastructure issues, and track their complaint status. Admins can manage all complaints, view analytics, and read citizen feedback — all in one platform.

---

## 🌐 Live Demo

👉 [View on Streamlit Cloud](https://your-app-link.streamlit.app)

---

## ✨ Features

### 👤 Citizen Portal
- 🔐 **Register & Login** — Secure account with hashed passwords
- 🏠 **Home Dashboard** — Personal stats and quick actions
- 📤 **Report Issue** — Submit complaints with image upload
- 🤖 **AI Auto-Categorization** — Automatically detects issue type from description
- 📁 **My Complaints** — Track status of all your submitted reports
- 💬 **Feedback** — Rate and review the platform

### 🛡️ Admin Portal
- 📊 **Analytics Dashboard** — Pie charts, bar graphs, trend lines
- 📋 **All Complaints** — View, filter, and update complaint status
- 💬 **Feedback Viewer** — See all citizen feedback and average rating

---

## 🤖 AI Categories Supported

| Category | Keywords Detected |
|---|---|
| 🕳️ Pothole | pothole, road damage, road crack, bumpy road |
| 💡 Streetlight | street light, lamp, no light, dark road |
| 🗑️ Garbage | garbage, trash, waste, litter, sanitation |
| 💧 Water | water, pipe, leak, flood, drain, sewage |
| 🏗️ Road | footpath, pavement, construction, bridge |
| 🌳 Parks | park, garden, tree, playground |
| 📋 General | anything else |

---

## 🗂️ Project Structure

```
civic-pro/
│
├── app.py              # Main Streamlit application (all pages + routing)
├── database.py         # SQLite database operations
├── categorizer.py      # AI keyword-based issue classification
├── requirements.txt    # Python dependencies
│
├── .streamlit/
│   └── config.toml     # Streamlit theme and server config
│
└── uploads/            # Uploaded complaint images (local only)
```

---

## 🚀 Run Locally

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/civic-issue-reporter.git
cd civic-issue-reporter
```

### 2. Install Dependencies
```bash
pip install streamlit plotly pandas pillow python-dotenv
```

### 3. Run the App
```bash
streamlit run app.py
```

### 4. Open in Browser
```
http://localhost:8501
```

---

## 🔑 Default Admin Login

| Field | Value |
|---|---|
| Email | admin@civic.gov |
| Password | Admin@123 |

> You can register new citizen accounts directly from the login page.

---

## ☁️ Deploy on Streamlit Cloud

1. Push this project to a **GitHub repository**
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Sign in with GitHub
4. Click **New App** → select your repo
5. Set **Main file:** `app.py`
6. Click **Deploy**

> ⚠️ For cloud deployment, the uploads folder uses `/tmp/uploads` (images reset on redeploy). The SQLite database also resets — use a cloud database like [Supabase](https://supabase.com) for persistent data.

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit |
| Backend | Python |
| Database | SQLite |
| Charts | Plotly |
| Data | Pandas |
| AI | Keyword Classification |
| Auth | SHA-256 Password Hashing |
| Images | Pillow |

---

## 📸 Screenshots

### 🔐 Login Page
> Secure login and registration for citizens and admin

### 🏠 Home Dashboard
> Personal complaint stats and quick action buttons

### 📤 Report Issue
> AI detects issue category in real-time as you type

### 📊 Admin Dashboard
> Charts showing complaints by category, status, and daily trend

---

## 🔮 Future Improvements

- [ ] Email confirmation on complaint submission
- [ ] Map integration to pin issue locations
- [ ] Push notifications on status change
- [ ] Cloud database (PostgreSQL / Supabase)
- [ ] Export complaints as CSV/PDF
- [ ] Mobile app version

---

## 👩‍💻 Author

**Rithiga M R**
- 🎓 Web & AI Integration Developer
- 📧 rithigamurugesan77@gmail.com

---

## 📄 License

This project is licensed under the **MIT License** — feel free to use and modify it.

---

> ⭐ If you found this project helpful, please give it a star on GitHub!

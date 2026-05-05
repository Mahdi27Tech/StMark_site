# St Mark Vocational Secondary School – Web Application

A full-featured school website built with Flask + SQLite, including:
- Public website (Home, About, News, Sports, Innovations, E-Learning, Collaborations, Gallery)
- Student Portal (results, fees, learning resources) via secret key login
- Teacher Portal (mark entry, file uploads) via secret key login
- Hidden Admin Panel at `/stmarkadmin` (not linked anywhere on the site)
- AI-powered school chatbot on every page

---

## 🖥️ Setup Instructions

### 1. Prerequisites
Make sure you have **Python 3.8+** installed.

### 2. Install dependencies
Open a terminal in this folder and run:
```bash
pip install -r requirements.txt
```

### 3. Run the app
```bash
python app.py
```

The app will start at: **http://localhost:5000**

---

## 🔑 Access Points

| URL | Who | Credentials |
|-----|-----|-------------|
| `http://localhost:5000` | Public | No login needed |
| `/student/login` | Students | Secret key from admin |
| `/teacher/login` | Teachers | Secret key from admin |
| `/stmarkadmin` | Admin/Technician | See below |

### Admin Password
```
StMark@Admin2024!
```
> ⚠️ Change this in `app.py` → `ADMIN_PASSWORD` before going live.

---

## 🚀 First-Time Setup (Admin Steps)

1. Go to `http://localhost:5000/stmarkadmin`
2. Login with the admin password above
3. **Add Subjects** – Go to Subjects tab (pre-seeded O-Level & A-Level subjects already included)
4. **Register Students** – Go to Students tab, fill in details; a unique secret key is auto-generated
5. **Add Teachers** – Go to Teachers tab; a unique secret key is auto-generated
6. **Upload Gallery Photos** – Go to Gallery tab; tag photos as `home` for the homepage slider
7. **Publish News** – Go to News tab and create articles
8. **Add Fee Records** – Go to Fees tab after registering students
9. **Add Collaborations** – Go to Collaborations tab

---

## 📁 Project Structure

```
stmark/
├── app.py                    ← Main Flask application
├── requirements.txt          ← Python dependencies
├── README.md                 ← This file
├── instance/
│   └── stmark.db             ← SQLite database (auto-created on first run)
├── static/
│   ├── css/                  ← Custom stylesheets (optional extras)
│   ├── js/                   ← Custom scripts (optional extras)
│   ├── images/               ← Static images (logo, badge etc.)
│   └── uploads/
│       ├── gallery/          ← Uploaded gallery & page photos
│       ├── notes/            ← Teacher-uploaded notes
│       ├── quizzes/          ← Teacher-uploaded quizzes
│       ├── textbooks/        ← Teacher-uploaded textbooks
│       ├── videos/           ← Teacher-uploaded videos
│       └── staff/            ← Staff & teacher photos
└── templates/
    ├── base.html             ← Base layout (badge, nav, footer, chatbot)
    ├── home.html             ← Homepage with slider
    ├── about.html            ← About page
    ├── news.html             ← News listing
    ├── news_detail.html      ← Single news article
    ├── gallery.html          ← Photo gallery with lightbox
    ├── sports.html           ← Sports page
    ├── innovations.html      ← Innovations page
    ├── elearning.html        ← E-Learning resources
    ├── collaborations.html   ← Partners/collaborations
    ├── student_login.html    ← Student secret key login
    ├── student_portal.html   ← Student dashboard (results, fees, resources)
    ├── teacher_login.html    ← Teacher secret key login
    ├── teacher_portal.html   ← Teacher dashboard (marks, uploads)
    ├── admin_login.html      ← Hidden admin login
    ├── admin_dashboard.html  ← Admin overview
    ├── admin_students.html   ← Student management
    ├── admin_teachers.html   ← Teacher management
    ├── admin_staff.html      ← Non-teaching staff management
    ├── admin_subjects.html   ← Subject management
    ├── admin_fees.html       ← Fee records & payments
    ├── admin_news.html       ← News publishing
    ├── admin_gallery.html    ← Photo uploads
    └── admin_collaborations.html ← Partners management
```

---

## 📊 Database Models

| Model | Description |
|-------|-------------|
| Student | O-Level/A-Level students with secret keys |
| Teacher | Teachers with subject assignments and secret keys |
| Staff | Non-teaching staff |
| Subject | Subjects by level (O/A-Level) |
| Result | BOT(20%) + MOT(30%) + EOT(50%) grading with D1–F9 scale |
| Fee | Fee records with payment tracking and % progress |
| Resource | Notes, quizzes, textbooks, videos uploaded by teachers |
| Gallery | Photos tagged by category and page |
| News | Articles with categories and publish/unpublish |
| Collaboration | Partner organisations |
| ChatLog | Chatbot conversation logs |

---

## 🎓 Grading Scale (UCE/UACE Uganda)

| Grade | Score Range |
|-------|-------------|
| D1 | 80 – 100 |
| D2 | 70 – 79 |
| C3 | 65 – 69 |
| C4 | 60 – 64 |
| C5 | 55 – 59 |
| C6 | 50 – 54 |
| P7 | 45 – 49 |
| P8 | 40 – 44 |
| F9 | Below 40 |

---

## 🔒 Security Notes

- The admin page (`/stmarkadmin`) has **no link** anywhere on the public site
- All student and teacher authentication uses randomly generated secret keys
- Change `ADMIN_PASSWORD` and `SECRET_KEY` in `app.py` before deploying publicly
- For production, use HTTPS and set `DEBUG = False`

---

## 🌐 Deploying to a Real Domain (e.g. stmark.com)

1. Get a Linux VPS (DigitalOcean, Render, Railway etc.)
2. Install `gunicorn`: `pip install gunicorn`
3. Run: `gunicorn -w 4 -b 0.0.0.0:8000 app:app`
4. Set up **Nginx** as a reverse proxy
5. Get an SSL certificate with **Let's Encrypt / Certbot**
6. Your admin URL will be: `https://stmark.com/stmarkadmin`

---

*Built for St Mark Vocational Secondary School – "Excellence Through Knowledge and Skill"*

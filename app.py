from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime
from functools import wraps
import os, json, random, string

app = Flask(__name__)
app.config['SECRET_KEY'] = 'stmark-vocational-2024-xk92pq'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///stmark.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join('static', 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB

ADMIN_PASSWORD = 'StMark@Admin2024!'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'docx', 'pptx', 'mp4'}

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'student_login'

@app.context_processor
def inject_now():
    return {'now': datetime.utcnow()}


# ─────────────────────────────────────────
#  MODELS
# ─────────────────────────────────────────

class Student(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.String(20), unique=True, nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True)
    level = db.Column(db.String(10), nullable=False)  # 'O-Level' or 'A-Level'
    form = db.Column(db.String(10), nullable=False)   # e.g. 'S1','S2'...'S6'
    stream = db.Column(db.String(50))                 # e.g. 'Sciences','Arts','Commerce'
    secret_key = db.Column(db.String(20), unique=True, nullable=False)
    year = db.Column(db.Integer, default=datetime.now().year)
    is_active = db.Column(db.Boolean, default=True)
    photo = db.Column(db.String(200), default='default_student.png')
    results = db.relationship('Result', backref='student', lazy=True)
    fees = db.relationship('Fee', backref='student', lazy=True)
    def get_id(self): return f"student_{self.id}"

class Teacher(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    teacher_id = db.Column(db.String(20), unique=True, nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True)
    subject = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(100))
    secret_key = db.Column(db.String(20), unique=True, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    photo = db.Column(db.String(200), default='default_teacher.png')
    def get_id(self): return f"teacher_{self.id}"

class Staff(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    staff_id = db.Column(db.String(20), unique=True, nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    photo = db.Column(db.String(200), default='default_staff.png')

class Subject(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    code = db.Column(db.String(20), unique=True, nullable=False)
    level = db.Column(db.String(10), nullable=False)  # O-Level or A-Level
    stream = db.Column(db.String(50))
    results = db.relationship('Result', backref='subject', lazy=True)

class Result(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey('subject.id'), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('teacher.id'))
    term = db.Column(db.String(20), nullable=False)    # Term 1,2,3
    year = db.Column(db.Integer, nullable=False)
    bot = db.Column(db.Float, default=0)   # Beginning of Term
    mot = db.Column(db.Float, default=0)   # Middle of Term
    eot = db.Column(db.Float, default=0)   # End of Term
    total = db.Column(db.Float, default=0)
    grade = db.Column(db.String(5))
    remarks = db.Column(db.String(200))
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)

    def compute(self):
        self.total = round((self.bot * 0.2) + (self.mot * 0.3) + (self.eot * 0.5), 1)
        if self.total >= 80: self.grade = 'D1'
        elif self.total >= 70: self.grade = 'D2'
        elif self.total >= 65: self.grade = 'C3'
        elif self.total >= 60: self.grade = 'C4'
        elif self.total >= 55: self.grade = 'C5'
        elif self.total >= 50: self.grade = 'C6'
        elif self.total >= 45: self.grade = 'P7'
        elif self.total >= 40: self.grade = 'P8'
        else: self.grade = 'F9'
        return self

class Fee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    term = db.Column(db.String(20), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    total_fee = db.Column(db.Float, nullable=False)
    amount_paid = db.Column(db.Float, default=0)
    payment_date = db.Column(db.DateTime)
    remarks = db.Column(db.String(200))

    @property
    def balance(self): return self.total_fee - self.amount_paid
    @property
    def percent_paid(self):
        if self.total_fee == 0: return 0
        return round((self.amount_paid / self.total_fee) * 100, 1)
    @property
    def status(self):
        p = self.percent_paid
        if p >= 100: return 'Fully Paid'
        elif p >= 50: return 'Partial'
        else: return 'Pending'

class Resource(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    type = db.Column(db.String(20), nullable=False)  # note, quiz, textbook, video
    file_path = db.Column(db.String(300), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey('subject.id'))
    teacher_id = db.Column(db.Integer, db.ForeignKey('teacher.id'))
    level = db.Column(db.String(10))
    form = db.Column(db.String(10))
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)

class Gallery(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    description = db.Column(db.Text)
    file_path = db.Column(db.String(300), nullable=False)
    category = db.Column(db.String(50), default='general')  # general,sports,events,innovations
    page_tag = db.Column(db.String(50), default='gallery')
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)

class News(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), default='general')
    image = db.Column(db.String(300))
    published_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_published = db.Column(db.Boolean, default=True)

class Collaboration(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    partner_name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    logo = db.Column(db.String(300))
    website = db.Column(db.String(200))
    since = db.Column(db.Integer)

class ChatLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.String(100))
    message = db.Column(db.Text)
    response = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)


# ─────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def gen_key(length=10):
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))

def save_file(file, subfolder='gallery'):
    if file and allowed_file(file.filename):
        fn = secure_filename(file.filename)
        ts = datetime.now().strftime('%Y%m%d%H%M%S')
        fn = f"{ts}_{fn}"
        path = os.path.join(app.config['UPLOAD_FOLDER'], subfolder)
        os.makedirs(path, exist_ok=True)
        file.save(os.path.join(path, fn))
        return f"uploads/{subfolder}/{fn}"
    return None

@login_manager.user_loader
def load_user(user_id):
    if user_id.startswith('student_'):
        return Student.query.get(int(user_id.split('_')[1]))
    elif user_id.startswith('teacher_'):
        return Teacher.query.get(int(user_id.split('_')[1]))
    return None

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated

def teacher_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not isinstance(current_user, Teacher):
            return redirect(url_for('teacher_login'))
        return f(*args, **kwargs)
    return decorated


# ─────────────────────────────────────────
#  PUBLIC ROUTES
# ─────────────────────────────────────────

@app.route('/')
def home():
    hero_images = Gallery.query.filter_by(page_tag='home').limit(6).all()
    news = News.query.filter_by(is_published=True).order_by(News.published_at.desc()).limit(3).all()
    collabs = Collaboration.query.limit(6).all()
    return render_template('home.html', hero_images=hero_images, news=news, collabs=collabs)

@app.route('/about')
def about():
    staff = Staff.query.all()
    teachers = Teacher.query.filter_by(is_active=True).all()
    return render_template('about.html', staff=staff, teachers=teachers)

@app.route('/news')
def news():
    all_news = News.query.filter_by(is_published=True).order_by(News.published_at.desc()).all()
    return render_template('news.html', news=all_news)

@app.route('/news/<int:nid>')
def news_detail(nid):
    article = News.query.get_or_404(nid)
    related = News.query.filter(News.id != nid, News.is_published==True).limit(3).all()
    return render_template('news_detail.html', article=article, related=related)

@app.route('/gallery')
def gallery():
    photos = Gallery.query.order_by(Gallery.uploaded_at.desc()).all()
    return render_template('gallery.html', photos=photos)

@app.route('/sports')
def sports():
    photos = Gallery.query.filter_by(category='sports').all()
    news_items = News.query.filter_by(category='sports', is_published=True).limit(5).all()
    return render_template('sports.html', photos=photos, news_items=news_items)

@app.route('/innovations')
def innovations():
    photos = Gallery.query.filter_by(category='innovations').all()
    news_items = News.query.filter_by(category='innovations', is_published=True).limit(5).all()
    return render_template('innovations.html', photos=photos, news_items=news_items)

@app.route('/elearning')
def elearning():
    if isinstance(current_user, Student):
        resources = Resource.query.filter(
            (Resource.level == current_user.level) | (Resource.level == None)
        ).order_by(Resource.uploaded_at.desc()).all()
    else:
        resources = Resource.query.order_by(Resource.uploaded_at.desc()).limit(20).all()
    subjects = Subject.query.all()
    return render_template('elearning.html', resources=resources, subjects=subjects)

@app.route('/collaborations')
def collaborations():
    collabs = Collaboration.query.all()
    return render_template('collaborations.html', collabs=collabs)


# ─────────────────────────────────────────
#  STUDENT PORTAL
# ─────────────────────────────────────────

@app.route('/student/login', methods=['GET', 'POST'])
def student_login():
    if request.method == 'POST':
        key = request.form.get('secret_key', '').strip()
        student = Student.query.filter_by(secret_key=key, is_active=True).first()
        if student:
            login_user(student)
            return redirect(url_for('student_portal'))
        flash('Invalid student key. Please check and try again.', 'danger')
    return render_template('student_login.html')

@app.route('/student/portal')
@login_required
def student_portal():
    if not isinstance(current_user, Student):
        return redirect(url_for('student_login'))
    term = request.args.get('term', 'Term 1')
    year = request.args.get('year', datetime.now().year, type=int)
    results = Result.query.filter_by(student_id=current_user.id, term=term, year=year).all()
    fees = Fee.query.filter_by(student_id=current_user.id, year=year).all()
    resources = Resource.query.filter(
        (Resource.level == current_user.level),
        (Resource.form == current_user.form) | (Resource.form == None)
    ).order_by(Resource.uploaded_at.desc()).limit(10).all()
    return render_template('student_portal.html', results=results, fees=fees,
                           resources=resources, term=term, year=year)

@app.route('/student/logout')
def student_logout():
    logout_user()
    return redirect(url_for('home'))


# ─────────────────────────────────────────
#  TEACHER PORTAL
# ─────────────────────────────────────────

@app.route('/teacher/login', methods=['GET', 'POST'])
def teacher_login():
    if request.method == 'POST':
        key = request.form.get('secret_key', '').strip()
        teacher = Teacher.query.filter_by(secret_key=key, is_active=True).first()
        if teacher:
            login_user(teacher)
            return redirect(url_for('teacher_portal'))
        flash('Invalid teacher key. Please contact admin.', 'danger')
    return render_template('teacher_login.html')

@app.route('/teacher/portal')
@login_required
@teacher_required
def teacher_portal():
    subjects = Subject.query.all()
    students = Student.query.filter_by(is_active=True).order_by(Student.form, Student.full_name).all()
    resources = Resource.query.filter_by(teacher_id=current_user.id).order_by(Resource.uploaded_at.desc()).all()
    return render_template('teacher_portal.html', subjects=subjects, students=students, resources=resources)

@app.route('/teacher/update-marks', methods=['POST'])
@login_required
@teacher_required
def update_marks():
    data = request.form
    student_id = int(data['student_id'])
    subject_id = int(data['subject_id'])
    term = data['term']
    year = int(data['year'])
    result = Result.query.filter_by(student_id=student_id, subject_id=subject_id, term=term, year=year).first()
    if not result:
        result = Result(student_id=student_id, subject_id=subject_id,
                        teacher_id=current_user.id, term=term, year=year)
        db.session.add(result)
    result.bot = float(data.get('bot', 0))
    result.mot = float(data.get('mot', 0))
    result.eot = float(data.get('eot', 0))
    result.remarks = data.get('remarks', '')
    result.teacher_id = current_user.id
    result.updated_at = datetime.utcnow()
    result.compute()
    db.session.commit()
    flash('Marks updated successfully!', 'success')
    return redirect(url_for('teacher_portal'))

@app.route('/teacher/upload-resource', methods=['POST'])
@login_required
@teacher_required
def upload_resource():
    f = request.files.get('file')
    if not f:
        flash('No file selected.', 'danger')
        return redirect(url_for('teacher_portal'))
    rtype = request.form.get('type', 'note')
    path = save_file(f, subfolder=rtype + 's')
    if not path:
        flash('Invalid file type.', 'danger')
        return redirect(url_for('teacher_portal'))
    res = Resource(
        title=request.form.get('title', f.filename),
        description=request.form.get('description', ''),
        type=rtype,
        file_path=path,
        subject_id=request.form.get('subject_id') or None,
        teacher_id=current_user.id,
        level=request.form.get('level'),
        form=request.form.get('form')
    )
    db.session.add(res)
    db.session.commit()
    flash('Resource uploaded successfully!', 'success')
    return redirect(url_for('teacher_portal'))

@app.route('/teacher/logout')
def teacher_logout():
    logout_user()
    return redirect(url_for('home'))


# ─────────────────────────────────────────
#  ADMIN (hidden URL: /stmarkadmin)
# ─────────────────────────────────────────

@app.route('/stmarkadmin', methods=['GET', 'POST'])
def admin_login():
    if session.get('admin_logged_in'):
        return redirect(url_for('admin_dashboard'))
    if request.method == 'POST':
        if request.form.get('password') == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            session.permanent = True
            return redirect(url_for('admin_dashboard'))
        flash('Invalid admin password.', 'danger')
    return render_template('admin_login.html')

@app.route('/stmarkadmin/dashboard')
@admin_required
def admin_dashboard():
    stats = {
        'students': Student.query.count(),
        'teachers': Teacher.query.count(),
        'staff': Staff.query.count(),
        'news': News.query.count(),
        'gallery': Gallery.query.count(),
        'resources': Resource.query.count(),
    }
    return render_template('admin_dashboard.html', stats=stats)

@app.route('/stmarkadmin/students', methods=['GET', 'POST'])
@admin_required
def admin_students():
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            sk = gen_key()
            while Student.query.filter_by(secret_key=sk).first():
                sk = gen_key()
            sid = f"STM{datetime.now().year}{Student.query.count()+1:04d}"
            s = Student(
                student_id=sid,
                full_name=request.form['full_name'],
                email=request.form.get('email'),
                level=request.form['level'],
                form=request.form['form'],
                stream=request.form.get('stream'),
                secret_key=sk,
                year=int(request.form.get('year', datetime.now().year))
            )
            db.session.add(s)
            db.session.commit()
            flash(f'Student added. Secret Key: {sk}', 'success')
        elif action == 'delete':
            s = Student.query.get(int(request.form['id']))
            if s: db.session.delete(s); db.session.commit(); flash('Student removed.', 'info')
        elif action == 'toggle':
            s = Student.query.get(int(request.form['id']))
            if s: s.is_active = not s.is_active; db.session.commit()
        elif action == 'regen_key':
            s = Student.query.get(int(request.form['id']))
            if s:
                sk = gen_key()
                while Student.query.filter_by(secret_key=sk).first():
                    sk = gen_key()
                s.secret_key = sk; db.session.commit()
                flash(f'New key for {s.full_name}: {sk}', 'success')
    students = Student.query.order_by(Student.form, Student.full_name).all()
    return render_template('admin_students.html', students=students)

@app.route('/stmarkadmin/teachers', methods=['GET', 'POST'])
@admin_required
def admin_teachers():
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            sk = gen_key()
            while Teacher.query.filter_by(secret_key=sk).first():
                sk = gen_key()
            tid = f"TCH{Teacher.query.count()+1:04d}"
            t = Teacher(
                teacher_id=tid,
                full_name=request.form['full_name'],
                email=request.form.get('email'),
                subject=request.form['subject'],
                department=request.form.get('department'),
                secret_key=sk
            )
            db.session.add(t)
            db.session.commit()
            flash(f'Teacher added. Secret Key: {sk}', 'success')
        elif action == 'delete':
            t = Teacher.query.get(int(request.form['id']))
            if t: db.session.delete(t); db.session.commit()
        elif action == 'regen_key':
            t = Teacher.query.get(int(request.form['id']))
            if t:
                sk = gen_key()
                t.secret_key = sk; db.session.commit()
                flash(f'New key for {t.full_name}: {sk}', 'success')
    teachers = Teacher.query.all()
    return render_template('admin_teachers.html', teachers=teachers)

@app.route('/stmarkadmin/staff', methods=['GET', 'POST'])
@admin_required
def admin_staff():
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            stid = f"STF{Staff.query.count()+1:04d}"
            photo_path = None
            if 'photo' in request.files:
                photo_path = save_file(request.files['photo'], 'staff')
            s = Staff(
                staff_id=stid,
                full_name=request.form['full_name'],
                role=request.form['role'],
                department=request.form.get('department'),
                phone=request.form.get('phone'),
                email=request.form.get('email'),
                photo=photo_path or 'default_staff.png'
            )
            db.session.add(s); db.session.commit()
            flash('Staff member added.', 'success')
        elif action == 'delete':
            s = Staff.query.get(int(request.form['id']))
            if s: db.session.delete(s); db.session.commit()
    staff = Staff.query.all()
    return render_template('admin_staff.html', staff=staff)

@app.route('/stmarkadmin/gallery', methods=['GET', 'POST'])
@admin_required
def admin_gallery():
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            files = request.files.getlist('photos')
            for f in files:
                path = save_file(f, 'gallery')
                if path:
                    g = Gallery(
                        title=request.form.get('title', ''),
                        description=request.form.get('description', ''),
                        file_path=path,
                        category=request.form.get('category', 'general'),
                        page_tag=request.form.get('page_tag', 'gallery')
                    )
                    db.session.add(g)
            db.session.commit()
            flash('Photos uploaded!', 'success')
        elif action == 'delete':
            g = Gallery.query.get(int(request.form['id']))
            if g: db.session.delete(g); db.session.commit()
    photos = Gallery.query.order_by(Gallery.uploaded_at.desc()).all()
    return render_template('admin_gallery.html', photos=photos)

@app.route('/stmarkadmin/news', methods=['GET', 'POST'])
@admin_required
def admin_news():
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            img_path = None
            if 'image' in request.files:
                img_path = save_file(request.files['image'], 'gallery')
            n = News(
                title=request.form['title'],
                content=request.form['content'],
                category=request.form.get('category', 'general'),
                image=img_path
            )
            db.session.add(n); db.session.commit()
            flash('News article published!', 'success')
        elif action == 'delete':
            n = News.query.get(int(request.form['id']))
            if n: db.session.delete(n); db.session.commit()
        elif action == 'toggle':
            n = News.query.get(int(request.form['id']))
            if n: n.is_published = not n.is_published; db.session.commit()
    all_news = News.query.order_by(News.published_at.desc()).all()
    return render_template('admin_news.html', news=all_news)

@app.route('/stmarkadmin/subjects', methods=['GET', 'POST'])
@admin_required
def admin_subjects():
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            s = Subject(
                name=request.form['name'],
                code=request.form['code'],
                level=request.form['level'],
                stream=request.form.get('stream')
            )
            db.session.add(s); db.session.commit()
            flash('Subject added.', 'success')
        elif action == 'delete':
            s = Subject.query.get(int(request.form['id']))
            if s: db.session.delete(s); db.session.commit()
    subjects = Subject.query.all()
    return render_template('admin_subjects.html', subjects=subjects)

@app.route('/stmarkadmin/fees', methods=['GET', 'POST'])
@admin_required
def admin_fees():
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            f = Fee(
                student_id=int(request.form['student_id']),
                term=request.form['term'],
                year=int(request.form['year']),
                total_fee=float(request.form['total_fee']),
                amount_paid=float(request.form.get('amount_paid', 0)),
                remarks=request.form.get('remarks')
            )
            db.session.add(f); db.session.commit()
            flash('Fee record added.', 'success')
        elif action == 'update_payment':
            fee = Fee.query.get(int(request.form['id']))
            if fee:
                fee.amount_paid = float(request.form['amount_paid'])
                fee.payment_date = datetime.utcnow()
                db.session.commit()
                flash('Payment updated.', 'success')
    students = Student.query.order_by(Student.form, Student.full_name).all()
    fees = Fee.query.join(Student).order_by(Student.form, Student.full_name).all()
    return render_template('admin_fees.html', fees=fees, students=students)

@app.route('/stmarkadmin/collaborations', methods=['GET', 'POST'])
@admin_required
def admin_collaborations():
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            logo_path = None
            if 'logo' in request.files:
                logo_path = save_file(request.files['logo'], 'gallery')
            c = Collaboration(
                partner_name=request.form['partner_name'],
                description=request.form.get('description'),
                logo=logo_path,
                website=request.form.get('website'),
                since=request.form.get('since')
            )
            db.session.add(c); db.session.commit()
            flash('Collaboration partner added.', 'success')
        elif action == 'delete':
            c = Collaboration.query.get(int(request.form['id']))
            if c: db.session.delete(c); db.session.commit()
    collabs = Collaboration.query.all()
    return render_template('admin_collaborations.html', collabs=collabs)

@app.route('/stmarkadmin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    return redirect(url_for('home'))


# ─────────────────────────────────────────
#  CHATBOT API
# ─────────────────────────────────────────

SCHOOL_KB = """
St Mark Vocational Secondary School is located in Uganda. It offers both O-Level (S1-S4) and A-Level (S5-S6) education.
The school has vocational subjects alongside academic subjects. 
Terms: Term 1 (February-May), Term 2 (June-September), Term 3 (October-December).
Grading: D1(80+), D2(70-79), C3(65-69), C4(60-64), C5(55-59), C6(50-54), P7(45-49), P8(40-44), F9(below 40).
Fee payment: Students can check their fee status on the student portal using their secret key.
Student portal access: Students use their unique secret key provided by the school admin.
Teacher portal: Teachers use their unique secret key to access marks upload, notes, quizzes and textbooks.
Admissions: Contact the school office. New students are registered by the school admin.
The school has sports teams in football, netball, athletics and more.
E-learning resources including notes, quizzes, and textbooks are available to enrolled students.
School motto: Excellence Through Knowledge and Skill.
Contact the school office for fees structure, admissions, and general inquiries.
"""

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    user_msg = data.get('message', '').strip()
    if not user_msg:
        return jsonify({'response': 'Please type a message.'})

    msg_lower = user_msg.lower()
    response = ''

    keywords = {
        'fee': 'Fees can be checked on your student portal. Login with your secret key and navigate to the Finance tab. You can see your total fees, amount paid, balance, and payment percentage.',
        'result': 'Results are available on the student portal. Use your secret key to login and view your marks by term and year.',
        'admission': 'For admissions to St Mark Vocational Secondary School, please visit our school office or contact us directly. We accept both O-Level (S1-S4) and A-Level (S5-S6) students.',
        'subject': 'We offer a wide range of subjects including vocational and academic subjects at both O-Level and A-Level. Visit our E-Learning page to see available resources.',
        'term': 'Our school runs three terms: Term 1 (Feb-May), Term 2 (Jun-Sep), and Term 3 (Oct-Dec).',
        'grade': 'Our grading system: D1 (80+), D2 (70-79), C3 (65-69), C4 (60-64), C5 (55-59), C6 (50-54), P7 (45-49), P8 (40-44), F9 (below 40).',
        'level': 'St Mark offers O-Level (Senior 1-4) and A-Level (Senior 5-6) education with vocational training integrated.',
        'sport': 'Our school participates in football, netball, volleyball, athletics, and more. Check our Sports page for latest news!',
        'teacher': 'Teachers can access their portal using their unique secret key provided by the school administration.',
        'elearning': 'Our E-Learning platform has notes, quizzes, textbooks, and videos uploaded by teachers. Students can access resources relevant to their level and form.',
        'innovation': 'St Mark students participate in innovation fairs and vocational projects. See our Innovations page for highlights.',
        'contact': 'Please visit the school office for direct inquiries, or use the contact details on our About page.',
        'hello': 'Hello! Welcome to St Mark Vocational Secondary School. How can I help you today?',
        'hi': 'Hi there! I\'m the St Mark School Assistant. Ask me anything about our school!',
        'motto': 'Our school motto is: "Excellence Through Knowledge and Skill".',
        'vocational': 'St Mark is a vocational secondary school — we combine academic education with practical vocational skills to prepare students for both further education and the world of work.',
    }

    for kw, resp in keywords.items():
        if kw in msg_lower:
            response = resp
            break

    if not response:
        response = "Thank you for your question! For specific information, please visit the school office or check the relevant section of our website. I can help with questions about fees, results, admissions, grades, terms, sports, e-learning, and more!"

    log = ChatLog(session_id=session.get('_id', 'anon'), message=user_msg, response=response)
    db.session.add(log); db.session.commit()
    return jsonify({'response': response})


# ─────────────────────────────────────────
#  DB INIT & SEED
# ─────────────────────────────────────────

def seed_db():
    if Subject.query.count() == 0:
        olevel = [
            ('English Language','ENG','O-Level'),('Mathematics','MTH','O-Level'),
            ('Biology','BIO','O-Level'),('Chemistry','CHE','O-Level'),
            ('Physics','PHY','O-Level'),('History','HIS','O-Level'),
            ('Geography','GEO','O-Level'),('Computer Studies','CST','O-Level'),
            ('Agriculture','AGR','O-Level'),('Commerce','COM','O-Level'),
            ('Carpentry','CAR','O-Level'),('Tailoring','TAI','O-Level'),
        ]
        alevel = [
            ('Advanced Mathematics','AMTH','A-Level'),('Physics','APHY','A-Level'),
            ('Chemistry','ACHE','A-Level'),('Biology','ABIO','A-Level'),
            ('Economics','ECO','A-Level'),('Entrepreneurship','ENT','A-Level'),
            ('ICT','ICT','A-Level'),('Technical Drawing','TDR','A-Level'),
        ]
        for name, code, level in olevel + alevel:
            db.session.add(Subject(name=name, code=code, level=level))
        db.session.commit()

    if News.query.count() == 0:
        sample_news = [
            News(title='Welcome to St Mark Vocational Secondary School!',
                 content='We are delighted to welcome all students, parents, and staff to a new academic year at St Mark Vocational Secondary School. This year promises to be filled with learning, growth, and outstanding achievements. Our dedicated team of teachers is ready to guide every student towards excellence.',
                 category='general'),
            News(title='Annual Innovation Fair 2024',
                 content='St Mark students showcased remarkable projects at the Annual Innovation Fair. From solar-powered devices to sustainable agriculture models, our students demonstrated the power of vocational education combined with creative thinking. Congratulations to all participants!',
                 category='innovations'),
            News(title='Inter-School Sports Championship',
                 content='Our school football and netball teams performed brilliantly at the Inter-School Sports Championship. The football team reached the finals, while the netball team claimed the gold medal! We are proud of every athlete who represented St Mark with dedication and sportsmanship.',
                 category='sports'),
        ]
        for n in sample_news:
            db.session.add(n)
        db.session.commit()

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        seed_db()
    app.run(debug=False, port=5000)

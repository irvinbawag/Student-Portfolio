import os
import secrets
import sqlite3
import uuid
from contextlib import contextmanager
from functools import wraps
from pathlib import Path
from urllib.parse import urlsplit

from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    send_from_directory,
    session,
    url_for,
)
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024

DATABASE_PATH = Path(
    os.environ.get("PORTFOLIO_DATABASE", Path(app.instance_path) / "portfolio.sqlite3")
)
UPLOAD_FOLDER = Path(
    os.environ.get("PORTFOLIO_UPLOAD_FOLDER", Path(app.static_folder) / "uploads")
)
ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}

DEFAULT_SETTINGS = {
    "site_name": "IRVIN LATRELL L. BAWAG",
    "nav_home": "HOME",
    "nav_about": "ABOUT ME",
    "nav_skills": "SKILLS",
    "nav_projects": "PROJECTS",
    "nav_contact": "CONTACT",
    "nav_login": "LOGIN",
    "footer_text": "© 2026 Irvin Latrell L. Bawag",
    "hero_title": "WELCOME TO MY PAGE!",
    "full_name": "IRVIN LATRELL L. BAWAG",
    "intro_text": "I am Irvin Latrell L. Bawag, a 3rd Year Information Technology student and future software developer passionate about technology, programming, and innovation.",
    "home_about_label": "About Me",
    "profile_image": "images/profile.jpg",
    "stat_one_value": "3+",
    "stat_one_label": "Projects",
    "stat_two_value": "7+",
    "stat_two_label": "Python Topics",
    "stat_three_value": "100%",
    "stat_three_label": "Dedication",
    "about_page_title": "ABOUT ME",
    "background_title": "Personal Background",
    "background_text": "I am a Bachelor of Science in Information Technology student with a strong interest in programming, web design, and software development. I enjoy exploring new technologies, learning programming languages, and improving my technical skills. I consider myself adaptable, responsible, and motivated to learn new things. I also value teamwork, communication, and problem-solving, which help me grow both personally and academically.",
    "education_title": "Educational Background",
    "education_entries": "FEU Cavite | Bachelor of Science in Information Technology | 2024 - Present\nFEU Cavite | Junior High School - Senior High School | 2018 - 2024\nFather Michael Donoher Memorial School | Elementary | 2013 - 2018",
    "goals_title": "Goals",
    "goals_text": "My goal is to become a skilled and knowledgeable software developer who can create useful, innovative, and user-friendly technology solutions. I aim to continuously improve my programming and technical skills, gain hands-on experience through real-world projects, and build a strong portfolio. In the future, I hope to work with other professionals, contribute to meaningful projects, and develop applications that can make people's lives easier.",
    "skills_page_title": "TECHNICAL SKILLS",
    "programming_title": "Programming Skills",
    "programming_skills": "Python | 85\nHTML | 80\nCSS | 75",
    "applied_skills_title": "Skills Applied in Projects",
    "applied_skills": "Python | Used in the Student Information Management System, Mobile Grade Calculator, and Student Registration App to implement application logic, data processing, and system functionalities.\nHTML & CSS | Used in developing this Portfolio Website to create responsive layouts, user interfaces, and visual styling.\nFlask | Used as the backend framework for this Portfolio Website to handle routing between pages and website functionality.\nVisual Studio Code | Used as the primary development environment for creating, editing, and testing all projects included in this portfolio.\nReact Native & Expo | Used in the Student Registration App to create a mobile application with form validation, state management, text inputs, and interactive user functionality.",
    "contact_page_title": "CONTACT ME",
    "contact_email_label": "Email",
    "contact_email": "bawagirvin@gmail.com",
    "contact_phone_label": "Phone",
    "contact_phone": "+63 916 457 8011",
    "contact_location_label": "Location",
    "contact_location": "Silang, Cavite, Philippines",
    "contact_github_label": "GitHub",
    "contact_github": "https://github.com/irvinbawag",
    "message_form_title": "Send Me a Message",
}

SETTINGS_SECTIONS = {
    "site": (
        "site_name", "nav_home", "nav_about", "nav_skills", "nav_projects",
        "nav_contact", "nav_login", "footer_text",
    ),
    "home": (
        "hero_title", "full_name", "intro_text", "home_about_label", "stat_one_value", "stat_one_label",
        "stat_two_value", "stat_two_label", "stat_three_value", "stat_three_label",
    ),
    "about": (
        "about_page_title", "background_title", "background_text", "education_title",
        "education_entries", "goals_title", "goals_text",
    ),
    "skills": (
        "skills_page_title", "programming_title", "programming_skills",
        "applied_skills_title", "applied_skills",
    ),
    "contact": (
        "contact_page_title", "contact_email_label", "contact_email", "contact_phone_label",
        "contact_phone", "contact_location_label", "contact_location", "contact_github_label",
        "contact_github", "message_form_title",
    ),
}

DEFAULT_PROJECTS = (
    (
        "Student Information Management System",
        "A desktop-based application developed using Python that helps manage student records efficiently. The system allows users to add, update, search, and delete student information while maintaining organized data storage.",
        "Python, MySQL, VS Code",
        "",
        "images/sims.png",
    ),
    (
        "Mobile Grade Calculator",
        "A mobile application developed using React Native that calculates student grades based on user-inputted scores. The application computes averages, determines grade equivalents, and displays academic performance results through an intuitive user interface.",
        "React Native, TypeScript, Expo, VS Code",
        "https://github.com/irvinbawag/mobile-grade-calculator",
        "images/grade-calculator.png",
    ),
    (
        "Product Ordering Application",
        "A mobile application that allows users to browse and order products through an interactive user interface. The application enables users to select products, manage orders, calculate purchase totals, and display order information dynamically.",
        "React Native, Expo, JavaScript, VS Code",
        "",
        "images/product-ordering-app.jpg",
    ),
)


def connect_db():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


@contextmanager
def database():
    connection = connect_db()
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_db():
    os.makedirs(app.instance_path, exist_ok=True)
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
    with database() as connection:
        connection.execute(
            "CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL)"
        )
        connection.execute(
            "CREATE TABLE IF NOT EXISTS app_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)"
        )
        connection.execute(
            """CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                tools TEXT NOT NULL,
                link TEXT NOT NULL DEFAULT '',
                image TEXT NOT NULL DEFAULT '',
                sort_order INTEGER NOT NULL DEFAULT 0
            )"""
        )
        connection.executemany(
            "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)",
            DEFAULT_SETTINGS.items(),
        )
        seeded = connection.execute(
            "SELECT value FROM app_meta WHERE key = 'default_projects_seeded'"
        ).fetchone()
        if seeded is None:
            connection.executemany(
                """INSERT INTO projects (title, description, tools, link, image, sort_order)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                [(*project, index) for index, project in enumerate(DEFAULT_PROJECTS)],
            )
            connection.execute(
                "INSERT INTO app_meta (key, value) VALUES ('default_projects_seeded', '1')"
            )


initialize_db()


def get_settings():
    settings = DEFAULT_SETTINGS.copy()
    with database() as connection:
        settings.update(
            {row["key"]: row["value"] for row in connection.execute("SELECT key, value FROM settings")}
        )
    return settings


def save_settings(section, values):
    allowed_keys = SETTINGS_SECTIONS[section]
    with database() as connection:
        for key in allowed_keys:
            connection.execute(
                "INSERT INTO settings (key, value) VALUES (?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                (key, values.get(key, "").strip()),
            )


def parse_lines(value, include_percentage=False):
    result = []
    for line in value.splitlines():
        parts = line.split("|", 1)
        if len(parts) != 2 or not parts[0].strip():
            continue
        item = {"name": parts[0].strip(), "description": parts[1].strip()}
        if include_percentage:
            try:
                item["percentage"] = max(0, min(100, int(parts[1].strip())))
            except ValueError:
                item["percentage"] = 0
        result.append(item)
    return result


def valid_line_entries(value, expected_parts, percentage_index=None):
    for line in value.splitlines():
        if not line.strip():
            continue
        parts = [part.strip() for part in line.split("|", expected_parts - 1)]
        if len(parts) != expected_parts or not all(parts):
            return False
        if percentage_index is not None:
            try:
                percentage = int(parts[percentage_index])
            except ValueError:
                return False
            if not 0 <= percentage <= 100:
                return False
    return True


def get_projects():
    with database() as connection:
        return connection.execute(
            "SELECT * FROM projects ORDER BY sort_order, id"
        ).fetchall()


def render_public_page(template, **context):
    return render_template(template, settings=get_settings(), **context)


def image_url(image_path):
    if image_path.startswith("uploads/"):
        return url_for("uploaded_image", filename=image_path[len("uploads/"):])
    return url_for("static", filename=image_path)


app.jinja_env.globals["image_url"] = image_url


def admin_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if not session.get("is_admin"):
            return redirect(url_for("admin"))
        return view(*args, **kwargs)

    return wrapped_view


def valid_image_signature(file_storage, extension):
    header = file_storage.stream.read(12)
    file_storage.stream.seek(0)
    if extension in {".jpg", ".jpeg"}:
        return header.startswith(b"\xff\xd8\xff")
    if extension == ".png":
        return header.startswith(b"\x89PNG\r\n\x1a\n")
    if extension == ".gif":
        return header.startswith((b"GIF87a", b"GIF89a"))
    if extension == ".webp":
        return header[:4] == b"RIFF" and header[8:12] == b"WEBP"
    return False


def save_image(file_storage):
    if not file_storage or not file_storage.filename:
        return None
    extension = Path(secure_filename(file_storage.filename)).suffix.lower()
    if extension not in ALLOWED_IMAGE_EXTENSIONS or not valid_image_signature(file_storage, extension):
        raise ValueError("Choose a valid JPG, PNG, GIF, or WEBP image.")
    filename = f"{uuid.uuid4().hex}{extension}"
    file_storage.save(UPLOAD_FOLDER / filename)
    return f"uploads/{filename}"


def remove_uploaded_image(image_path):
    if not image_path.startswith("uploads/"):
        return
    filename = Path(image_path).name
    path = (UPLOAD_FOLDER / filename).resolve()
    if path.parent == UPLOAD_FOLDER.resolve() and path.is_file():
        path.unlink()


@app.route("/")
def home():
    return render_public_page("home.html")


@app.route("/uploads/<path:filename>")
def uploaded_image(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)


@app.route("/admin")
def admin():
    return render_template("admin-login.html")


@app.route("/dashboard")
@admin_required
def dashboard():
    settings = get_settings()
    education = []
    for line in settings["education_entries"].splitlines():
        parts = [part.strip() for part in line.split("|", 2)]
        if len(parts) == 3 and any(parts):
            education.append(parts)
    return render_template(
        "dashboard.html",
        settings=settings,
        projects=get_projects(),
        education=education,
        programming_skills=parse_lines(settings["programming_skills"], include_percentage=True),
        applied_skills=parse_lines(settings["applied_skills"]),
    )


@app.route("/login", methods=["POST"])
def login():
    username = os.environ.get("ADMIN_USERNAME", "admin")
    password = os.environ.get("ADMIN_PASSWORD", "admin123")
    if request.form.get("username") == username and request.form.get("password") == password:
        session.clear()
        session["is_admin"] = True
        return redirect(url_for("dashboard"))
    flash("Invalid username or password.")
    return redirect(url_for("admin"))


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/admin/settings/<section>", methods=["POST"])
@admin_required
def update_settings(section):
    if section not in SETTINGS_SECTIONS:
        return "Unknown settings section", 404
    if section == "about" and not valid_line_entries(
        request.form.get("education_entries", ""), 3
    ):
        flash("Enter each education item as: School | Program or level | Years.", "error")
        return redirect(url_for("dashboard") + "#about")
    if section == "skills":
        if not valid_line_entries(
            request.form.get("programming_skills", ""), 2, percentage_index=1
        ):
            flash("Enter each proficiency as: Skill name | Percentage from 0 to 100.", "error")
            return redirect(url_for("dashboard") + "#skills")
        if not valid_line_entries(request.form.get("applied_skills", ""), 2):
            flash("Enter each applied skill as: Skill name | Description.", "error")
            return redirect(url_for("dashboard") + "#skills")
    if section == "contact" and not valid_project_link(
        request.form.get("contact_github", "").strip()
    ):
        flash("Enter a valid HTTP(S) GitHub profile URL.", "error")
        return redirect(url_for("dashboard") + "#contact")

    image_path = None
    if section == "home":
        try:
            image_path = save_image(request.files.get("profile_image"))
        except ValueError as error:
            flash(str(error), "error")
            return redirect(url_for("dashboard") + "#home")
    save_settings(section, request.form)
    if image_path:
        previous_image = get_settings()["profile_image"]
        remove_uploaded_image(previous_image)
        with database() as connection:
            connection.execute(
                "INSERT INTO settings (key, value) VALUES ('profile_image', ?) "
                "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                (image_path,),
            )
    flash("Changes saved.")
    return redirect(url_for("dashboard") + f"#{section}")


def valid_project_link(link):
    if not link:
        return True
    parsed = urlsplit(link)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


@app.route("/admin/projects", methods=["POST"])
@admin_required
def create_project():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    tools = request.form.get("tools", "").strip()
    link = request.form.get("link", "").strip()
    if not title or not description or not tools or not valid_project_link(link):
        flash("Enter a title, description, tools, and a valid HTTP(S) project link.", "error")
        return redirect(url_for("dashboard") + "#projects")
    try:
        image = save_image(request.files.get("image")) or ""
    except ValueError as error:
        flash(str(error), "error")
        return redirect(url_for("dashboard") + "#projects")
    with database() as connection:
        next_order = connection.execute(
            "SELECT COALESCE(MAX(sort_order), -1) + 1 FROM projects"
        ).fetchone()[0]
        connection.execute(
            """INSERT INTO projects (title, description, tools, link, image, sort_order)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (title, description, tools, link, image, next_order),
        )
    flash("Project added.")
    return redirect(url_for("dashboard") + "#projects")


@app.route("/admin/projects/<int:project_id>/update", methods=["POST"])
@admin_required
def update_project(project_id):
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    tools = request.form.get("tools", "").strip()
    link = request.form.get("link", "").strip()
    if not title or not description or not tools or not valid_project_link(link):
        flash("Enter a title, description, tools, and a valid HTTP(S) project link.", "error")
        return redirect(url_for("dashboard") + "#projects")
    with database() as connection:
        project = connection.execute(
            "SELECT image FROM projects WHERE id = ?", (project_id,)
        ).fetchone()
        if project is None:
            return "Project not found", 404
        image = project["image"]
        try:
            replacement = save_image(request.files.get("image"))
        except ValueError as error:
            flash(str(error), "error")
            return redirect(url_for("dashboard") + "#projects")
        if replacement:
            remove_uploaded_image(image)
            image = replacement
        connection.execute(
            """UPDATE projects
               SET title = ?, description = ?, tools = ?, link = ?, image = ?
               WHERE id = ?""",
            (title, description, tools, link, image, project_id),
        )
    flash("Project updated.")
    return redirect(url_for("dashboard") + "#projects")


@app.route("/admin/projects/<int:project_id>/delete", methods=["POST"])
@admin_required
def delete_project(project_id):
    with database() as connection:
        project = connection.execute(
            "SELECT image FROM projects WHERE id = ?", (project_id,)
        ).fetchone()
        if project is None:
            return "Project not found", 404
        connection.execute("DELETE FROM projects WHERE id = ?", (project_id,))
        remove_uploaded_image(project["image"])
    flash("Project deleted.")
    return redirect(url_for("dashboard") + "#projects")


@app.route("/about")
def about():
    settings = get_settings()
    education = []
    for line in settings["education_entries"].splitlines():
        parts = [part.strip() for part in line.split("|", 2)]
        if len(parts) == 3 and any(parts):
            education.append(parts)
    return render_public_page("about.html", education=education)


@app.route("/skills")
def skills():
    settings = get_settings()
    return render_public_page(
        "skills.html",
        programming_skills=parse_lines(settings["programming_skills"], include_percentage=True),
        applied_skills=parse_lines(settings["applied_skills"]),
    )


@app.route("/projects")
def projects():
    return render_public_page("projects.html", projects=get_projects())


@app.route("/contact")
def contact():
    return render_public_page("contact.html")


if __name__ == "__main__":
    app.run(debug=True)

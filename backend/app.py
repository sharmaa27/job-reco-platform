from flask import Flask, jsonify, request
from flask_cors import CORS

from models import init_db, SessionLocal, User, Job, Application

from flask_bcrypt import Bcrypt
from flask_jwt_extended import (
    JWTManager, create_access_token, jwt_required, get_jwt_identity
)

app = Flask(__name__)
CORS(app)

app.config["JWT_SECRET_KEY"] = "super-secret-key-change-this" 
app.config["JWT_IDENTITY_CLAIM"] = "sub"
bcrypt = Bcrypt(app)
jwt = JWTManager(app)

init_db()

@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({"status": "ok", "message": "Flask backend is running!"})

@app.route("/api/seed-jobs", methods=["GET","POST"])
def seed_jobs():
    session = SessionLocal()

    # Clear old jobs (optional)
    session.query(Job).delete()

    job1 = Job(
        title="Backend Developer (Python/Flask)",
        company="TechCorp",
        location="Bangalore",
        experience_level="fresher",
        skills_required="python, flask, rest api, sql",
        description="Work on building backend APIs using Flask."
    )
    job2 = Job(
        title="Full Stack Developer (React + Node)",
        company="Webify",
        location="Gurgaon",
        experience_level="junior",
        skills_required="react, javascript, html, css, api",
        description="Build modern web applications using React."
    )
    job3 = Job(
        title="Data Analyst",
        company="DataMinds",
        location="Remote",
        experience_level="fresher",
        skills_required="sql, excel, python, powerbi",
        description="Analyze data and build dashboards."
    )

    session.add_all([job1, job2, job3])
    session.commit()
    session.close()

    return jsonify({"message": "Dummy jobs added!"})

@app.route("/api/add-user", methods=["POST"])
def add_user():
    session = SessionLocal()
    data = request.get_json()

    user = User(
        name=data.get("name"),
        email=data.get("email"),
        skills=data.get("skills"),
        experience_level=data.get("experience_level"),
        preferred_location=data.get("preferred_location"),
        preferred_role=data.get("preferred_role"),
    )
    
    session.add(user)
    session.commit()
    user_id = user.id
    session.close()

    return jsonify({"message": "User added", "user_id": user_id})


@app.route("/api/jobs", methods=["GET"])
def get_jobs():
    session = SessionLocal()
    jobs = session.query(Job).all()
    result = []
    for job in jobs:
        result.append({
            "id": job.id,
            "title": job.title,
            "company": job.company,
            "location": job.location,
            "experience_level": job.experience_level,
            "skills_required": job.skills_required,
            "description": job.description
        })
    session.close()
    return jsonify(result)

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

@app.route("/api/recommendations/<int:user_id>", methods=["GET"])
@jwt_required(optional = False)
def recommend_jobs(user_id):
    current_user_id = get_jwt_identity()
    if int(current_user_id) != user_id:
        return jsonify({"error": "Unauthorized"}), 403

    session = SessionLocal()

    # Fetch user
    user = session.query(User).filter(User.id == user_id).first()
    if not user:
        session.close()
        return jsonify({"error": "User not found"}), 404

    user_skills = user.skills.lower() if user.skills else ""

    # Fetch all jobs
    jobs = session.query(Job).all()
    job_descriptions = [job.skills_required.lower() for job in jobs]

    # TF-IDF Vectorization
    documents = [user_skills] + job_descriptions  # user first
    vectorizer = TfidfVectorizer()
    vector_matrix = vectorizer.fit_transform(documents)

    # Compute similarity
    user_vec = vector_matrix[0:1]
    job_vecs = vector_matrix[1:]
    similarities = cosine_similarity(user_vec, job_vecs)[0]

    # Create results with scores
    recommended = []
    for i, score in enumerate(similarities):
        recommended.append({
            "id": jobs[i].id,
            "title": jobs[i].title,
            "company": jobs[i].company,
            "location": jobs[i].location,
            "experience_level": jobs[i].experience_level,
            "match_score": round(float(score) * 100, 2)
        })

    # Sort by highest score
    recommended.sort(key=lambda x: x["match_score"], reverse=True)

    session.close()
    return jsonify(recommended)

@app.route("/api/auth/register", methods=["POST"])
def register():
    data = request.get_json()
    name = data.get("name")
    email = data.get("email")
    password = data.get("password")
    skills = data.get("skills", "")
    experience_level = data.get("experience_level", "")
    preferred_location = data.get("preferred_location", "")
    preferred_role = data.get("preferred_role", "")

    if not email or not password:
        return jsonify({"error": "Email and password required"}), 400

    session = SessionLocal()

    # check if user exists
    existing = session.query(User).filter(User.email == email).first()
    if existing:
        session.close()
        return jsonify({"error": "Email already registered"}), 400

    password_hash = bcrypt.generate_password_hash(password).decode("utf-8")

    user = User(
        name=name,
        email=email,
        password_hash=password_hash,
        skills=skills,
        experience_level=experience_level,
        preferred_location=preferred_location,
        preferred_role=preferred_role,
    )

    session.add(user)
    session.commit()

    access_token = create_access_token(identity=str(user.id))

    user_id = user.id
    session.close()

    return jsonify({
        "message": "User registered successfully",
        "access_token": access_token,
        "user_id": user_id
    })

@app.route("/api/auth/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    session = SessionLocal()
    user = session.query(User).filter(User.email == email).first()

    if not user:
        session.close()
        return jsonify({"error": "Invalid email or password"}), 401

    if not bcrypt.check_password_hash(user.password_hash, password):
        session.close()
        return jsonify({"error": "Invalid email or password"}), 401

    access_token = create_access_token(identity=str(user.id))

    response = {
        "message": "Login successful",
        "access_token": access_token,
        "user_id": user.id,
        "name": user.name
    }

    session.close()
    return jsonify(response)

@app.route("/api/apply", methods=["POST"])
@jwt_required()
def apply_job():
    data = request.get_json()
    user_id = get_jwt_identity()
    job_id = data.get("job_id")

    if not job_id:
        return jsonify({"error": "Job ID required"}), 400

    session = SessionLocal()

    # Check if already applied
    exists = session.query(Application).filter(
        Application.user_id == user_id,
        Application.job_id == job_id
    ).first()

    if exists:
        session.close()
        return jsonify({"message": "Already applied"}), 200

    new_app = Application(
        user_id=user_id,
        job_id=job_id
    )

    session.add(new_app)
    session.commit()
    session.close()

    return jsonify({"message": "Application submitted"}), 201

# -------------------- PROFILE ROUTES ---------------------

# Get profile of ANY user by ID
@app.route("/api/profile/<int:user_id>", methods=["GET"])
@jwt_required()
def get_profile_by_id(user_id):
    session = SessionLocal()
    user = session.query(User).filter(User.id == user_id).first()
    session.close()

    if not user:
        return jsonify({"error": "User not found"}), 404

    return jsonify({
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "skills": user.skills,
        "experience_level": user.experience_level,
        "preferred_location": user.preferred_location,
        "preferred_role": user.preferred_role
    })


# Update logged-in user's profile
@app.route("/api/profile/<int:user_id>", methods=["PUT"])
@jwt_required()
def update_profile(user_id):
    current_user_id = int(get_jwt_identity())

    if current_user_id != user_id:
        return jsonify({"error": "Unauthorized"}), 403

    data = request.get_json()
    session = SessionLocal()
    user = session.query(User).filter(User.id == user_id).first()

    if not user:
        session.close()
        return jsonify({"error": "User not found"}), 404

    user.skills = data.get("skills", user.skills)
    user.experience_level = data.get("experience_level", user.experience_level)
    user.preferred_location = data.get("preferred_location", user.preferred_location)
    user.preferred_role = data.get("preferred_role", user.preferred_role)

    session.commit()
    session.close()

    return jsonify({"message": "Profile updated successfully"})


# Get CURRENT LOGGED-IN USER PROFILE
@app.route("/api/profile", methods=["GET"])
@jwt_required()
def get_my_profile():
    user_id = int(get_jwt_identity())

    session = SessionLocal()
    user = session.query(User).filter(User.id == user_id).first()
    session.close()

    if not user:
        return jsonify({"error": "User not found"}), 404

    return jsonify({
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "skills": user.skills,
        "experience_level": user.experience_level,
        "preferred_location": user.preferred_location,
        "preferred_role": user.preferred_role
    })
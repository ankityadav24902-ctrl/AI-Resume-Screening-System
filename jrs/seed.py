from __future__ import annotations

from jrs import db
from jrs.models import Application, Job, SavedJob, User

JOBS = [
    ("Junior Python Developer", "Nimbus Soft", "Bhopal", "Software Development", "Full-time", "Entry", 0, 2, 300000, 500000, "python, sql, git, flask", "B.Tech / BCA", False,
     "Build REST APIs in Flask, write unit tests, and collaborate with senior engineers on product features."),
    ("Machine Learning Intern", "VisionAI Labs", "Indore", "AI/ML", "Internship", "Intern", 0, 1, 120000, 240000, "python, machine learning, pandas, numpy, scikit-learn", "B.Tech AIML", False,
     "Assist in training classical ML models, prepare datasets, and evaluate precision, recall and F1-score."),
    ("AI Engineer", "NeuralForge", "Bengaluru", "AI/ML", "Full-time", "Mid", 2, 5, 900000, 1600000, "python, machine learning, deep learning, tensorflow, nlp", "B.Tech / M.Tech", False,
     "Design recommendation and NLP pipelines, deploy models, and monitor production metrics."),
    ("Data Scientist", "InsightGrid", "Hyderabad", "Data Science", "Full-time", "Mid", 2, 6, 1000000, 1800000, "python, sql, machine learning, statistics, pandas, tableau", "B.Tech / M.Sc", False,
     "Build predictive models, present insights to stakeholders, and own experimentation."),
    ("Data Analyst", "MetricMint", "Pune", "Data Science", "Full-time", "Entry", 0, 3, 400000, 700000, "sql, excel, power bi, python, data analysis", "B.Tech / BBA", False,
     "Create dashboards, clean datasets, and answer business questions with SQL and Python."),
    ("NLP Engineer", "LinguaTech", "Remote", "AI/ML", "Full-time", "Mid", 2, 5, 1100000, 1900000, "python, nlp, transformers, pytorch, scikit-learn", "B.Tech AIML", True,
     "Work on text classification, resume parsing, and semantic similarity for matching systems."),
    ("Computer Vision Engineer", "PixelCraft", "Bengaluru", "AI/ML", "Full-time", "Mid", 2, 6, 1200000, 2000000, "python, computer vision, opencv, deep learning, pytorch", "B.Tech / M.Tech", False,
     "Develop image classification and object detection models for industrial inspection."),
    ("Backend Developer", "StackRiver", "Noida", "Software Development", "Full-time", "Entry", 0, 3, 450000, 800000, "python, flask, sql, git, docker", "B.Tech CSE", False,
     "Implement APIs, database schemas, authentication, and background jobs."),
    ("Full Stack Developer", "Orbit Apps", "Mumbai", "Web Development", "Full-time", "Mid", 1, 4, 700000, 1300000, "javascript, react, node.js, html, css, sql", "B.Tech / MCA", False,
     "Deliver end-to-end web features with React frontend and Node.js APIs."),
    ("Frontend Developer", "Glow UI", "Pune", "Web Development", "Full-time", "Entry", 0, 3, 400000, 750000, "html, css, javascript, react, ui/ux", "B.Tech / BCA", False,
     "Build accessible, responsive interfaces and collaborate with designers."),
    ("React Developer", "Nova Digital", "Remote", "Web Development", "Full-time", "Mid", 2, 5, 800000, 1400000, "react, javascript, css, git", "B.Tech", True,
     "Own complex UI modules, state management, and performance optimisation."),
    ("Java Developer", "CoreLogic Systems", "Chennai", "Software Development", "Full-time", "Entry", 0, 3, 400000, 700000, "java, sql, git, spring", "B.Tech", False,
     "Develop enterprise services using Spring Boot and relational databases."),
    ("DevOps Engineer", "CloudNest", "Hyderabad", "Cloud/DevOps", "Full-time", "Mid", 2, 6, 900000, 1600000, "linux, docker, kubernetes, aws, git, devops", "B.Tech", False,
     "Automate CI/CD, manage Kubernetes clusters, and improve deployment reliability."),
    ("Cloud Engineer", "Skyline IT", "Bengaluru", "Cloud/DevOps", "Full-time", "Entry", 0, 3, 500000, 900000, "aws, linux, python, docker, cloud computing", "B.Tech", False,
     "Provision cloud infrastructure, write IaC scripts, and support application teams."),
    ("Cybersecurity Analyst", "ShieldByte", "Delhi NCR", "Cybersecurity", "Full-time", "Entry", 0, 3, 500000, 900000, "cybersecurity, networking, linux, python", "B.Tech", False,
     "Monitor alerts, perform vulnerability assessments, and document security incidents."),
    ("QA Engineer", "QualityHive", "Indore", "Software Development", "Full-time", "Entry", 0, 3, 350000, 600000, "java, sql, git, communication", "B.Tech", False,
     "Write test cases, automate regression suites, and report defects."),
    ("Business Analyst", "Northstar Consulting", "Mumbai", "Business Analyst", "Full-time", "Entry", 0, 4, 450000, 850000, "excel, sql, communication, power bi, project management", "BBA / B.Tech", False,
     "Gather requirements, map processes, and translate business needs into stories."),
    ("Product Analyst", "Launchpad", "Bengaluru", "Data Science", "Full-time", "Mid", 1, 4, 700000, 1200000, "sql, excel, data analysis, statistics, communication", "B.Tech / BBA", False,
     "Analyse funnels, run experiments, and recommend product improvements."),
    ("HR Executive", "PeopleFirst", "Bhopal", "Human Resources", "Full-time", "Entry", 0, 3, 250000, 420000, "hr, communication, excel", "MBA / BBA", False,
     "Support recruitment, onboarding, and employee records."),
    ("Digital Marketing Executive", "ClickRise", "Indore", "Marketing", "Full-time", "Entry", 0, 3, 280000, 500000, "digital marketing, content writing, communication, excel", "Any Graduate", False,
     "Run SEO/SEM campaigns, create content calendars, and report campaign ROI."),
    ("Financial Analyst", "Ledger & Co", "Mumbai", "Finance", "Full-time", "Entry", 0, 3, 500000, 900000, "finance, excel, accounting, statistics", "B.Com / MBA", False,
     "Build financial models, analyse statements, and support budgeting."),
    ("Sales Executive", "GrowthLoop", "Delhi NCR", "Sales", "Full-time", "Entry", 0, 4, 300000, 700000, "sales, communication, excel", "Any Graduate", False,
     "Generate leads, manage CRM pipeline, and close enterprise deals."),
    ("Customer Success Associate", "HelpDesk Pro", "Remote", "Customer Support", "Full-time", "Entry", 0, 2, 280000, 450000, "customer support, communication, excel", "Any Graduate", True,
     "Handle tickets, onboard customers, and maintain satisfaction scores."),
    ("Android Developer", "Mobiforge", "Pune", "Software Development", "Full-time", "Entry", 0, 3, 450000, 800000, "android, java, git, sql", "B.Tech", False,
     "Ship Android features, fix crashes, and improve app performance."),
    ("Flutter Developer", "CrossApp Studio", "Remote", "Software Development", "Full-time", "Mid", 1, 4, 600000, 1100000, "flutter, git, ui/ux", "B.Tech", True,
     "Build cross-platform mobile apps with clean architecture."),
    ("UI/UX Designer", "Form & Function", "Bengaluru", "Design", "Full-time", "Entry", 0, 3, 400000, 800000, "ui/ux, figma, communication", "Any Graduate", False,
     "Create wireframes, prototypes, and usability tests for web and mobile."),
    ("PHP Developer", "WebCraft", "Ahmedabad", "Web Development", "Full-time", "Entry", 0, 3, 300000, 550000, "php, mysql, html, css, javascript", "BCA / B.Tech", False,
     "Maintain Laravel applications and custom CMS modules."),
    ("RPA Developer", "AutomateNow", "Hyderabad", "Software Development", "Full-time", "Entry", 0, 3, 450000, 800000, "python, sql, project management", "B.Tech", False,
     "Automate business workflows and monitor bots in production."),
    ("Big Data Engineer", "Lakehouse Tech", "Bengaluru", "Data Science", "Full-time", "Mid", 2, 6, 1200000, 2000000, "python, sql, big data, aws, spark", "B.Tech", False,
     "Build data pipelines on Spark and cloud data lakes."),
    ("MLOps Engineer", "ModelOps", "Hyderabad", "AI/ML", "Full-time", "Mid", 2, 6, 1300000, 2200000, "python, docker, kubernetes, aws, machine learning, devops", "B.Tech / M.Tech", False,
     "Productionise ML models, tracking, and automated retraining."),
    ("Research Intern - AIML", "NIIST Research Cell", "Bhopal", "AI/ML", "Internship", "Intern", 0, 1, 0, 120000, "python, machine learning, nlp, scikit-learn", "B.Tech AIML", False,
     "Prototype academic recommendation systems using TF-IDF and cosine similarity."),
    ("Graduate Engineer Trainee", "Tata Projects", "Jamshedpur", "Core Engineering", "Full-time", "Intern", 0, 1, 350000, 500000, "communication, excel, project management", "B.Tech", False,
     "Rotate across departments and support plant operations."),
    ("Electrical Engineer", "PowerGrid Solutions", "Bhopal", "Electrical", "Full-time", "Entry", 0, 3, 350000, 600000, "plc, matlab, communication", "B.Tech EE", False,
     "Assist in panel design, testing, and site commissioning."),
    ("Mechanical Design Engineer", "MechCraft", "Pune", "Mechanical", "Full-time", "Entry", 0, 3, 350000, 650000, "auto cad, solidworks, communication", "B.Tech ME", False,
     "Create 3D models, drawings, and BOMs for manufacturing."),
    ("Network Engineer", "NetLink", "Indore", "Cybersecurity", "Full-time", "Entry", 0, 3, 350000, 600000, "networking, linux, cybersecurity", "B.Tech", False,
     "Configure routers/switches and monitor network health."),
    ("Content Writer", "StoryForge", "Remote", "Marketing", "Part-time", "Entry", 0, 3, 200000, 400000, "content writing, communication, digital marketing", "Any Graduate", True,
     "Write blogs, website copy, and social posts for B2B brands."),
    ("SEO Specialist", "RankUp", "Delhi NCR", "Marketing", "Full-time", "Mid", 1, 4, 400000, 800000, "digital marketing, content writing, excel", "Any Graduate", False,
     "Own keyword research, on-page SEO, and technical audits."),
    ("Accountant", "Balanced Books", "Bhopal", "Finance", "Full-time", "Entry", 0, 4, 250000, 450000, "accounting, excel, tally, gst", "B.Com", False,
     "Maintain ledgers, GST filings, and monthly closes."),
    ("Operations Executive", "SwiftLogistics", "Indore", "Operations", "Full-time", "Entry", 0, 3, 280000, 450000, "excel, communication, project management", "Any Graduate", False,
     "Coordinate shipments, vendors, and daily operations reports."),
    ("Technical Recruiter", "HireBridge", "Pune", "Human Resources", "Full-time", "Entry", 0, 3, 350000, 650000, "hr, communication, excel", "MBA / Any Graduate", False,
     "Source engineering talent, screen resumes, and coordinate interviews."),
    ("Python Data Engineer", "PipeLine AI", "Chennai", "Data Science", "Full-time", "Mid", 2, 5, 900000, 1500000, "python, sql, aws, pandas, docker", "B.Tech", False,
     "Build ETL jobs, data quality checks, and warehouse models."),
    ("Chatbot Developer", "ConverseAI", "Remote", "AI/ML", "Full-time", "Entry", 0, 3, 500000, 900000, "python, nlp, javascript, flask", "B.Tech", True,
     "Design intent models and integrate chatbots with APIs."),
    ("Recommendation System Engineer", "MatchMint", "Bengaluru", "AI/ML", "Full-time", "Mid", 1, 4, 1000000, 1800000, "python, machine learning, nlp, scikit-learn, sql", "B.Tech AIML", False,
     "Improve job and product ranking using TF-IDF, embeddings, and hybrid models."),
    ("Tableau Developer", "VizWorks", "Hyderabad", "Data Science", "Full-time", "Entry", 0, 3, 500000, 850000, "tableau, sql, excel, data analysis", "B.Tech / BBA", False,
     "Design executive dashboards and semantic data models."),
    ("Power BI Developer", "ReportLab", "Noida", "Data Science", "Full-time", "Entry", 0, 3, 500000, 850000, "power bi, sql, excel, data analysis", "Any Graduate", False,
     "Transform business data into interactive Power BI reports."),
    ("IIT Internship - AI", "CampusNext", "Remote", "AI/ML", "Internship", "Intern", 0, 1, 0, 180000, "python, machine learning, deep learning, nlp", "B.Tech", True,
     "Research paper implementation and demo of academic ML prototypes."),
    ("Wordpress Developer", "SiteSmith", "Jaipur", "Web Development", "Full-time", "Entry", 0, 3, 250000, 450000, "php, html, css, javascript", "Any Graduate", False,
     "Customise WordPress themes and plugins for clients."),
    ("SAP Trainee", "EnterpriseOne", "Gurgaon", "Operations", "Full-time", "Intern", 0, 2, 350000, 550000, "excel, communication, project management", "B.Tech / MBA", False,
     "Support SAP module configuration and user training."),
    ("Game Developer Intern", "PixelPlay", "Pune", "Software Development", "Internship", "Intern", 0, 1, 100000, 240000, "c++, git, ui/ux", "B.Tech", False,
     "Prototype gameplay features and debug Unity/Unreal scenes."),
    ("IoT Engineer", "SenseGrid", "Bengaluru", "Core Engineering", "Full-time", "Mid", 1, 4, 600000, 1100000, "python, c, networking, linux", "B.Tech ECE", False,
     "Build firmware and cloud dashboards for sensor devices."),
    ("Technical Writer", "Docsly", "Remote", "Marketing", "Full-time", "Entry", 0, 4, 400000, 800000, "content writing, communication, git", "Any Graduate", True,
     "Write API docs, tutorials, and release notes."),
    ("IT Support Engineer", "DeskCare", "Bhopal", "IT Support", "Full-time", "Entry", 0, 3, 250000, 400000, "networking, linux, communication, customer support", "BCA / B.Tech", False,
     "Resolve hardware/software tickets and maintain office IT."),
    ("Blockchain Intern", "LedgerLabs", "Remote", "Software Development", "Internship", "Intern", 0, 1, 120000, 240000, "javascript, python, git", "B.Tech", True,
     "Explore smart contracts and decentralised app prototypes."),
    ("Statistician", "Survey Insights", "Delhi NCR", "Data Science", "Full-time", "Mid", 1, 5, 600000, 1100000, "statistics, r, python, excel", "M.Sc Statistics", False,
     "Design surveys, run hypothesis tests, and publish findings."),
    ("Campus Ambassador", "SkillSpark", "Bhopal", "Marketing", "Internship", "Intern", 0, 1, 0, 120000, "communication, digital marketing", "Any Graduate", False,
     "Promote learning programs on campus and collect student feedback."),
    ("SQL Developer", "DataKeep", "Chennai", "Software Development", "Full-time", "Entry", 0, 3, 400000, 700000, "sql, python, excel", "B.Tech", False,
     "Write stored procedures, tune queries, and maintain ETL jobs."),
    ("Django Developer", "PyWeb Studio", "Remote", "Web Development", "Full-time", "Mid", 1, 4, 700000, 1200000, "python, django, sql, html, css, javascript", "B.Tech", True,
     "Build Django applications with REST APIs and admin dashboards."),
    ("FastAPI Engineer", "AsyncStack", "Bengaluru", "Software Development", "Full-time", "Mid", 2, 5, 1000000, 1700000, "python, fastapi, docker, sql, git", "B.Tech", False,
     "Design high-performance APIs and async services."),
    ("Prompt Engineer Intern", "GenAI Hub", "Remote", "AI/ML", "Internship", "Intern", 0, 1, 180000, 360000, "python, nlp, communication", "B.Tech AIML", True,
     "Evaluate LLM prompts, RAG pipelines, and evaluation datasets."),
    ("Sustainability Analyst", "GreenMetric", "Pune", "Business Analyst", "Full-time", "Entry", 0, 3, 450000, 750000, "excel, data analysis, communication", "Any Graduate", False,
     "Track ESG metrics and produce sustainability reports."),
]


def seed_if_empty() -> None:
    if User.query.filter_by(email="demo@joblens.ai").first() is None:
        demo = User(
            name="Ankit Kumar Yadav",
            email="demo@joblens.ai",
            education="B.Tech AIML",
            skills="python, machine learning, nlp, sql, pandas, scikit-learn, flask, git",
            experience_years=0,
            preferred_category="AI/ML",
            preferred_location="Bhopal",
            employment_type="Full-time",
            expected_salary=500000,
            resume_text=(
                "B.Tech Artificial Intelligence and Machine Learning student. "
                "Projects: TF-IDF job recommender, resume parser, skill gap analysis. "
                "Skills: Python, Flask, scikit-learn, NLP, SQL, Pandas, Git."
            ),
        )
        demo.set_password("Demo@123")
        db.session.add(demo)

    if User.query.filter_by(email="riya@joblens.ai").first() is None:
        riya = User(
            name="Riya Sharma",
            email="riya@joblens.ai",
            education="B.Tech CSE",
            skills="javascript, react, html, css, node.js, git, sql",
            experience_years=1,
            preferred_category="Web Development",
            preferred_location="Pune",
            employment_type="Full-time",
            expected_salary=700000,
            resume_text="Frontend developer with React, JavaScript, HTML, CSS and REST APIs.",
        )
        riya.set_password("Demo@123")
        db.session.add(riya)

    if User.query.filter_by(email="admin@joblens.ai").first() is None:
        admin = User(
            name="Admin",
            email="admin@joblens.ai",
            is_admin=True,
            education="Faculty",
            skills="project management, communication",
        )
        admin.set_password("Admin@123")
        db.session.add(admin)

    if Job.query.count() == 0:
        for row in JOBS:
            db.session.add(
                Job(
                    title=row[0],
                    company=row[1],
                    location=row[2],
                    category=row[3],
                    employment_type=row[4],
                    experience_level=row[5],
                    min_experience=row[6],
                    max_experience=row[7],
                    salary_min=row[8],
                    salary_max=row[9],
                    skills=row[10],
                    qualifications=row[11],
                    remote=row[12],
                    description=row[13],
                )
            )
    db.session.commit()

    demo = User.query.filter_by(email="demo@joblens.ai").first()
    riya = User.query.filter_by(email="riya@joblens.ai").first()
    if demo and riya and SavedJob.query.count() == 0:
        ml_jobs = Job.query.filter(Job.category == "AI/ML").limit(3).all()
        web_jobs = Job.query.filter(Job.category == "Web Development").limit(3).all()
        for job in ml_jobs:
            db.session.add(SavedJob(user_id=demo.id, job_id=job.id))
        for job in web_jobs:
            db.session.add(SavedJob(user_id=riya.id, job_id=job.id))
            db.session.add(Application(user_id=riya.id, job_id=job.id, status="Applied"))
        db.session.commit()

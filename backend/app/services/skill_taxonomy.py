SKILL_CATALOG = [
    {"name": "Python", "category": "Programming", "aliases": ["python", "python3", "py"]},
    {"name": "JavaScript", "category": "Programming", "aliases": ["javascript", "js", "es6", "ecmascript"]},
    {"name": "TypeScript", "category": "Programming", "aliases": ["typescript", "ts"]},
    {"name": "Java", "category": "Programming", "aliases": ["java", "core java", "jdk"]},
    {"name": "C++", "category": "Programming", "aliases": ["c++", "cpp"]},
    {"name": "Go", "category": "Programming", "aliases": ["golang", "go language"]},
    {"name": "SQL", "category": "Database", "aliases": ["sql", "mysql", "postgresql", "postgres", "sqlite"]},
    {"name": "React", "category": "Frontend", "aliases": ["react", "reactjs", "react.js", "react 18"]},
    {"name": "Next.js", "category": "Frontend", "aliases": ["next.js", "nextjs", "next"]},
    {"name": "HTML5", "category": "Frontend", "aliases": ["html", "html5"]},
    {"name": "CSS3", "category": "Frontend", "aliases": ["css", "css3", "scss", "sass"]},
    {"name": "Tailwind CSS", "category": "Frontend", "aliases": ["tailwind", "tailwindcss", "tailwind css"]},
    {"name": "Redux", "category": "Frontend", "aliases": ["redux", "redux toolkit"]},
    {"name": "Figma", "category": "Design", "aliases": ["figma", "ui prototyping"]},
    {"name": "UI/UX Design", "category": "Design", "aliases": ["ui/ux", "ui ux", "user experience", "user interface"]},
    {"name": "Node.js", "category": "Backend", "aliases": ["node", "nodejs", "node.js"]},
    {"name": "Express.js", "category": "Backend", "aliases": ["express", "expressjs", "express.js"]},
    {"name": "FastAPI", "category": "Backend", "aliases": ["fastapi", "fast api"]},
    {"name": "REST APIs", "category": "Backend", "aliases": ["rest api", "rest apis", "restful", "rest"]},
    {"name": "GraphQL", "category": "Backend", "aliases": ["graphql", "apollo"]},
    {"name": "MongoDB", "category": "Database", "aliases": ["mongodb", "mongo", "mongoose"]},
    {"name": "Redis", "category": "Database", "aliases": ["redis", "caching"]},
    {"name": "Microservices", "category": "Backend", "aliases": ["microservices", "distributed systems", "system design"]},
    {"name": "Machine Learning", "category": "AI & ML", "aliases": ["machine learning", "ml", "supervised learning"]},
    {"name": "Deep Learning", "category": "AI & ML", "aliases": ["deep learning", "dl", "neural networks", "cnn", "rnn"]},
    {"name": "Scikit-learn", "category": "AI & ML", "aliases": ["scikit-learn", "sklearn", "scikit learn"]},
    {"name": "TensorFlow", "category": "AI & ML", "aliases": ["tensorflow", "tf", "keras"]},
    {"name": "PyTorch", "category": "AI & ML", "aliases": ["pytorch", "torch"]},
    {"name": "NLP", "category": "AI & ML", "aliases": ["nlp", "natural language processing", "tf-idf", "spacy", "huggingface"]},
    {"name": "Generative AI & LLMs", "category": "AI & ML", "aliases": ["llm", "llms", "generative ai", "genai", "langchain", "rag"]},
    {"name": "Computer Vision", "category": "AI & ML", "aliases": ["computer vision", "opencv", "yolo"]},
    {"name": "Pandas", "category": "Data Science", "aliases": ["pandas", "dataframe"]},
    {"name": "NumPy", "category": "Data Science", "aliases": ["numpy", "numerical python"]},
    {"name": "Data Visualization", "category": "Data Science", "aliases": ["matplotlib", "seaborn", "plotly", "power bi", "tableau", "data visualization"]},
    {"name": "Statistics & Probability", "category": "Data Science", "aliases": ["statistics", "probability", "hypothesis testing", "linear algebra"]},
    {"name": "Data Engineering", "category": "Data Science", "aliases": ["etl", "spark", "pyspark", "airflow", "kafka", "data engineering"]},
    {"name": "MLOps", "category": "AI & ML", "aliases": ["mlops", "mlflow", "model deployment"]},
    {"name": "Docker", "category": "Cloud & DevOps", "aliases": ["docker", "containers", "containerization"]},
    {"name": "Kubernetes", "category": "Cloud & DevOps", "aliases": ["kubernetes", "k8s"]},
    {"name": "AWS", "category": "Cloud & DevOps", "aliases": ["aws", "amazon web services", "ec2", "s3"]},
    {"name": "CI/CD", "category": "Cloud & DevOps", "aliases": ["ci/cd", "cicd", "github actions", "jenkins"]},
    {"name": "Linux", "category": "Cloud & DevOps", "aliases": ["linux", "ubuntu", "bash", "shell scripting"]},
    {"name": "Git & GitHub", "category": "Tools", "aliases": ["git", "github", "version control", "gitlab"]},
    {"name": "Cybersecurity", "category": "Security", "aliases": ["cybersecurity", "network security", "owasp", "penetration testing"]},
    {"name": "Cryptography", "category": "Security", "aliases": ["cryptography", "encryption", "pki", "tls", "jwt"]},
    {"name": "React Native", "category": "Mobile", "aliases": ["react native", "expo"]},
    {"name": "Flutter", "category": "Mobile", "aliases": ["flutter", "dart"]},
    {"name": "Testing & QA", "category": "Engineering", "aliases": ["jest", "cypress", "playwright", "pytest", "selenium", "postman"]},
    {"name": "Data Structures & Algorithms", "category": "Core CS", "aliases": ["dsa", "data structures", "algorithms", "leetcode"]},
    {"name": "Operating Systems", "category": "Core CS", "aliases": ["operating systems", "os", "concurrency"]},
    {"name": "Computer Networks", "category": "Core CS", "aliases": ["computer networks", "tcp/ip", "http", "dns"]},
    {"name": "Product Management", "category": "Product", "aliases": ["product management", "agile", "scrum", "jira", "roadmapping"]},
    {"name": "Communication & Presentation", "category": "Soft Skills", "aliases": ["communication", "presentation", "leadership", "teamwork"]},
]

_ALIAS_MAP = {}
_CATEGORY_MAP = {}

for _entry in SKILL_CATALOG:
    _ALIAS_MAP[_entry["name"].lower()] = _entry["name"]
    _CATEGORY_MAP[_entry["name"]] = _entry["category"]
    for _alias in _entry["aliases"]:
        _ALIAS_MAP[_alias.lower()] = _entry["name"]

INTEREST_OPTIONS = [
    "Artificial Intelligence",
    "Machine Learning",
    "Data Science & Analytics",
    "Full-Stack Web Development",
    "Frontend & UI/UX",
    "Backend & Distributed Systems",
    "Cloud Computing & DevOps",
    "Cybersecurity & Networking",
    "Mobile App Development",
    "Product & Tech Strategy",
]


def normalize_skill_name(raw_name: str) -> str:
    if not raw_name or not isinstance(raw_name, str):
        return ""
    cleaned = raw_name.strip()
    return _ALIAS_MAP.get(cleaned.lower(), cleaned)


def get_skill_category(skill_name: str) -> str:
    norm = normalize_skill_name(skill_name)
    return _CATEGORY_MAP.get(norm, "Technical")

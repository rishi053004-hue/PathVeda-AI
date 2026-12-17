from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from .auth import hash_password
from .models import (
    Assessment,
    CareerRole,
    CareerSkill,
    LearningResource,
    Recommendation,
    Skill,
    StudentProfile,
    StudentSkill,
    User,
)
from .services.ml_engine import generate_hybrid_recommendations
from .services.serializers import serialize_profile, serialize_role
from .services.skill_taxonomy import SKILL_CATALOG, get_skill_category, normalize_skill_name

SEED_CAREER_ROLES = [
    {
        "title": "Machine Learning Engineer",
        "slug": "machine-learning-engineer",
        "domain": "Artificial Intelligence & ML",
        "tagline": "Design, train, evaluate, and deploy production machine learning models at scale.",
        "description": "Machine Learning Engineers bridge data science and software engineering by building predictive pipelines, tuning models with Scikit-learn/PyTorch, and deploying scalable inference APIs.",
        "salaryRangeINR": "8 LPA - 26 LPA",
        "salaryRangeUSD": "$95k - $175k",
        "demandLevel": "Very High",
        "growthRate": "+34% YoY",
        "requiredSkills": [
            {"name": "Python", "targetLevel": 5, "weight": 3, "isCore": True},
            {"name": "Machine Learning", "targetLevel": 5, "weight": 3, "isCore": True},
            {"name": "Scikit-learn", "targetLevel": 4, "weight": 2, "isCore": True},
            {"name": "Deep Learning", "targetLevel": 4, "weight": 2, "isCore": True},
            {"name": "PyTorch", "targetLevel": 4, "weight": 2, "isCore": False},
            {"name": "Statistics & Probability", "targetLevel": 4, "weight": 2, "isCore": True},
            {"name": "Pandas", "targetLevel": 4, "weight": 2, "isCore": True},
            {"name": "Docker", "targetLevel": 3, "weight": 1, "isCore": False},
            {"name": "MLOps", "targetLevel": 3, "weight": 1, "isCore": False},
        ],
        "interests": ["Artificial Intelligence", "Machine Learning", "Data Science & Analytics"],
        "keywords": ["ml", "predictive modeling", "classification", "regression", "scikit-learn", "pytorch"],
        "topCompanies": ["Google", "Microsoft", "Amazon", "Flipkart", "NVIDIA", "Razorpay"],
        "roadmapStages": [
            {
                "stageNumber": 1,
                "title": "Python, Math & Data Foundations",
                "durationWeeks": 3,
                "description": "Build numerical computing and statistical intuition.",
                "steps": [
                    {"stepId": "mle-1-1", "title": "Master Python OOP, NumPy & Pandas pipelines", "skillName": "Python", "type": "Concept", "estimatedHours": 10},
                    {"stepId": "mle-1-2", "title": "Review Linear Algebra, Probability & Hypothesis Testing", "skillName": "Statistics & Probability", "type": "Concept", "estimatedHours": 12},
                ],
            },
            {
                "stageNumber": 2,
                "title": "Classical ML & Feature Engineering",
                "durationWeeks": 4,
                "description": "Implement supervised and unsupervised algorithms with Scikit-learn.",
                "steps": [
                    {"stepId": "mle-2-1", "title": "Train Regression, Random Forest & XGBoost models", "skillName": "Machine Learning", "type": "Hands-on", "estimatedHours": 14},
                    {"stepId": "mle-2-2", "title": "Build cross-validation & tuning pipelines", "skillName": "Scikit-learn", "type": "Hands-on", "estimatedHours": 10},
                ],
            },
            {
                "stageNumber": 3,
                "title": "Deep Learning & Production MLOps",
                "durationWeeks": 4,
                "description": "Train neural networks in PyTorch and containerize inference APIs.",
                "steps": [
                    {"stepId": "mle-3-1", "title": "Build a CNN/Transformer classifier with PyTorch", "skillName": "PyTorch", "type": "Project", "estimatedHours": 16},
                    {"stepId": "mle-3-2", "title": "Containerize model API with Docker & FastAPI", "skillName": "Docker", "type": "Hands-on", "estimatedHours": 8},
                ],
            },
        ],
        "interviewQuestions": [
            {
                "question": "How do you handle severe class imbalance in a binary classification dataset?",
                "difficulty": "Medium",
                "topic": "Model Evaluation",
                "sampleAnswer": "Use stratified splits, class weights, SMOTE on training folds only, and evaluate with PR-AUC or F1-score instead of raw accuracy.",
            },
            {
                "question": "Explain the bias-variance tradeoff and how regularization affects both.",
                "difficulty": "Easy",
                "topic": "ML Fundamentals",
                "sampleAnswer": "L1/L2 regularization constrains parameter magnitudes, reducing overfitting (variance) at the cost of a small increase in bias.",
            },
        ],
    },
    {
        "title": "Data Scientist",
        "slug": "data-scientist",
        "domain": "Data Science & Analytics",
        "tagline": "Extract actionable patterns, run statistical experiments, and build predictive analytics.",
        "description": "Data Scientists turn raw datasets into business decisions through exploratory data analysis, statistical modeling, A/B testing, and storytelling dashboards.",
        "salaryRangeINR": "7 LPA - 24 LPA",
        "salaryRangeUSD": "$90k - $160k",
        "demandLevel": "Very High",
        "growthRate": "+31% YoY",
        "requiredSkills": [
            {"name": "Python", "targetLevel": 5, "weight": 3, "isCore": True},
            {"name": "SQL", "targetLevel": 5, "weight": 3, "isCore": True},
            {"name": "Pandas", "targetLevel": 5, "weight": 2, "isCore": True},
            {"name": "NumPy", "targetLevel": 4, "weight": 2, "isCore": True},
            {"name": "Statistics & Probability", "targetLevel": 5, "weight": 3, "isCore": True},
            {"name": "Machine Learning", "targetLevel": 4, "weight": 2, "isCore": True},
            {"name": "Data Visualization", "targetLevel": 4, "weight": 2, "isCore": True},
            {"name": "Scikit-learn", "targetLevel": 4, "weight": 2, "isCore": False},
        ],
        "interests": ["Data Science & Analytics", "Artificial Intelligence", "Machine Learning"],
        "keywords": ["eda", "a/b testing", "sql", "pandas", "visualization", "statistics", "forecasting"],
        "topCompanies": ["Fractal", "Mu Sigma", "Amazon", "Uber", "PhonePe", "Walmart Global Tech"],
        "roadmapStages": [
            {
                "stageNumber": 1,
                "title": "SQL Mastery & Exploratory Analysis",
                "durationWeeks": 3,
                "description": "Query relational warehouses and clean real-world datasets.",
                "steps": [
                    {"stepId": "ds-1-1", "title": "Write window functions, CTEs, and cohort queries in SQL", "skillName": "SQL", "type": "Hands-on", "estimatedHours": 12},
                    {"stepId": "ds-1-2", "title": "Perform missing-value & outlier analysis with Pandas", "skillName": "Pandas", "type": "Hands-on", "estimatedHours": 10},
                ],
            },
            {
                "stageNumber": 2,
                "title": "Statistical Inference & Predictive Modeling",
                "durationWeeks": 4,
                "description": "Design A/B tests and build churn prediction models.",
                "steps": [
                    {"stepId": "ds-2-1", "title": "Master p-values, confidence intervals & A/B testing", "skillName": "Statistics & Probability", "type": "Concept", "estimatedHours": 12},
                    {"stepId": "ds-2-2", "title": "Build customer churn prediction notebook", "skillName": "Machine Learning", "type": "Project", "estimatedHours": 14},
                ],
            },
        ],
        "interviewQuestions": [
            {
                "question": "What is a p-value, and what does p < 0.05 actually guarantee?",
                "difficulty": "Easy",
                "topic": "Statistics",
                "sampleAnswer": "The probability of observing a test statistic at least as extreme assuming the null hypothesis is true; it is not the probability the null is true.",
            }
        ],
    },
    {
        "title": "Full-Stack Python & React Developer",
        "slug": "full-stack-python-react-developer",
        "domain": "Full-Stack Web Development",
        "tagline": "Build responsive React interfaces powered by FastAPI, SQLAlchemy, and relational/NoSQL databases.",
        "description": "Full-Stack Python & React Developers design high-speed asynchronous REST APIs with FastAPI, model relational schemas with SQLAlchemy, and craft interactive React dashboards.",
        "salaryRangeINR": "6.5 LPA - 22 LPA",
        "salaryRangeUSD": "$85k - $155k",
        "demandLevel": "Very High",
        "growthRate": "+27% YoY",
        "requiredSkills": [
            {"name": "Python", "targetLevel": 5, "weight": 3, "isCore": True},
            {"name": "FastAPI", "targetLevel": 4, "weight": 3, "isCore": True},
            {"name": "React", "targetLevel": 5, "weight": 3, "isCore": True},
            {"name": "JavaScript", "targetLevel": 5, "weight": 3, "isCore": True},
            {"name": "SQL", "targetLevel": 4, "weight": 2, "isCore": True},
            {"name": "REST APIs", "targetLevel": 4, "weight": 2, "isCore": True},
            {"name": "Tailwind CSS", "targetLevel": 4, "weight": 1, "isCore": False},
            {"name": "Git & GitHub", "targetLevel": 4, "weight": 2, "isCore": True},
        ],
        "interests": ["Full-Stack Web Development", "Frontend & UI/UX", "Backend & Distributed Systems"],
        "keywords": ["fastapi", "python", "react", "sqlalchemy", "jwt", "rest api", "pydantic", "tailwind"],
        "topCompanies": ["Postman", "Atlassian", "Razorpay", "CRED", "Swiggy", "Zerodha"],
        "roadmapStages": [
            {
                "stageNumber": 1,
                "title": "Modern React & Tailwind UI",
                "durationWeeks": 3,
                "description": "Build fast single-page apps with hooks, router, and Recharts.",
                "steps": [
                    {"stepId": "fsp-1-1", "title": "Master React hooks, Context API & Router", "skillName": "React", "type": "Hands-on", "estimatedHours": 14},
                    {"stepId": "fsp-1-2", "title": "Build responsive UI layouts with Tailwind CSS", "skillName": "Tailwind CSS", "type": "Hands-on", "estimatedHours": 8},
                ],
            },
            {
                "stageNumber": 2,
                "title": "FastAPI, Pydantic & SQLAlchemy",
                "durationWeeks": 3,
                "description": "Design typed REST endpoints, JWT auth, and ORM models.",
                "steps": [
                    {"stepId": "fsp-2-1", "title": "Build JWT-authenticated REST APIs with FastAPI", "skillName": "FastAPI", "type": "Project", "estimatedHours": 14},
                    {"stepId": "fsp-2-2", "title": "Model normalized tables and joins in SQL", "skillName": "SQL", "type": "Hands-on", "estimatedHours": 10},
                ],
            },
        ],
        "interviewQuestions": [
            {
                "question": "Why does FastAPI provide automatic OpenAPI/Swagger documentation and high validation speed?",
                "difficulty": "Easy",
                "topic": "FastAPI",
                "sampleAnswer": "FastAPI uses Python type hints with Pydantic v2 for schema validation and Starlette for async ASGI routing, auto-generating OpenAPI schemas.",
            }
        ],
    },
    {
        "title": "Generative AI & LLM Engineer",
        "slug": "generative-ai-llm-engineer",
        "domain": "Artificial Intelligence & ML",
        "tagline": "Build RAG pipelines, AI agents, prompt evaluations, and multimodal LLM applications.",
        "description": "Generative AI Engineers design intelligent applications powered by foundation models, Retrieval-Augmented Generation (RAG), vector search, and structured evaluation.",
        "salaryRangeINR": "10 LPA - 30 LPA",
        "salaryRangeUSD": "$110k - $195k",
        "demandLevel": "Emerging",
        "growthRate": "+58% YoY",
        "requiredSkills": [
            {"name": "Python", "targetLevel": 5, "weight": 3, "isCore": True},
            {"name": "Generative AI & LLMs", "targetLevel": 5, "weight": 3, "isCore": True},
            {"name": "NLP", "targetLevel": 4, "weight": 3, "isCore": True},
            {"name": "FastAPI", "targetLevel": 4, "weight": 2, "isCore": True},
            {"name": "REST APIs", "targetLevel": 4, "weight": 2, "isCore": True},
            {"name": "Deep Learning", "targetLevel": 4, "weight": 2, "isCore": True},
            {"name": "React", "targetLevel": 3, "weight": 1, "isCore": False},
            {"name": "Docker", "targetLevel": 3, "weight": 1, "isCore": False},
        ],
        "interests": ["Artificial Intelligence", "Machine Learning", "Full-Stack Web Development"],
        "keywords": ["llm", "rag", "embeddings", "vector search", "agents", "prompt engineering", "transformers"],
        "topCompanies": ["Google DeepMind", "OpenAI", "Perplexity", "Sarvam AI", "Krutrim", "Microsoft"],
        "roadmapStages": [
            {
                "stageNumber": 1,
                "title": "NLP, TF-IDF & Embeddings",
                "durationWeeks": 3,
                "description": "Understand tokenization, attention, and semantic similarity.",
                "steps": [
                    {"stepId": "gai-1-1", "title": "Implement TF-IDF & dense vector cosine retrieval", "skillName": "NLP", "type": "Hands-on", "estimatedHours": 10},
                    {"stepId": "gai-1-2", "title": "Build a hybrid RAG Q&A service with FastAPI", "skillName": "Generative AI & LLMs", "type": "Project", "estimatedHours": 16},
                ],
            }
        ],
        "interviewQuestions": [
            {
                "question": "How do you reduce hallucinations in a RAG pipeline?",
                "difficulty": "Medium",
                "topic": "RAG Systems",
                "sampleAnswer": "Use hybrid retrieval (BM25 + dense vectors), cross-encoder reranking, citation-grounded prompts, and automated faithfulness checks.",
            }
        ],
    },
    {
        "title": "NLP & Conversational AI Engineer",
        "slug": "nlp-conversational-ai-engineer",
        "domain": "Artificial Intelligence & ML",
        "tagline": "Build text understanding, resume parsing, semantic search, and conversational agents.",
        "description": "NLP Engineers specialize in text classification, named-entity extraction, TF-IDF & embedding retrieval, sentiment analysis, and conversational AI.",
        "salaryRangeINR": "8 LPA - 24 LPA",
        "salaryRangeUSD": "$95k - $165k",
        "demandLevel": "High",
        "growthRate": "+36% YoY",
        "requiredSkills": [
            {"name": "Python", "targetLevel": 5, "weight": 3, "isCore": True},
            {"name": "NLP", "targetLevel": 5, "weight": 3, "isCore": True},
            {"name": "Machine Learning", "targetLevel": 4, "weight": 3, "isCore": True},
            {"name": "Generative AI & LLMs", "targetLevel": 4, "weight": 2, "isCore": True},
            {"name": "Deep Learning", "targetLevel": 4, "weight": 2, "isCore": True},
            {"name": "Scikit-learn", "targetLevel": 4, "weight": 2, "isCore": False},
            {"name": "FastAPI", "targetLevel": 3, "weight": 1, "isCore": False},
        ],
        "interests": ["Artificial Intelligence", "Machine Learning", "Data Science & Analytics"],
        "keywords": ["nlp", "tf-idf", "cosine similarity", "ner", "text mining", "chatbot", "transformers"],
        "topCompanies": ["Haptik", "Yellow.ai", "Google", "Microsoft", "Adobe", "Freshworks"],
        "roadmapStages": [
            {
                "stageNumber": 1,
                "title": "Text Mining & Scikit-learn Pipelines",
                "durationWeeks": 3,
                "description": "Build tokenizers, TF-IDF vectorizers, and entity extractors.",
                "steps": [
                    {"stepId": "nlp-1-1", "title": "Build a resume-to-role TF-IDF matcher in Scikit-learn", "skillName": "NLP", "type": "Project", "estimatedHours": 14},
                ],
            }
        ],
        "interviewQuestions": [
            {
                "question": "Why is Cosine Similarity preferred over Euclidean distance for TF-IDF text vectors?",
                "difficulty": "Medium",
                "topic": "Information Retrieval",
                "sampleAnswer": "Cosine similarity compares vector angle rather than magnitude, making it invariant to document length.",
            }
        ],
    },
    {
        "title": "Backend & Distributed Systems Engineer",
        "slug": "backend-distributed-systems-engineer",
        "domain": "Backend & Distributed Systems",
        "tagline": "Design resilient APIs, high-throughput databases, caching layers, and microservices.",
        "description": "Backend Engineers power application logic, authentication, database indexing, caching, and fault-tolerant distributed services.",
        "salaryRangeINR": "7 LPA - 25 LPA",
        "salaryRangeUSD": "$90k - $165k",
        "demandLevel": "Very High",
        "growthRate": "+24% YoY",
        "requiredSkills": [
            {"name": "Python", "targetLevel": 4, "weight": 2, "isCore": True},
            {"name": "SQL", "targetLevel": 5, "weight": 3, "isCore": True},
            {"name": "REST APIs", "targetLevel": 5, "weight": 3, "isCore": True},
            {"name": "Microservices", "targetLevel": 4, "weight": 2, "isCore": True},
            {"name": "Redis", "targetLevel": 4, "weight": 2, "isCore": False},
            {"name": "Docker", "targetLevel": 4, "weight": 2, "isCore": True},
            {"name": "Data Structures & Algorithms", "targetLevel": 4, "weight": 2, "isCore": True},
        ],
        "interests": ["Backend & Distributed Systems", "Full-Stack Web Development", "Cloud Computing & DevOps"],
        "keywords": ["backend", "api", "redis", "caching", "scalability", "system design", "microservices"],
        "topCompanies": ["Amazon", "Uber", "Razorpay", "Meesho", "PhonePe", "Gojek"],
        "roadmapStages": [
            {
                "stageNumber": 1,
                "title": "Databases, Caching & System Design",
                "durationWeeks": 4,
                "description": "Master indexing, ACID transactions, and Redis caching.",
                "steps": [
                    {"stepId": "be-1-1", "title": "Master B-Tree indexing, joins & query optimization", "skillName": "SQL", "type": "Concept", "estimatedHours": 12},
                    {"stepId": "be-1-2", "title": "Implement cache-aside & rate limiting with Redis", "skillName": "Redis", "type": "Project", "estimatedHours": 12},
                ],
            }
        ],
        "interviewQuestions": [
            {
                "question": "How does Redis accelerate read-heavy endpoints, and how do you handle cache invalidation?",
                "difficulty": "Medium",
                "topic": "Caching",
                "sampleAnswer": "Redis serves keys from memory in sub-millisecond latency; invalidation uses TTL expiration, write-through updates, or explicit eviction on writes.",
            }
        ],
    },
    {
        "title": "Frontend React Architect",
        "slug": "frontend-react-architect",
        "domain": "Frontend & UI/UX",
        "tagline": "Craft accessible, high-performance web interfaces with React, TypeScript, and modern design systems.",
        "description": "Frontend Engineers translate product ideas into fast, accessible, responsive applications with crisp visual hierarchy and automated testing.",
        "salaryRangeINR": "6 LPA - 22 LPA",
        "salaryRangeUSD": "$85k - $150k",
        "demandLevel": "High",
        "growthRate": "+21% YoY",
        "requiredSkills": [
            {"name": "React", "targetLevel": 5, "weight": 3, "isCore": True},
            {"name": "JavaScript", "targetLevel": 5, "weight": 3, "isCore": True},
            {"name": "TypeScript", "targetLevel": 4, "weight": 2, "isCore": True},
            {"name": "Tailwind CSS", "targetLevel": 4, "weight": 2, "isCore": True},
            {"name": "HTML5", "targetLevel": 5, "weight": 2, "isCore": True},
            {"name": "CSS3", "targetLevel": 5, "weight": 2, "isCore": True},
            {"name": "Next.js", "targetLevel": 4, "weight": 2, "isCore": False},
            {"name": "UI/UX Design", "targetLevel": 4, "weight": 2, "isCore": False},
        ],
        "interests": ["Frontend & UI/UX", "Full-Stack Web Development", "Product & Tech Strategy"],
        "keywords": ["react", "typescript", "css", "tailwind", "nextjs", "accessibility", "ui"],
        "topCompanies": ["Vercel", "Figma", "Atlassian", "BrowserStack", "Zoho", "Freshworks"],
        "roadmapStages": [
            {
                "stageNumber": 1,
                "title": "TypeScript + React + Next.js",
                "durationWeeks": 4,
                "description": "Build typed component libraries and SSR routes.",
                "steps": [
                    {"stepId": "fe-1-1", "title": "Build reusable typed UI primitives in React + TypeScript", "skillName": "TypeScript", "type": "Project", "estimatedHours": 14},
                ],
            }
        ],
        "interviewQuestions": [
            {
                "question": "How do you avoid unnecessary re-renders in complex React dashboards?",
                "difficulty": "Easy",
                "topic": "React Performance",
                "sampleAnswer": "Colocate state, memoize expensive calculations with useMemo, and stabilize callbacks passed to memoized children.",
            }
        ],
    },
    {
        "title": "Cloud & DevOps Engineer",
        "slug": "cloud-devops-engineer",
        "domain": "Cloud Computing & DevOps",
        "tagline": "Automate CI/CD pipelines, container orchestration, and resilient cloud infrastructure.",
        "description": "Cloud & DevOps Engineers streamline software delivery through Linux automation, Docker containers, Kubernetes clusters, and CI/CD pipelines.",
        "salaryRangeINR": "7 LPA - 24 LPA",
        "salaryRangeUSD": "$95k - $165k",
        "demandLevel": "Very High",
        "growthRate": "+28% YoY",
        "requiredSkills": [
            {"name": "Linux", "targetLevel": 5, "weight": 3, "isCore": True},
            {"name": "Docker", "targetLevel": 5, "weight": 3, "isCore": True},
            {"name": "Kubernetes", "targetLevel": 4, "weight": 3, "isCore": True},
            {"name": "AWS", "targetLevel": 4, "weight": 3, "isCore": True},
            {"name": "CI/CD", "targetLevel": 4, "weight": 2, "isCore": True},
            {"name": "Git & GitHub", "targetLevel": 4, "weight": 2, "isCore": True},
            {"name": "Python", "targetLevel": 3, "weight": 1, "isCore": False},
            {"name": "Computer Networks", "targetLevel": 4, "weight": 2, "isCore": True},
        ],
        "interests": ["Cloud Computing & DevOps", "Backend & Distributed Systems", "Cybersecurity & Networking"],
        "keywords": ["aws", "docker", "kubernetes", "cicd", "linux", "devops", "cloud"],
        "topCompanies": ["AWS", "Red Hat", "HashiCorp", "Infosys Cloud", "Paytm", "Nutanix"],
        "roadmapStages": [
            {
                "stageNumber": 1,
                "title": "Containers, CI/CD & Kubernetes",
                "durationWeeks": 4,
                "description": "Ship multi-stage Docker builds via GitHub Actions.",
                "steps": [
                    {"stepId": "dev-1-1", "title": "Write multi-stage Dockerfiles and GitHub Actions CI", "skillName": "CI/CD", "type": "Project", "estimatedHours": 12},
                    {"stepId": "dev-1-2", "title": "Deploy rolling updates on Kubernetes", "skillName": "Kubernetes", "type": "Hands-on", "estimatedHours": 14},
                ],
            }
        ],
        "interviewQuestions": [
            {
                "question": "Explain the difference between a Docker image, container, and Kubernetes Pod.",
                "difficulty": "Easy",
                "topic": "Containers",
                "sampleAnswer": "An image is a read-only template; a container is a running instance; a Pod wraps one or more co-located containers sharing network/storage.",
            }
        ],
    },
    {
        "title": "Cybersecurity Analyst",
        "slug": "cybersecurity-analyst",
        "domain": "Cybersecurity & Networking",
        "tagline": "Protect cloud apps, networks, and user data through threat detection and secure architecture.",
        "description": "Cybersecurity Analysts conduct vulnerability assessments, monitor security logs, harden web APIs against OWASP Top 10 attacks, and enforce cryptographic standards.",
        "salaryRangeINR": "6 LPA - 20 LPA",
        "salaryRangeUSD": "$85k - $145k",
        "demandLevel": "High",
        "growthRate": "+32% YoY",
        "requiredSkills": [
            {"name": "Cybersecurity", "targetLevel": 5, "weight": 3, "isCore": True},
            {"name": "Computer Networks", "targetLevel": 5, "weight": 3, "isCore": True},
            {"name": "Linux", "targetLevel": 4, "weight": 2, "isCore": True},
            {"name": "Cryptography", "targetLevel": 4, "weight": 2, "isCore": True},
            {"name": "Python", "targetLevel": 3, "weight": 2, "isCore": False},
            {"name": "Operating Systems", "targetLevel": 4, "weight": 2, "isCore": True},
            {"name": "SQL", "targetLevel": 3, "weight": 1, "isCore": False},
        ],
        "interests": ["Cybersecurity & Networking", "Cloud Computing & DevOps", "Backend & Distributed Systems"],
        "keywords": ["security", "owasp", "soc", "pentesting", "networking", "encryption", "vulnerability"],
        "topCompanies": ["Palo Alto Networks", "CrowdStrike", "Cisco", "TCS Cyber", "Quick Heal", "Zscaler"],
        "roadmapStages": [
            {
                "stageNumber": 1,
                "title": "Networking & OWASP AppSec",
                "durationWeeks": 4,
                "description": "Defend against SQLi, XSS, CSRF, and broken authentication.",
                "steps": [
                    {"stepId": "sec-1-1", "title": "Complete OWASP Top 10 labs & audit JWT flows", "skillName": "Cybersecurity", "type": "Project", "estimatedHours": 16},
                ],
            }
        ],
        "interviewQuestions": [
            {
                "question": "How do XSS and CSRF differ, and how do you mitigate each?",
                "difficulty": "Medium",
                "topic": "AppSec",
                "sampleAnswer": "XSS executes injected scripts in a trusted origin (mitigate with CSP & escaping); CSRF tricks a browser into sending forged requests (mitigate with SameSite cookies & CSRF tokens).",
            }
        ],
    },
    {
        "title": "Data Engineer",
        "slug": "data-engineer",
        "domain": "Data Science & Analytics",
        "tagline": "Build reliable ETL/ELT data pipelines, streaming architectures, and analytics warehouses.",
        "description": "Data Engineers design scalable ingestion pipelines using Python, SQL, Spark, and cloud storage so analysts and ML models have clean data.",
        "salaryRangeINR": "8 LPA - 24 LPA",
        "salaryRangeUSD": "$95k - $160k",
        "demandLevel": "High",
        "growthRate": "+29% YoY",
        "requiredSkills": [
            {"name": "SQL", "targetLevel": 5, "weight": 3, "isCore": True},
            {"name": "Python", "targetLevel": 4, "weight": 3, "isCore": True},
            {"name": "Data Engineering", "targetLevel": 5, "weight": 3, "isCore": True},
            {"name": "Pandas", "targetLevel": 4, "weight": 2, "isCore": True},
            {"name": "AWS", "targetLevel": 4, "weight": 2, "isCore": False},
            {"name": "Docker", "targetLevel": 3, "weight": 1, "isCore": False},
            {"name": "Linux", "targetLevel": 4, "weight": 2, "isCore": True},
        ],
        "interests": ["Data Science & Analytics", "Backend & Distributed Systems", "Cloud Computing & DevOps"],
        "keywords": ["etl", "spark", "airflow", "kafka", "warehouse", "pipeline", "sql"],
        "topCompanies": ["Databricks", "Snowflake", "Uber", "Swiggy", "Deloitte", "Accenture"],
        "roadmapStages": [
            {
                "stageNumber": 1,
                "title": "Dimensional Modeling & PySpark ETL",
                "durationWeeks": 4,
                "description": "Design star schemas and orchestrated batch pipelines.",
                "steps": [
                    {"stepId": "de-1-1", "title": "Create a PySpark + Airflow batch ETL pipeline", "skillName": "Data Engineering", "type": "Project", "estimatedHours": 18},
                ],
            }
        ],
        "interviewQuestions": [
            {
                "question": "What is the difference between ETL and ELT?",
                "difficulty": "Easy",
                "topic": "Data Architecture",
                "sampleAnswer": "ETL transforms data before loading; ELT loads raw data into cloud warehouses first and transforms in-place using SQL/dbt.",
            }
        ],
    },
]

SEED_LEARNING_RESOURCES = [
    {"skillName": "Python", "title": "Python for Everybody Specialization", "provider": "Coursera (Univ. of Michigan)", "url": "https://www.coursera.org/specializations/python", "level": "Beginner", "format": "Course", "durationHours": 24, "isFree": True, "rating": 4.8},
    {"skillName": "Python", "title": "Official Python Tutorial & Docs", "provider": "Python.org", "url": "https://docs.python.org/3/tutorial/", "level": "Beginner", "format": "Documentation", "durationHours": 10, "isFree": True, "rating": 4.7},
    {"skillName": "FastAPI", "title": "FastAPI Official Tutorial & Async APIs", "provider": "Tiangolo", "url": "https://fastapi.tiangolo.com/tutorial/", "level": "Beginner", "format": "Documentation", "durationHours": 8, "isFree": True, "rating": 4.9},
    {"skillName": "JavaScript", "title": "JavaScript.info — Modern JS Tutorial", "provider": "JavaScript.info", "url": "https://javascript.info/", "level": "Beginner", "format": "Documentation", "durationHours": 20, "isFree": True, "rating": 4.9},
    {"skillName": "TypeScript", "title": "TypeScript Handbook & Deep Dive", "provider": "Microsoft TypeScript", "url": "https://www.typescriptlang.org/docs/handbook/intro.html", "level": "Intermediate", "format": "Documentation", "durationHours": 12, "isFree": True, "rating": 4.8},
    {"skillName": "React", "title": "React Official Interactive Learn Guide", "provider": "React.dev", "url": "https://react.dev/learn", "level": "Beginner", "format": "Documentation", "durationHours": 15, "isFree": True, "rating": 4.9},
    {"skillName": "Tailwind CSS", "title": "Tailwind CSS Core Concepts & UI Lab", "provider": "Tailwind Labs", "url": "https://tailwindcss.com/docs/utility-first", "level": "Beginner", "format": "Documentation", "durationHours": 6, "isFree": True, "rating": 4.8},
    {"skillName": "REST APIs", "title": "RESTful API Design Best Practices", "provider": "Postman Academy", "url": "https://academy.postman.com/", "level": "Beginner", "format": "Course", "durationHours": 8, "isFree": True, "rating": 4.7},
    {"skillName": "Machine Learning", "title": "Machine Learning Specialization", "provider": "DeepLearning.AI & Stanford", "url": "https://www.coursera.org/specializations/machine-learning-introduction", "level": "Beginner", "format": "Course", "durationHours": 36, "isFree": True, "rating": 4.9},
    {"skillName": "Machine Learning", "title": "Intro to Machine Learning", "provider": "Kaggle Learn", "url": "https://www.kaggle.com/learn/intro-to-machine-learning", "level": "Beginner", "format": "Hands-on", "durationHours": 6, "isFree": True, "rating": 4.8},
    {"skillName": "Deep Learning", "title": "Practical Deep Learning for Coders", "provider": "fast.ai", "url": "https://course.fast.ai/", "level": "Intermediate", "format": "Course", "durationHours": 30, "isFree": True, "rating": 4.9},
    {"skillName": "Scikit-learn", "title": "Scikit-learn User Guide & Model Selection", "provider": "Scikit-learn.org", "url": "https://scikit-learn.org/stable/user_guide.html", "level": "Intermediate", "format": "Documentation", "durationHours": 14, "isFree": True, "rating": 4.8},
    {"skillName": "PyTorch", "title": "Learn the Basics of PyTorch", "provider": "PyTorch.org", "url": "https://pytorch.org/tutorials/beginner/basics/intro.html", "level": "Intermediate", "format": "Project", "durationHours": 14, "isFree": True, "rating": 4.9},
    {"skillName": "NLP", "title": "Hugging Face NLP Course", "provider": "Hugging Face", "url": "https://huggingface.co/learn/nlp-course", "level": "Intermediate", "format": "Course", "durationHours": 22, "isFree": True, "rating": 4.9},
    {"skillName": "Generative AI & LLMs", "title": "Generative AI with Large Language Models", "provider": "DeepLearning.AI", "url": "https://www.deeplearning.ai/courses/", "level": "Intermediate", "format": "Course", "durationHours": 18, "isFree": True, "rating": 4.9},
    {"skillName": "Pandas", "title": "Data Manipulation with Pandas", "provider": "Kaggle Learn", "url": "https://www.kaggle.com/learn/pandas", "level": "Beginner", "format": "Project", "durationHours": 5, "isFree": True, "rating": 4.8},
    {"skillName": "NumPy", "title": "NumPy Quickstart & Array Broadcasting", "provider": "NumPy.org", "url": "https://numpy.org/doc/stable/user/quickstart.html", "level": "Beginner", "format": "Documentation", "durationHours": 6, "isFree": True, "rating": 4.7},
    {"skillName": "Data Visualization", "title": "Data Visualization & Storytelling", "provider": "Kaggle Learn", "url": "https://www.kaggle.com/learn/data-visualization", "level": "Beginner", "format": "Project", "durationHours": 6, "isFree": True, "rating": 4.7},
    {"skillName": "Statistics & Probability", "title": "StatQuest: Statistics & ML Fundamentals", "provider": "StatQuest", "url": "https://statquest.org/video-index/", "level": "Beginner", "format": "Course", "durationHours": 16, "isFree": True, "rating": 4.9},
    {"skillName": "SQL", "title": "SQLBolt Interactive SQL Exercises", "provider": "SQLBolt", "url": "https://sqlbolt.com/", "level": "Beginner", "format": "Project", "durationHours": 8, "isFree": True, "rating": 4.8},
    {"skillName": "Data Engineering", "title": "Data Engineering Zoomcamp", "provider": "DataTalks.Club", "url": "https://github.com/DataTalksClub/data-engineering-zoomcamp", "level": "Intermediate", "format": "Project", "durationHours": 40, "isFree": True, "rating": 4.9},
    {"skillName": "MLOps", "title": "Made With ML — Production MLOps", "provider": "Made With ML", "url": "https://madewithml.com/", "level": "Advanced", "format": "Project", "durationHours": 25, "isFree": True, "rating": 4.9},
    {"skillName": "Docker", "title": "Docker Getting Started & Compose Workshop", "provider": "Docker Docs", "url": "https://docs.docker.com/get-started/", "level": "Beginner", "format": "Documentation", "durationHours": 8, "isFree": True, "rating": 4.8},
    {"skillName": "Kubernetes", "title": "Kubernetes Basics Interactive Modules", "provider": "Kubernetes.io", "url": "https://kubernetes.io/docs/tutorials/kubernetes-basics/", "level": "Intermediate", "format": "Documentation", "durationHours": 12, "isFree": True, "rating": 4.8},
    {"skillName": "AWS", "title": "AWS Cloud Practitioner Essentials", "provider": "AWS Skill Builder", "url": "https://explore.skillbuilder.aws/", "level": "Beginner", "format": "Certification", "durationHours": 15, "isFree": True, "rating": 4.7},
    {"skillName": "CI/CD", "title": "GitHub Actions Quickstart & Workflows", "provider": "GitHub Docs", "url": "https://docs.github.com/en/actions", "level": "Beginner", "format": "Documentation", "durationHours": 6, "isFree": True, "rating": 4.8},
    {"skillName": "Linux", "title": "Linux Command Line & Shell Basics", "provider": "Linux Journey", "url": "https://linuxjourney.com/", "level": "Beginner", "format": "Course", "durationHours": 10, "isFree": True, "rating": 4.8},
    {"skillName": "Git & GitHub", "title": "Learn Git Branching Interactive Visualizer", "provider": "LearnGitBranching", "url": "https://learngitbranching.js.org/", "level": "Beginner", "format": "Project", "durationHours": 4, "isFree": True, "rating": 4.9},
    {"skillName": "Cybersecurity", "title": "PortSwigger Web Security Academy (OWASP)", "provider": "PortSwigger", "url": "https://portswigger.net/web-security", "level": "Intermediate", "format": "Project", "durationHours": 25, "isFree": True, "rating": 4.9},
    {"skillName": "Cryptography", "title": "Practical Cryptography for Developers", "provider": "CryptoBook", "url": "https://cryptobook.nakov.com/", "level": "Intermediate", "format": "Documentation", "durationHours": 12, "isFree": True, "rating": 4.8},
    {"skillName": "Computer Networks", "title": "Wireshark & TCP/IP Packet Labs", "provider": "Wireshark.org", "url": "https://www.wireshark.org/docs/", "level": "Intermediate", "format": "Documentation", "durationHours": 14, "isFree": True, "rating": 4.7},
    {"skillName": "Data Structures & Algorithms", "title": "NeetCode 150 Roadmap & Patterns", "provider": "NeetCode", "url": "https://neetcode.io/roadmap", "level": "Intermediate", "format": "Project", "durationHours": 45, "isFree": True, "rating": 4.9},
    {"skillName": "Redis", "title": "Redis University — Data Structures & Caching", "provider": "Redis.io", "url": "https://redis.io/learn/", "level": "Intermediate", "format": "Course", "durationHours": 8, "isFree": True, "rating": 4.8},
    {"skillName": "Microservices", "title": "System Design Primer", "provider": "GitHub", "url": "https://github.com/donnemartin/system-design-primer", "level": "Advanced", "format": "Documentation", "durationHours": 24, "isFree": True, "rating": 4.9},
    {"skillName": "Next.js", "title": "Next.js App Router Foundations", "provider": "Vercel Learn", "url": "https://nextjs.org/learn", "level": "Intermediate", "format": "Project", "durationHours": 12, "isFree": True, "rating": 4.8},
    {"skillName": "UI/UX Design", "title": "Google UX Design Foundations", "provider": "Coursera / Google", "url": "https://www.coursera.org/professional-certificates/google-ux-design", "level": "Beginner", "format": "Certification", "durationHours": 20, "isFree": True, "rating": 4.8},
]

SKILL_QUIZ_BANK = [
    {
        "id": "q1",
        "skill": "Python",
        "domain": "AI & ML",
        "question": "Which Python data structure gives O(1) average lookup time for membership checks (`x in container`)?",
        "options": ["list", "tuple", "set", "deque"],
        "correctIndex": 2,
        "explanation": "Python sets use hash tables, giving O(1) average lookup compared to O(n) linear scan in lists/tuples.",
    },
    {
        "id": "q2",
        "skill": "Machine Learning",
        "domain": "AI & ML",
        "question": "Which metric is MOST reliable when evaluating a fraud classifier where only 1% of samples are positive?",
        "options": ["Raw Accuracy", "Precision-Recall AUC (PR-AUC)", "Mean Squared Error", "R-Squared"],
        "correctIndex": 1,
        "explanation": "PR-AUC focuses on minority-class precision and recall without being inflated by 99% true negatives.",
    },
    {
        "id": "q3",
        "skill": "NLP",
        "domain": "AI & ML",
        "question": "In Scikit-learn TfidfVectorizer, what happens to a word appearing in nearly every document of the corpus?",
        "options": [
            "Its IDF weight approaches zero, down-weighting it",
            "Its TF-IDF weight becomes infinite",
            "It converts to a bigram automatically",
            "Cosine similarity becomes negative",
        ],
        "correctIndex": 0,
        "explanation": "IDF down-weights ubiquitous terms so discriminative domain keywords carry higher vector magnitude.",
    },
    {
        "id": "q4",
        "skill": "FastAPI",
        "domain": "Python Backend",
        "question": "Which library powers request body validation and OpenAPI schema generation in FastAPI?",
        "options": ["Jinja2", "Pydantic", "Tkinter", "Matplotlib"],
        "correctIndex": 1,
        "explanation": "FastAPI uses Pydantic models for runtime validation, parsing, and automatic Swagger/OpenAPI schemas.",
    },
    {
        "id": "q5",
        "skill": "SQL",
        "domain": "Data Science",
        "question": "Which SQL clause filters groups AFTER a `GROUP BY` aggregation has been computed?",
        "options": ["WHERE", "HAVING", "ORDER BY", "LIMIT"],
        "correctIndex": 1,
        "explanation": "WHERE filters individual rows before grouping; HAVING filters aggregated groups after GROUP BY.",
    },
    {
        "id": "q6",
        "skill": "React",
        "domain": "Frontend",
        "question": "Why should React list items use stable unique `key` props instead of array indices when items reorder?",
        "options": [
            "React throws a compile error without numbers",
            "Stable keys let React reconciliation match existing component/DOM state accurately",
            "Keys encrypt component props",
            "Keys disable virtual DOM diffing",
        ],
        "correctIndex": 1,
        "explanation": "Stable keys let React track item identity across insertions, deletions, and sorting.",
    },
]


def get_or_create_skill(db: Session, name: str) -> Skill:
    norm = normalize_skill_name(name)
    skill = db.query(Skill).filter(Skill.skill_name == norm).first()
    if not skill:
        skill = Skill(skill_name=norm, category=get_skill_category(norm))
        db.add(skill)
        db.flush()
    return skill


def ensure_seeded_database(db: Session):
    if db.query(Skill).count() == 0:
        for item in SKILL_CATALOG:
            db.add(Skill(skill_name=item["name"], category=item["category"]))
        db.commit()

    if db.query(CareerRole).count() == 0:
        for role_data in SEED_CAREER_ROLES:
            role = CareerRole(
                title=role_data["title"],
                slug=role_data["slug"],
                domain=role_data["domain"],
                tagline=role_data["tagline"],
                description=role_data["description"],
                salary_range_inr=role_data["salaryRangeINR"],
                salary_range_usd=role_data["salaryRangeUSD"],
                demand_level=role_data["demandLevel"],
                growth_rate=role_data["growthRate"],
                interests=role_data["interests"],
                keywords=role_data["keywords"],
                top_companies=role_data["topCompanies"],
                roadmap_stages=role_data["roadmapStages"],
                interview_questions=role_data["interviewQuestions"],
            )
            db.add(role)
            db.flush()
            for req in role_data["requiredSkills"]:
                sk = get_or_create_skill(db, req["name"])
                db.add(
                    CareerSkill(
                        career_id=role.id,
                        skill_id=sk.id,
                        target_level=req["targetLevel"],
                        weight=req["weight"],
                        is_core=req["isCore"],
                    )
                )
        db.commit()

    if db.query(LearningResource).count() == 0:
        for res in SEED_LEARNING_RESOURCES:
            sk = get_or_create_skill(db, res["skillName"])
            db.add(
                LearningResource(
                    skill_id=sk.id,
                    skill_name=sk.skill_name,
                    title=res["title"],
                    provider=res["provider"],
                    url=res["url"],
                    level=res["level"],
                    format=res["format"],
                    duration_hours=res["durationHours"],
                    is_free=res["isFree"],
                    rating=res["rating"],
                )
            )
        db.commit()

    if db.query(User).count() == 0:
        student = User(
            full_name="Rishi Choubey",
            email="rishi@lnct.ac.in",
            password_hash=hash_password("Student@123"),
            role="student",
            avatar_color="#6366f1",
        )
        admin = User(
            full_name="Prof. Arbind Singh (Admin)",
            email="admin@lnct.ac.in",
            password_hash=hash_password("Admin@123"),
            role="admin",
            avatar_color="#0ea5e9",
        )
        db.add_all([student, admin])
        db.flush()

        ml_role = db.query(CareerRole).filter(CareerRole.slug == "machine-learning-engineer").first()
        now = datetime.now(timezone.utc)

        student_skills_seed = [
            ("Python", 4, "assessment"),
            ("Machine Learning", 4, "assessment"),
            ("Scikit-learn", 3, "assessment"),
            ("Pandas", 4, "assessment"),
            ("React", 4, "manual"),
            ("JavaScript", 4, "manual"),
            ("FastAPI", 3, "manual"),
            ("SQL", 3, "assessment"),
            ("Git & GitHub", 4, "manual"),
        ]
        for s_name, prof, src in student_skills_seed:
            sk = get_or_create_skill(db, s_name)
            db.add(StudentSkill(user_id=student.id, skill_id=sk.id, proficiency_level=prof, source=src))

        profile = StudentProfile(
            user_id=student.id,
            college="Lakshmi Narain College of Technology, Bhopal",
            degree="B.Tech",
            branch="CSE - Artificial Intelligence & Machine Learning",
            semester=6,
            graduation_year=2027,
            cgpa=8.6,
            bio="B.Tech CSE-AIML student building explainable Scikit-learn pipelines, NLP systems, and FastAPI + React web apps.",
            interests=["Artificial Intelligence", "Machine Learning", "Full-Stack Web Development"],
            preferred_domains=["Artificial Intelligence & ML", "Full-Stack Web Development"],
            career_goals="Land an AI/ML Engineering or Python Full-Stack internship and build production NLP/ML systems.",
            aptitude_scores={"analytical": 84, "coding": 82, "systemDesign": 70, "communication": 82, "mathStats": 78},
            target_role_id=ml_role.id if ml_role else None,
            saved_role_ids=[str(ml_role.id)] if ml_role else [],
            roadmap_progress=[{"roleId": str(ml_role.id), "completedStepIds": ["mle-1-1", "mle-2-1"]}] if ml_role else [],
            readiness_history=[
                {"date": (now - timedelta(days=21)).isoformat(), "readinessScore": 48, "targetRoleTitle": "Machine Learning Engineer", "note": "Initial Baseline"},
                {"date": (now - timedelta(days=14)).isoformat(), "readinessScore": 59, "targetRoleTitle": "Machine Learning Engineer", "note": "Completed Scikit-learn & Pandas Labs"},
                {"date": (now - timedelta(days=7)).isoformat(), "readinessScore": 68, "targetRoleTitle": "Machine Learning Engineer", "note": "Added FastAPI & React Capstone"},
            ],
        )
        admin_profile = StudentProfile(
            user_id=admin.id,
            college="Lakshmi Narain College of Technology, Bhopal",
            degree="Faculty / Administrator",
            branch="Department of CSE-AIML",
            interests=["Artificial Intelligence"],
        )
        db.add_all([profile, admin_profile])
        db.flush()

        db.add(
            Assessment(
                user_id=student.id,
                assessment_type="comprehensive",
                domain_focus="AI & ML + Python Full-Stack",
                answers_json={"skills": student_skills_seed},
            )
        )

        db.commit()
        db.refresh(student)
        db.refresh(profile)

        roles = db.query(CareerRole).all()
        role_dicts = [serialize_role(r) for r in roles]
        prof_dict = serialize_profile(student, profile)
        ranked = generate_hybrid_recommendations(prof_dict, role_dicts)

        for item in ranked[:6]:
            db.add(
                Recommendation(
                    user_id=student.id,
                    career_id=int(item["careerRole"]["id"]),
                    match_score=item["matchScore"],
                    readiness_score=item["readinessScore"],
                    breakdown=item["breakdown"],
                    matched_skills=item["matchedSkills"],
                    missing_skills=item["missingSkills"],
                    explanation=item["explanation"],
                )
            )
        db.commit()

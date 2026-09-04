import re
from typing import List, Dict, Set, Tuple

# Comprehensive taxonomy of skills organized by domain
SKILL_TAXONOMY: Dict[str, Dict[str, List[str]]] = {
    "Programming Languages": {
        "Python": ["python", "python3", "py"],
        "JavaScript": ["javascript", "js", "ecmascript"],
        "TypeScript": ["typescript", "ts"],
        "Java": ["java", "jvm"],
        "C++": ["c++", "cpp"],
        "C#": ["c#", "csharp", ".net c#"],
        "Go": ["golang", "go"],
        "Rust": ["rust", "rustlang"],
        "Ruby": ["ruby", "ruby on rails"],
        "PHP": ["php"],
        "Swift": ["swift"],
        "Kotlin": ["kotlin"],
        "SQL": ["sql", "structured query language"],
        "R": ["r", "rlang"],
        "Scala": ["scala"],
        "Shell Scripting": ["bash", "shell", "powershell", "zsh", "sh"]
    },
    "Web & Frontend": {
        "React": ["react", "react.js", "reactjs"],
        "Next.js": ["next.js", "nextjs", "next"],
        "Vue.js": ["vue", "vue.js", "vuejs"],
        "Angular": ["angular", "angularjs", "angular 2+"],
        "Svelte": ["svelte", "sveltekit"],
        "HTML5": ["html", "html5"],
        "CSS3": ["css", "css3"],
        "Tailwind CSS": ["tailwind", "tailwindcss"],
        "Bootstrap": ["bootstrap", "bootstrap5"],
        "Redux": ["redux", "redux toolkit"],
        "GraphQL": ["graphql", "apollo"],
        "REST API": ["rest", "restful", "rest api", "web apis"],
        "WebSockets": ["websockets", "socket.io", "websocket"]
    },
    "Backend & Frameworks": {
        "FastAPI": ["fastapi", "fast-api"],
        "Django": ["django", "django rest framework", "drf"],
        "Flask": ["flask"],
        "Node.js": ["node", "node.js", "nodejs"],
        "Express.js": ["express", "express.js", "expressjs"],
        "Spring Boot": ["spring boot", "spring", "spring framework"],
        "ASP.NET Core": ["asp.net", "asp.net core", ".net core", "dotnet"],
        "NestJS": ["nestjs", "nest.js"],
        "Microservices": ["microservices", "microservice architecture", "distributed systems"],
        "Celery": ["celery"],
        "gRPC": ["grpc", "protocol buffers", "protobuf"]
    },
    "Databases & Storage": {
        "PostgreSQL": ["postgresql", "postgres", "psql"],
        "MySQL": ["mysql"],
        "MongoDB": ["mongodb", "mongo"],
        "Redis": ["redis"],
        "SQLite": ["sqlite", "sqlite3"],
        "Cassandra": ["cassandra", "apache cassandra"],
        "DynamoDB": ["dynamodb", "aws dynamodb"],
        "Elasticsearch": ["elasticsearch", "elastic search", "elk"],
        "SQLAlchemy": ["sqlalchemy"],
        "Prisma": ["prisma", "prisma orm"],
        "Neo4j": ["neo4j", "graph database"]
    },
    "Cloud & DevOps": {
        "AWS": ["aws", "amazon web services", "ec2", "s3", "lambda", "ecs", "eks"],
        "Google Cloud (GCP)": ["gcp", "google cloud", "google cloud platform", "bigquery", "cloud run", "gke"],
        "Microsoft Azure": ["azure", "microsoft azure", "azure devops"],
        "Docker": ["docker", "dockerfile", "containerization", "containers"],
        "Kubernetes": ["kubernetes", "k8s", "helm"],
        "Terraform": ["terraform", "iac", "infrastructure as code"],
        "CI/CD": ["ci/cd", "continuous integration", "github actions", "gitlab ci", "jenkins", "circleci"],
        "Linux": ["linux", "ubuntu", "debian", "centos", "redhat", "unix"],
        "Nginx": ["nginx"],
        "Ansible": ["ansible"],
        "Prometheus & Grafana": ["prometheus", "grafana", "monitoring", "observability"]
    },
    "AI, ML & Data Science": {
        "Machine Learning": ["machine learning", "ml", "statistical learning"],
        "Deep Learning": ["deep learning", "neural networks", "dl"],
        "PyTorch": ["pytorch", "torch"],
        "TensorFlow": ["tensorflow", "keras"],
        "Scikit-Learn": ["scikit-learn", "sklearn"],
        "Pandas": ["pandas"],
        "NumPy": ["numpy"],
        "NLP": ["nlp", "natural language processing", "spacy", "nltk", "transformers", "huggingface"],
        "Large Language Models (LLM)": ["llm", "large language models", "gemini", "gpt", "openai", "claude", "langchain", "llamaindex", "rag"],
        "Computer Vision": ["computer vision", "opencv", "yolo", "image processing"],
        "Data Engineering": ["data engineering", "etl", "data pipelines", "spark", "apache spark", "airflow"],
        "BigQuery": ["bigquery", "snowflake", "databricks"]
    },
    "Testing, Tools & Methodologies": {
        "Git": ["git", "github", "gitlab", "version control"],
        "Pytest": ["pytest", "unittest"],
        "Jest": ["jest", "mocha", "cypress", "playwright", "selenium"],
        "Agile/Scrum": ["agile", "scrum", "kanban", "jira", "sprint"],
        "Unit Testing": ["unit testing", "test driven development", "tdd", "integration testing"],
        "System Design": ["system design", "software architecture", "scalability", "high availability"]
    },
    "Soft Skills & Leadership": {
        "Team Leadership": ["leadership", "team lead", "mentoring", "tech lead"],
        "Communication": ["communication", "cross-functional", "stakeholder management"],
        "Problem Solving": ["problem solving", "analytical thinking", "critical thinking"],
        "Project Management": ["project management", "product management", "scrum master"]
    }
}

# Inverted mapping for fast canonical lookup: alias -> canonical name
ALIAS_TO_CANONICAL: Dict[str, Tuple[str, str]] = {}
for category, skills in SKILL_TAXONOMY.items():
    for canonical_name, aliases in skills.items():
        for alias in aliases:
            ALIAS_TO_CANONICAL[alias.lower()] = (canonical_name, category)


class SkillExtractor:
    """Intelligent taxonomy-based skill extraction with alias normalization and category grouping."""

    def __init__(self):
        # Build optimized regex patterns for all skills
        # Sort patterns by length descending so multi-word skills match first (e.g. "large language models" before "models")
        sorted_aliases = sorted(ALIAS_TO_CANONICAL.keys(), key=len, reverse=True)
        # Escape special chars except words/spaces/dots/plus/hashes
        escaped_aliases = [re.escape(alias) for alias in sorted_aliases]
        # Match word boundaries or punctuation boundaries (handling c++, .net, etc.)
        pattern_str = r'(?<![a-zA-Z0-9_#+])(' + '|'.join(escaped_aliases) + r')(?![a-zA-Z0-9_#+])'
        self.pattern = re.compile(pattern_str, re.IGNORECASE)

    def extract_skills(self, text: str) -> List[str]:
        """Extract a deduplicated list of canonical skill names found in text."""
        if not text:
            return []

        cleaned_text = " " + text.lower() + " "
        matches = self.pattern.findall(cleaned_text)

        extracted_canonicals: Set[str] = set()
        for match in matches:
            match_lower = match.lower().strip()
            if match_lower in ALIAS_TO_CANONICAL:
                canonical, _ = ALIAS_TO_CANONICAL[match_lower]
                extracted_canonicals.add(canonical)

        return sorted(list(extracted_canonicals))

    def extract_skills_with_categories(self, text: str) -> Dict[str, List[str]]:
        """Extract skills grouped by category."""
        if not text:
            return {}

        cleaned_text = " " + text.lower() + " "
        matches = self.pattern.findall(cleaned_text)

        grouped: Dict[str, Set[str]] = {}
        for match in matches:
            match_lower = match.lower().strip()
            if match_lower in ALIAS_TO_CANONICAL:
                canonical, category = ALIAS_TO_CANONICAL[match_lower]
                if category not in grouped:
                    grouped[category] = set()
                grouped[category].add(canonical)

        return {cat: sorted(list(skills)) for cat, skills in grouped.items()}


# Global instance
skill_extractor = SkillExtractor()

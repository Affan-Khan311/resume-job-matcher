
"""
Curated dataset: Job roles and their related skills/keywords.
Includes both technology and non-technology fields.
This can be replaced with a CSV file or database in the future.
"""

JOB_ROLES = {
    # ---------------- Technology ----------------
    "Data Scientist": [
        "python", "machine learning", "deep learning", "pandas", "numpy",
        "scikit-learn", "tensorflow", "pytorch", "sql", "statistics",
        "data analysis", "data visualization", "matplotlib", "seaborn",
        "jupyter", "regression", "classification", "nlp", "r programming",
        "artificial intelligence", "chatbot", "chatbot development",
        "ai", "data science", "neural network", "large language model", "llm"
    ],
    "Web Developer": [
        "html", "css", "javascript", "react", "angular", "vue", "node.js",
        "express", "php", "django", "flask", "rest api", "mongodb",
        "mysql", "bootstrap", "typescript", "next.js", "web development",
        "wordpress", "wordpress development", "web design", "cms"
    ],
    "Mobile App Developer": [
        "android", "kotlin", "java", "swift", "ios", "flutter", "dart",
        "react native", "xcode", "android studio", "mobile development",
        "firebase", "app development"
    ],
    "Software Engineer": [
        "java", "c++", "c#", "python", "data structures", "algorithms",
        "system design", "git", "oop", "software development", "agile",
        "scrum", "microservices", "api development", "debugging"
    ],
    "DevOps Engineer": [
        "docker", "kubernetes", "aws", "azure", "gcp", "ci/cd", "jenkins",
        "terraform", "ansible", "linux", "bash scripting", "devops",
        "cloud computing", "monitoring", "nginx"
    ],
    "UI/UX Designer": [
        "figma", "adobe xd", "sketch", "photoshop", "illustrator",
        "wireframing", "prototyping", "user research", "ui design",
        "ux design", "design thinking", "usability testing"
    ],
    "Network Engineer": [
        "networking", "cisco", "ccna", "tcp/ip", "routing", "switching",
        "firewall", "vpn", "network security", "lan", "wan", "troubleshooting"
    ],
    "Cybersecurity Analyst": [
        "cybersecurity", "penetration testing", "network security",
        "vulnerability assessment", "siem", "incident response",
        "ethical hacking", "security audit", "firewall", "encryption"
    ],

    # ---------------- Business / Office ----------------
    "Digital Marketing Specialist": [
        "seo", "sem", "google ads", "social media marketing", "content marketing",
        "email marketing", "google analytics", "facebook ads", "marketing strategy",
        "copywriting", "brand management"
    ],
    "Business Analyst": [
        "requirements gathering", "business analysis", "sql", "excel",
        "power bi", "tableau", "stakeholder management", "process improvement",
        "data analysis", "documentation", "agile", "jira"
    ],
    "Accountant / Finance": [
        "accounting", "bookkeeping", "quickbooks", "financial reporting",
        "taxation", "audit", "excel", "accounts payable", "accounts receivable",
        "reconciliation", "budgeting", "financial analysis",
        "general ledger", "accounts finalization"
    ],
    "Human Resources (HR)": [
        "recruitment", "talent acquisition", "onboarding", "hr policies",
        "employee relations", "payroll", "performance management",
        "hris", "hr management", "interviewing", "compensation and benefits"
    ],
    "Sales Executive": [
        "sales", "lead generation", "cold calling", "negotiation",
        "crm", "salesforce", "client relationship management",
        "target achievement", "b2b sales", "b2c sales", "business development"
    ],
    "Customer Service Representative": [
        "customer service", "customer support", "call center",
        "complaint resolution", "communication skills", "crm",
        "helpdesk", "client handling", "problem solving"
    ],
    "Administrative Assistant": [
        "office administration", "scheduling", "data entry",
        "ms office", "microsoft excel", "microsoft word", "email management",
        "record keeping", "filing", "correspondence"
    ],
    "Project Manager": [
        "project management", "pmp", "scrum", "agile", "risk management",
        "budgeting", "stakeholder management", "gantt chart", "ms project",
        "team leadership", "planning"
    ],
    "Content Writer": [
        "content writing", "copywriting", "blogging", "article writing",
        "seo writing", "proofreading", "editing", "creative writing",
        "technical writing", "storytelling"
    ],
    "Graphic Designer": [
        "photoshop", "illustrator", "corel draw", "canva", "graphic design",
        "branding", "logo design", "typography", "layout design",
        "adobe creative suite", "print design"
    ],

    # ---------------- Education ----------------
    "Teacher / Educator": [
        "teaching", "lesson planning", "classroom management", "curriculum development",
        "student assessment", "tutoring", "instruction", "education",
        "mentoring", "grading", "pedagogy"
    ],
    "Academic Researcher": [
        "research", "academic writing", "literature review", "data collection",
        "thesis", "publication", "research methodology", "citation",
        "peer review"
    ],

    # ---------------- Healthcare ----------------
    "Registered Nurse": [
        "nursing", "patient care", "clinical care", "vital signs",
        "medication administration", "cpr", "first aid", "healthcare",
        "hospital", "patient assessment"
    ],
    "Medical Doctor / Physician": [
        "diagnosis", "treatment planning", "patient consultation",
        "clinical examination", "prescriptions", "surgery",
        "healthcare", "clinical practice", "medical practitioner"
    ],
    "Pharmacist": [
        "pharmacy", "medication dispensing", "drug interactions",
        "prescription verification", "pharmaceutical", "clinical pharmacy",
        "patient counseling"
    ],

    # ---------------- Engineering (non-software) ----------------
    "Civil Engineer": [
        "civil engineering", "autocad", "structural design", "construction management",
        "site supervision", "surveying", "project estimation", "building codes",
        "concrete", "revit"
    ],
    "Mechanical Engineer": [
        "mechanical engineering", "solidworks", "autocad", "cad design",
        "manufacturing", "product design", "thermodynamics", "hvac",
        "cnc", "quality control"
    ],
    "Electrical Engineer": [
        "electrical engineering", "circuit design", "power systems",
        "plc programming", "electrical wiring", "autocad electrical",
        "control systems", "electronics"
    ],

    # ---------------- Hospitality / Retail ----------------
    "Hospitality / Hotel Management": [
        "hospitality", "hotel management", "guest services", "front desk",
        "housekeeping", "food and beverage", "event management", "reservation"
    ],
    "Retail / Store Manager": [
        "retail management", "inventory management", "merchandising",
        "point of sale", "pos systems", "store operations", "sales target",
        "staff supervision"
    ],

    # ---------------- Skilled Trades / Others ----------------
    "Logistics / Supply Chain": [
        "logistics", "supply chain management", "inventory control",
        "warehouse management", "procurement", "shipping", "distribution",
        "erp", "vendor management"
    ],
    "Legal / Paralegal": [
        "legal research", "contract drafting", "litigation support",
        "paralegal", "legal documentation", "compliance", "case management",
        "legal writing"
    ],
}

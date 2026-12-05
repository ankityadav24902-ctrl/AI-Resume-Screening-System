LEARNING_PATHS: dict[str, dict] = {
    "python": {
        "why": "Core language for AI, data science, and backend roles.",
        "resources": [
            {"title": "Python Official Tutorial", "url": "https://docs.python.org/3/tutorial/"},
            {"title": "freeCodeCamp Python", "url": "https://www.freecodecamp.org/learn/scientific-computing-with-python/"},
        ],
    },
    "machine learning": {
        "why": "Required for most AI/ML and data science job descriptions.",
        "resources": [
            {"title": "Google Machine Learning Crash Course", "url": "https://developers.google.com/machine-learning/crash-course"},
            {"title": "scikit-learn User Guide", "url": "https://scikit-learn.org/stable/user_guide.html"},
        ],
    },
    "sql": {
        "why": "Almost every analytics and backend role expects SQL.",
        "resources": [
            {"title": "SQLBolt", "url": "https://sqlbolt.com/"},
            {"title": "Mode SQL Tutorial", "url": "https://mode.com/sql-tutorial/"},
        ],
    },
    "javascript": {
        "why": "Foundation of modern web development.",
        "resources": [
            {"title": "MDN JavaScript Guide", "url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide"},
            {"title": "javascript.info", "url": "https://javascript.info/"},
        ],
    },
    "react": {
        "why": "Most in-demand frontend library in product companies.",
        "resources": [
            {"title": "React Official Docs", "url": "https://react.dev/learn"},
        ],
    },
    "aws": {
        "why": "Cloud skills raise salary bands for backend and DevOps roles.",
        "resources": [
            {"title": "AWS Skill Builder", "url": "https://skillbuilder.aws/"},
        ],
    },
    "docker": {
        "why": "Standard for packaging and deploying applications.",
        "resources": [
            {"title": "Docker Get Started", "url": "https://docs.docker.com/get-started/"},
        ],
    },
    "nlp": {
        "why": "Directly used in resume matching, chatbots, and search.",
        "resources": [
            {"title": "Hugging Face NLP Course", "url": "https://huggingface.co/learn/nlp-course"},
        ],
    },
    "deep learning": {
        "why": "Needed for computer vision, speech, and advanced ML roles.",
        "resources": [
            {"title": "DeepLearning.AI Specialization overview", "url": "https://www.deeplearning.ai/"},
        ],
    },
    "power bi": {
        "why": "Popular BI tool for analyst roles in India.",
        "resources": [
            {"title": "Microsoft Power BI Learn", "url": "https://learn.microsoft.com/power-bi/"},
        ],
    },
    "communication": {
        "why": "Interview and client-facing roles weigh this heavily.",
        "resources": [
            {"title": "Toastmasters public speaking basics", "url": "https://www.toastmasters.org/resources"},
        ],
    },
    "git": {
        "why": "Version control is expected in every engineering team.",
        "resources": [
            {"title": "Git Handbook", "url": "https://guides.github.com/introduction/git-handbook/"},
        ],
    },
}


def guidance_for(missing_skills: list[str]) -> list[dict]:
    items = []
    for skill in missing_skills:
        meta = LEARNING_PATHS.get(skill, {
            "why": f"Listed as a required skill for this vacancy.",
            "resources": [{"title": f"Search tutorials for {skill}", "url": f"https://www.google.com/search?q={skill}+tutorial"}],
        })
        items.append({"skill": skill, **meta})
    return items

# JobLens AI — AI Based Job Recommendation System

Major project for **B.Tech CSE–AIML**, NIIST Bhopal (RGPV), matching **Ankit_Synopsis.pdf**: *AI Based Job Recommendation System*.

**Team:** Ankit Kumar Yadav, Ankit Singh, Triloki Nath, Yuvraj Singh  
**Guide:** Prof. Neelam Bisen

## Synopsis coverage

| Synopsis module | Implementation |
| --- | --- |
| User profile | Education, skills, experience, salary, location, employment type |
| Resume upload | PDF / DOCX / TXT, section parse, implicit skills, ATS hygiene |
| Job dataset | 60+ Indian-market listings, admin add/import CSV |
| Text preprocessing | Lowercase, stopwords, light stemming, synonym expansion |
| TF-IDF + cosine | scikit-learn `TfidfVectorizer` + `cosine_similarity` |
| Ranking + filters | Hybrid rank, category/location/level/remote/min-score |
| Skill-gap | Matched vs missing skills + learning resources |
| Evaluation | Precision@K, recall, F1, nDCG, MAP, recommendation log |

## Advanced features (beyond the minimum prototype)

- **LSA (TruncatedSVD)** for latent semantic matching (synopsis limitation of TF-IDF)
- **BM25** retrieval alongside cosine similarity
- **Hybrid ranking** with tunable weights (viva demo)
- **Collaborative boost** from saves/applies of similar users
- **Ranking lab** — TF-IDF vs LSA vs BM25 vs skill vs hybrid
- **Fairness report** — job-related signals only; no gender/race/age
- **Market insights** — skill demand and salary bands from the dataset
- **Cover letter + interview pack** generated from the job description
- **Application tracker** and job compare
- **Career ladders** and implicit skill inference

## Run

```bash
python -m pip install -r requirements.txt
python run.py
```

Open http://127.0.0.1:5000

| Account | Email | Password |
| --- | --- | --- |
| Demo (AIML) | `demo@joblens.ai` | `Demo@123` |
| Demo (Web) | `riya@joblens.ai` | `Demo@123` |
| Admin | `admin@joblens.ai` | `Admin@123` |

Sample resume: `data/sample_resume.txt`  
Sample job CSV: `data/jobs_import_sample.csv`

```bash
python -m pytest tests -q
```

## Stack (as specified)

Python · Flask · scikit-learn · Pandas/NumPy · SQLite · HTML/CSS/JavaScript

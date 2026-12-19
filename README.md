# Swiggy-care-copilot





\## Overview



A Python system for a food-delivery care team. It predicts which orders are likely to end in a refund, routes support tickets, answers policy questions from a handbook, and serves everything through an API. All data is synthetic, made by src/generate\_data.py. The project has six Parts (A to F). Part A prepares the data.



\## Setup



1\. Install Python and Git.

2\. Clone the repository and open its folder.

3\. Create and activate a virtual environment:

&#x20;       py -m venv venv

&#x20;       venv\\Scripts\\activate

4\. Install the pinned libraries:

&#x20;       pip install -r requirements.txt

5\. Download the NLTK word list used in the text report:

&#x20;       python -c "import nltk; nltk.download('wordnet')"

6.Check the installation:

&#x20;       python -c "import pandas, sklearn, xgboost, torch, sentence\_transformers; print('ok')"



Notes:

\- The first run of any script that embeds text downloads the

&#x20; all-MiniLM-L6-v2 sentence model (about 90 MB) once from the public

&#x20; Hugging Face hub. It is then cached and runs locally.



\## How to reproduce



Run these from the repository root, in this order:



&#x20;       python src\\generate\_data.py

&#x20;       python make\_audit.py

&#x20;       python make\_eda.py

&#x20;       python make\_clean.py

&#x20;       python make\_features.py

&#x20;       python explore\_k.py

&#x20;       python make\_segments.py

&#x20;       python run\_baseline.py

&#x20;       python run\_ensembles.py

&#x20;       python run\_confusions.py

&#x20;       python run\_tuning.py

&#x20;       python run\_threshold.py

&#x20;       python run\_interpret.py

&#x20;       python run\_fairness.py

&#x20;       python check\_predict.py

&#x09;python make\_text\_report.py

&#x09;python make\_tfidf\_report.py

&#x09;python train\_tickets.py

&#x09;python train\_mlp.py

&#x09;python compare\_tickets.py



Outputs: data/raw/ holds the generated files (never edited), data/processed/ holds orders\_clean.csv and orders\_features.csv, and docs/ holds the reports.



The scripts print their tables and save drafts to docs/\_\*\_draft.md; the final reports in docs/ hold these tables plus the written analysis.



\## Repository layout



&#x20;README.md, requirements.txt, .gitignore

&#x20;       data/

&#x20;           raw/            orders.csv, tickets.csv, policies.md (generator output, never edited)

&#x20;           processed/      orders\_clean.csv, orders\_features.csv, orders\_model.csv,

&#x20;                           customer\_segments.csv, risk\_scores.csv

&#x20;       src/                reusable code

&#x20;           generate\_data.py   synthetic data generator (unchanged from the brief)

&#x20;           data.py            read\_orders, read\_tickets, audit\_orders, clean\_orders

&#x20;           features.py        build\_features

&#x20;           segments.py        customer table, K search, fit\_segments, segment\_profile

&#x20;           train.py           load\_model\_data, split\_data, evaluate

&#x20;           predict.py         RISK\_THRESHOLD, load\_model, predict\_one, predict\_batch

&#x20;           text.py            clean\_text, preprocess, tfidf\_manual, embeddings,

&#x20;                              TicketMLP, classify\_ticket

&#x20;           rag.py             policy chunkers (Part D, in progress)

&#x20;       models/             model\_v1.pkl, model\_v2.pkl, segmenter.pkl, model\_registry.md,

&#x20;                           ticket\_tfidf\_v1.pkl, ticket\_mlp\_v1.pt

&#x20;       docs/               data\_audit.md, eda\_findings.md, modelling\_report.md,

&#x20;                           text\_report.md, rag\_report.md

&#x20;       notebooks/          optional exploration (not graded)



Scripts in the repository root (each prints its tables):

\- Part A: make\_audit.py, make\_eda.py, make\_clean.py, make\_features.py, test\_audit.py

\- Part B: explore\_k.py, make\_segments.py, run\_baseline.py, run\_ensembles.py,

&#x20; run\_confusions.py, run\_tuning.py, run\_threshold.py, run\_interpret.py,

&#x20; run\_fairness.py, check\_predict.py

\- Part C: make\_text\_report.py, make\_tfidf\_report.py, train\_tickets.py,

&#x20; train\_mlp.py, compare\_tickets.py

\- Part D: make\_rag\_chunks.py





\## Versions used

\- Python 3.13.14

\- NumPy 2.5.5

\- pandas 3.1.2

\- Scikit-learn 1.10.0

\- Joblib 1.6.0

\- Xgboost 3.4.1

\- nltk==3.10.4

\- torch==2.16.0

\- sentence-transformers==6.3.0

\- Raw orders: 4080 rows, 21 columns, 80 duplicates


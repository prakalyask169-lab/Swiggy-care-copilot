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



Run from the repository root, in this order:



&#x20;       python src\\generate\_data.py



Part A (data audit, cleaning, features):



&#x20;       python make\_audit.py

&#x20;       python make\_eda.py

&#x20;       python make\_clean.py

&#x20;       python make\_features.py



Part B (segments and refund-risk model):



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



Part C (ticket classification):



&#x20;       python make\_text\_report.py

&#x20;       python make\_tfidf\_report.py

&#x20;       python train\_tickets.py

&#x20;       python train\_mlp.py

&#x20;       python compare\_tickets.py



Part D (policy retrieval and RAG):



&#x20;       python make\_rag\_chunks.py

&#x20;       python make\_rag\_embed.py

&#x20;       python make\_rag\_store.py

&#x20;       python evaluate\_retrieval.py

&#x20;       python make\_llm\_demo.py

&#x20;       python check\_hallucination.py



Part E (care agent):



&#x20;       python check\_tools.py

&#x20;       python check\_agent.py

&#x20;       python run\_session.py



Each script prints its tables. The reports in docs/ contain those tables plus written explanations that were added by hand, so do not re-run a script over a committed report if you want to keep the written parts.





\## Repository layout



&#x20;README.md, requirements.txt, .gitignore

&#x20;       data/raw/        generated files (never edited)

&#x20;       data/processed/  cleaned data, features, segments, policy\_chunks.json

&#x20;       src/             reusable code (data, features, segments, train,

&#x20;                        predict, text, rag, llm, tools, memory, agent)

&#x20;       models/          saved models and model\_registry.md

&#x20;       prompts/         system\_prompt.md (static part of the RAG prompt)

&#x20;       docs/            written reports

&#x20;       notebooks/       optional exploration



Scripts in the repository root (each prints its tables):

\- Part A: make\_audit.py, make\_eda.py, make\_clean.py, make\_features.py, test\_audit.py

\- Part B: explore\_k.py, make\_segments.py, run\_baseline.py, run\_ensembles.py,

&#x20; run\_confusions.py, run\_tuning.py, run\_threshold.py, run\_interpret.py, run\_fairness.py, check\_predict.py

\- Part C: make\_text\_report.py, make\_tfidf\_report.py, train\_tickets.py, train\_mlp.py, compare\_tickets.py

\- Part D: make\_rag\_chunks.py, make\_rag\_embed.py, make\_rag\_store.py, evaluate\_retrieval.py, make\_llm\_demo.py, check\_hallucination.py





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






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



Outputs: data/raw/ holds the generated files (never edited), data/processed/ holds orders\_clean.csv and orders\_features.csv, and docs/ holds the reports.



\## Repository layout

\- data/raw/: orders.csv, tickets.csv, policies.md (generator output)

\- data/processed/: cleaned and feature tables

\- src/: reusable code (generate\_data.py, data.py, features.py)

\- docs/: reports (data\_audit.md, eda\_findings.md)

\- make\_\*.py: scripts that produce the reports and processed files

\- models/, prompts/, notebooks/: filled in by later Parts

\-run\_confusions.py: confusion matrices for the three models (Part B, task 4)



\## Versions used

\- Python 3.13.14

\- NumPy 2.5.5

\- pandas 3.1.2

\- Scikit-learn 1.10.0

\- Joblib 1.6.0

\- Xgboost 3.4.1

\- Raw orders: 4080 rows, 21 columns, 80 duplicates


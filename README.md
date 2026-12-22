# Swiggy-care-copilot





#### \## Overview



A Python system for a food-delivery care team. It predicts which orders are likely to end in a refund, routes support tickets, answers policy questions from a handbook, and serves everything through an API. All data is synthetic, made by src/generate\_data.py. The project has six Parts (A to F). Part A prepares the data.



#### \## Setup



1\. Install Python and Git.

2\. Clone the repository and open its folder.

3\. Create and activate a virtual environment:

&#x20;       py -m venv venv

&#x20;       venv\\Scripts\\activate

4\. Install the pinned libraries (this includes PyTorch, a large download):

&#x20;       pip install -r requirements.txt

5\. Download the NLTK word list used in the text report:

&#x20;       python -c "import nltk; nltk.download('wordnet')"

6.Check the installation:

&#x20;              python -c "import pandas, sklearn, xgboost, torch, sentence\_transformers, fastapi; print('ok')"



Notes:

\- The first run of any script that embeds text downloads the all-MiniLM-L6-v2 sentence model (about 90 MB) once from the public Hugging Face hub. It is then cached and runs locally.

\-Everything runs on a laptop CPU. The language model in Parts D to F is a mock function written in plain Python, so no external service is called.



#### \## How to reproduce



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



Part F (API):

&#x20;Start the server in one terminal:



&#x20;       python -m uvicorn app:app --port 8000



then, in a second terminal while the server runs:



&#x20;       python make\_api\_log.py



Stop the server with Ctrl+C, then run:



&#x20;       python time\_predictions.py





Each script prints its tables. The reports in docs/ contain those tables plus written explanations that were added by hand, so do not re-run a script over a committed report if you want to keep the written parts.





#### \## Repository layout



&#x20;README.md, requirements.txt, .gitignore

&#x20;       app.py           FastAPI application (Part F)

&#x20;       data/raw/        generated files (never edited)

&#x20;       data/processed/  cleaned data, features, segments, policy\_chunks.json

&#x20;       src/             reusable code (data, features, segments, train,

&#x20;                        predict, text, rag, llm, tools, memory, agent)

&#x20;       models/          saved models and model\_registry.md

&#x20;       prompts/         system\_prompt.md (static part of the RAG prompt)

&#x20;       docs/            written reports(data\_audit, eda\_findings, modelling\_report,

&#x20;                        text\_report, rag\_report, agent\_report, api\_log)

&#x20;       notebooks/       optional exploration



Scripts in the repository root (each prints its tables):

\- Part A: make\_audit.py, make\_eda.py, make\_clean.py, make\_features.py, test\_audit.py

\- Part B: explore\_k.py, make\_segments.py, run\_baseline.py, run\_ensembles.py,

&#x20; run\_confusions.py, run\_tuning.py, run\_threshold.py, run\_interpret.py, run\_fairness.py, check\_predict.py

\- Part C: make\_text\_report.py, make\_tfidf\_report.py, train\_tickets.py, train\_mlp.py, compare\_tickets.py

\- Part D: make\_rag\_chunks.py, make\_rag\_embed.py, make\_rag\_store.py, evaluate\_retrieval.py, make\_llm\_demo.py, check\_hallucination.py

\- Part E: check\_tools.py, check\_agent.py, run\_session.py, check\_memory.py

\- Part F: make\_api\_log.py (needs the server running), time\_predictions.py



#### \## Versions used

\- Python 3.13.14

\- NumPy 2.5.5

\- pandas 3.1.2

\- Scikit-learn 1.10.0

\- Joblib 1.6.0

\- Xgboost 3.4.1

\- nltk==3.10.4

\- torch==2.16.0

\- sentence-transformers==6.3.0

\- fastapi==0.168.3

\- uvicorn==0.58.0

\- pydantic==2.14.4

\- Raw orders: 4080 rows, 21 columns, 80 duplicates





#### \## Results summary

All numbers are copied from the reports in docs/. The scripts that produce them are listed under "How to reproduce".



| Part | What | Metric | Value |

|---|---|---|---|

| B | Champion XGBoost (model\_v2), test set | ROC AUC (5-fold CV mean) | 0.7896 (0.7759) |

| B | Champion at RISK\_THRESHOLD 0.2 | precision, recall, F1 | 0.39, 0.4588, 0.4216 |

| B | Untuned baseline logistic regression (model\_v1) | test ROC AUC, F1 at 0.5 | 0.7908, 0.3429 |

| C | TF-IDF + logistic regression | macro-F1 | 0.95 |

| C | Sentence embeddings + PyTorch network (used for routing) | macro-F1 | 0.9779 |

| D | Semantic retrieval, section chunks | hit@1, hit@3 | 10/12 (83.3%), 11/12 (91.7%) |

| D | Semantic retrieval, fixed-size chunks | hit@1, hit@3 | 10/12 (83.3%), 11/12 (91.7%) |

| D | Keyword baseline | hit@1, hit@3 | 5/12 (41.7%), 6/12 (50.0%) |

| E | Agent scenarios | match the expected value | 8 of 8 |

| F | predict\_one against predict\_batch | time per order | 10.916 ms against 0.0117 ms |





#### \## Model card

Intended use: to help care managers choose which orders to check proactively before the customer complains (refund-risk flag), to route tickets to the right queue, and to answer policy questions with the policy that applies. It is not meant to deny refunds, penalise customers or decide compensation outside policy P01.



Data: all data is synthetic, produced by src/generate\_data.py with a fixed seed (4,000 unique orders, 1,048 customers, 900 tickets, 12 policies). It imitates the structure of a food-delivery care operation. No real customer information is used, so the results say nothing about real performance.



Metrics: the champion (XGBoost) has a test ROC AUC of 0.7896. At the chosen threshold of 0.2 it has precision 0.39, recall 0.4588 and F1 0.4216, with a total cost of INR 6435 on the test set against INR 8055 at 0.5. The ticket classifier has a macro-F1 of 0.9779. Policy retrieval has hit@1 of 10/12.



Fairness findings (city tier, test set, threshold 0.2): Metro has 634 orders and 67 refunds, Tier-2 has 166 orders and 18 refunds. The share predicted risky is 0.1104 for Metro and 0.1807 for Tier-2 (gap 0.0703). Recall is 0.4328 against 0.5556 (gap 0.1227) and precision is 0.4143 against 0.3333 (gap 0.081). I consider the parity and precision gaps acceptable and the recall gap borderline. With only 18 Tier-2 refunds the gaps are indicative only. The mitigation I would try is a separate threshold per city tier.



Known limitations: synthetic data only; the test set has only 800 orders; the champion catches under half of real refunds at the chosen threshold; the threshold and the ticket classifier were chosen using the test set; segment and cleaning statistics were computed on all rows (a known simplification); two of the twelve policy questions retrieve the wrong policy; mock\_llm only repeats the first retrieved chunk; ticket classification mostly fails when a ticket contains a second complaint; agent sessions are kept in memory and are lost when the server restarts.



Human-oversight rule: a person must review and approve every refund, every compensation beyond what policy P01 gives, and every account change. The risk flag only decides which orders a person looks at first; it never denies a refund by itself.







#### \## Monitoring and retraining

Signals to watch after deployment, each with a concrete trigger:

1\. Refund rate. The training refund rate is 10.675%. Trigger: the weekly refund rate is more than 3 percentage points away from 10.7% (below 7.7% or above 13.7%) for two weeks in a row. Action: retrain the refund-risk model.

2\. Distribution of delivery delays. Delay features are the strongest predictors. Trigger: the share of orders with delay\_min of 30 or more changes by more than 25% against the training period, or the population stability index of delay\_min is above 0.2, for two weeks in a row. Action: retrain the refund-risk model.

3\. Ticket category mix. The training mix is 150 tickets (16.7%) per category. Trigger: any category's weekly share moves by more than 10 percentage points from its training share, or the macro-F1 on 100 newly labelled tickets falls below 0.85. Action: retrain the ticket classifier.

4\. Model quality on known outcomes. Trigger: ROC AUC on the previous month's orders (refund outcome now known) falls below 0.70, against 0.79 on the test set. Action: retrain the refund-risk model.

5\. Policy handbook changes. Trigger: any edit to the handbook, or more than 15% of questions in a week answered with "No policy found". Action: rebuild the chunk store and re-check hit@1 (no model retraining is needed).







#### \## Versioning

Under Git: all code (src/, app.py and the scripts), prompts/system\_prompt.md, requirements.txt, the README, the reports in docs/ and models/model\_registry.md. In this project the small synthetic data files and the model files are also committed, because the data is reproducible from a fixed seed and is small.



Under a data-and-model version control system such as DVC: the raw and processed data, the trained models (models/\*.pkl and \*.pt) and the stored policy vectors. These files are large or change often and Git cannot track their changes well. Git would then keep only small pointer files that name the exact data and model versions.



A model trained on one data version cannot be reproduced from code alone because the code only says how to train. The result also depends on the exact rows, the cleaning and the train/test split, the library versions and the random seeds. The same code on different data gives a different model. This is why models/model\_registry.md records, for each model, its training data file, model type, hyperparameters, metrics and date.







#### \## Responsible AI checklist

1\. Data representativeness: not met. The data is synthetic and cannot show whether real customers are represented. The generator's structure is described in docs/eda\_findings.md and in the Model card.

2\. Missing data and outliers handled: met. See docs/data\_audit.md (median imputation, outliers flagged with the IQR rule and kept).

3\. Bias evaluated on all groups: met for city tier (Metro and Tier-2), see docs/modelling\_report.md, Part B task 8. Not evaluated for other attributes such as membership level or age.

4\. Stability under cross-validation: met. 5-fold cross-validation with mean and standard deviation for every model is in docs/modelling\_report.md, Part B tasks 4 and 5.

5\. Explainability: met. L1/L2 coefficients and impurity and permutation importance are in docs/modelling\_report.md, task 7, and every agent answer cites a policy ID and has a trace (docs/agent\_report.md).

6\. Privacy: met for this project. No real customer data is used, the repository holds no keys or tokens, and agent sessions are kept only in memory.

7\. Human oversight for high-risk decisions: met. See the human-oversight rule in the Model card. The API returns only a probability and a flag.

8\. Continuous monitoring: not met. The monitoring plan is written above, but nothing is deployed and no monitoring code exists.






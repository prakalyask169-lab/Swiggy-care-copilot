## PART C:

# TEXT REPORT



#### Task 1: Text cleaning

#### 

###### Tokens that are not lowercase letters only (all 900 tickets): 0

|original ticket|clean\_text|preprocess (stemmed)|
|-|-|-|
|incomplete order delivered, the raita is absent https://help.example.com/t/6474|incomplete order delivered the raita is absent|incomplet order deliv raita absent|
|kyc verification is stuck and I cannot continue @support #worstservice|kyc verification is stuck and i cannot continue|kyc verif stuck continu|
|how many more days will the refund take to reflect, also why is my dinner so delayed, please help order #ORD003456|how many more days will the refund take to reflect also why is my dinner so delayed please help order|day refund reflect dinner delay help order|
|GOT PANEER INSTEAD OF CHICKEN, WRONG ITEM DELIVERED, THIS IS URGENT|got paneer instead of chicken wrong item delivered this is urgent|got paneer instead chicken wrong item deliv urgent|
|I was promised a refund but nothing has come back to my account, very disappointed!!!|i was promised a refund but nothing has come back to my account very disappointed|promis refund come account disappoint|

Words where stemming and lemmatization differ (most frequent):

|word|count|stem (chosen)|lemma|
|-|-|-|-|
|received|86|receiv|received|
|solution|83|solut|solution|
|delivery|83|deliveri|delivery|
|kindly|78|kindli|kindly|
|resolve|78|resolv|resolve|
|thanks|76|thank|thanks|
|waiting|72|wait|waiting|
|disappointed|71|disappoint|disappointed|
|minutes|69|minut|minute|
|promised|54|promis|promised|
|||||





Chosen technique: stemming (Porter). After clean\_text, none of the 900 tickets contains a web address, mention, hashtag, order reference, punctuation or digit (0 offending tokens).



Words where lemmatization would give a different result than stemming: received (stem "receiv", lemma "received"), delivery (stem "deliveri", lemma "delivery"), minutes (stem "minut", lemma "minute"), waiting (stem "wait", lemma "waiting"), promised (stem "promis", lemma "promised").



Why stemming suits care routing: tickets are short, informal and full of word variants such as delayed, delays and delaying, so stemming merges them into one feature without needing grammar tags. Routing needs the topic of the ticket, not readable words, so stems that are not real words (such as "deliveri") do not matter, and stemming is fast.









#### Task 2 and 3: Bag of Words, TF-IDF and class balance



Vocabulary size: 170

|matrix|shape|zero cells %|
|-|-|-|
|Bag of Words|(900, 170)|96.09|
|TF-IDF|(900, 170)|96.09|

Ticket chosen: row 0: I was promised a refund but nothing has come back to my account, very disappointed!!!
Preprocessed tokens: promis refund come account disappoint

Term: refund
tf = count / total terms = 1 / 5 = 0.2
idf = ln(total documents / documents containing the term) = ln(900 / 129) = 1.942582
tf-idf = tf x idf = 0.388516
tfidf\_manual output = 0.388516

Five highest-scoring terms of this ticket (tfidf\_manual):

* come: 0.716704
* promis: 0.562682
* account: 0.522548
* disappoint: 0.507943
* refund: 0.388516

Class balance (tickets per category):

|category|tickets|
|-|-|
|refund\_status|150|
|wrong\_or\_missing\_item|150|
|payment\_failure|150|
|late\_delivery|150|
|app\_or\_account|150|
|food\_quality|150|



Note: the TF-IDF matrix has the same zero cells as the Bag of Words matrix, because both give a non-zero value exactly where a term appears. tfidf\_manual uses the plain formulas of the brief (natural logarithm). scikit-learn's TfidfVectorizer uses a smoothed idf and normalises each row, so its numbers are different, which is why the manual function is used only for the worked example.











#### Task 4: Classifier 1, TF-IDF with logistic regression



Split: 720 training and 180 test tickets (80/20, random\_state=42, stratified on category). The TF-IDF vectoriser is fitted on the training tickets only.

|category|precision|recall|F1|support|
|-|-|-|-|-|
|app\_or\_account|0.9032|0.9333|0.918|30|
|food\_quality|1.0|0.9333|0.9655|30|
|late\_delivery|0.9355|0.9667|0.9508|30|
|payment\_failure|0.9375|1.0|0.9677|30|
|refund\_status|1.0|0.9|0.9474|30|
|wrong\_or\_missing\_item|0.9355|0.9667|0.9508|30|

Macro-F1: 0.95

Confusion matrix (rows = true category, columns = predicted):

|true vs predicted|app\_or\_account|food\_quality|late\_delivery|payment\_failure|refund\_status|wrong\_or\_missing\_item|
|-|-|-|-|-|-|-|
|app\_or\_account|28|0|1|1|0|0|
|food\_quality|1|28|0|0|0|1|
|late\_delivery|1|0|29|0|0|0|
|payment\_failure|0|0|0|30|0|0|
|refund\_status|1|0|0|1|27|1|
|wrong\_or\_missing\_item|0|0|1|0|0|29|

Row sums: 30, 30, 30, 30, 30, 30






Task 5: Classifier 2, sentence embeddings with a PyTorch network

Embeddings: (720, 384) train, (180, 384) test (384 columns, asserted in code).
Optimiser: Adam, learning rate 0.01, 200 epochs, full batch. Regularisation: dropout 0.3 plus weight decay 1e-4.

| epoch | training loss |
| --- | --- |
| 10 | 0.8019 |
| 20 | 0.2115 |
| 30 | 0.1027 |
| 40 | 0.0452 |
| 50 | 0.0394 |
| 60 | 0.0311 |
| 70 | 0.0244 |
| 80 | 0.0205 |
| 90 | 0.0197 |
| 100 | 0.0177 |
| 110 | 0.0169 |
| 120 | 0.0175 |
| 130 | 0.0153 |
| 140 | 0.0183 |
| 150 | 0.0162 |
| 160 | 0.0135 |
| 170 | 0.0119 |
| 180 | 0.0167 |
| 190 | 0.0128 |
| 200 | 0.0127 |

| category | precision | recall | F1 | support |
| --- | --- | --- | --- | --- |
| app_or_account | 0.9355 | 0.9667 | 0.9508 | 30 |
| food_quality | 1.0 | 0.9667 | 0.9831 | 30 |
| late_delivery | 1.0 | 0.9667 | 0.9831 | 30 |
| payment_failure | 0.9677 | 1.0 | 0.9836 | 30 |
| refund_status | 0.9667 | 0.9667 | 0.9667 | 30 |
| wrong_or_missing_item | 1.0 | 1.0 | 1.0 | 30 |

Macro-F1: 0.9779
Train accuracy (eval mode): 1.0
Test accuracy (eval mode): 0.9778

| true vs predicted | app_or_account | food_quality | late_delivery | payment_failure | refund_status | wrong_or_missing_item |
| --- | --- | --- | --- | --- | --- | --- |
| app_or_account | 29 | 0 | 0 | 1 | 0 | 0 |
| food_quality | 0 | 29 | 0 | 0 | 1 | 0 |
| late_delivery | 1 | 0 | 29 | 0 | 0 | 0 |
| payment_failure | 0 | 0 | 0 | 30 | 0 | 0 |
| refund_status | 1 | 0 | 0 | 0 | 29 | 0 |
| wrong_or_missing_item | 0 | 0 | 0 | 0 | 0 | 30 |

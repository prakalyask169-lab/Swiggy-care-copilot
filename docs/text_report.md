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










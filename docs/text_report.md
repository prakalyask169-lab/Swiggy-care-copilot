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







#### Task 5: Classifier 2, sentence embeddings with a PyTorch network



Embeddings: (720, 384) train, (180, 384) test (384 columns, asserted in code).
Optimiser: Adam, learning rate 0.01, 200 epochs, full batch. Regularisation: dropout 0.3 plus weight decay 1e-4.

|epoch|training loss|
|-|-|
|10|0.8019|
|20|0.2115|
|30|0.1027|
|40|0.0452|
|50|0.0394|
|60|0.0311|
|70|0.0244|
|80|0.0205|
|90|0.0197|
|100|0.0177|
|110|0.0169|
|120|0.0175|
|130|0.0153|
|140|0.0183|
|150|0.0162|
|160|0.0135|
|170|0.0119|
|180|0.0167|
|190|0.0128|
|200|0.0127|

|category|precision|recall|F1|support|
|-|-|-|-|-|
|app\_or\_account|0.9355|0.9667|0.9508|30|
|food\_quality|1.0|0.9667|0.9831|30|
|late\_delivery|1.0|0.9667|0.9831|30|
|payment\_failure|0.9677|1.0|0.9836|30|
|refund\_status|0.9667|0.9667|0.9667|30|
|wrong\_or\_missing\_item|1.0|1.0|1.0|30|

Macro-F1: 0.9779
Train accuracy (eval mode): 1.0
Test accuracy (eval mode): 0.9778

|true vs predicted|app\_or\_account|food\_quality|late\_delivery|payment\_failure|refund\_status|wrong\_or\_missing\_item|
|-|-|-|-|-|-|-|
|app\_or\_account|29|0|0|1|0|0|
|food\_quality|0|29|0|0|1|0|
|late\_delivery|1|0|29|0|0|0|
|payment\_failure|0|0|0|30|0|0|
|refund\_status|1|0|0|0|29|0|
|wrong\_or\_missing\_item|0|0|0|0|0|30|



Why dropout and weight decay: with only 720 training tickets the network can memorise individual tickets. Dropout (p = 0.3) switches off 30% of the hidden units at random in every training step, so no single unit can be relied on, and weight decay (1e-4) keeps the weights small. Both reduce overfitting.





#### Task 6: Comparison and error analysis



|metric|TF-IDF + logistic regression|embeddings + MLP|
|-|-|-|
|macro-F1|0.95|0.9779|
|F1 app\_or\_account|0.918|0.9508|
|F1 food\_quality|0.9655|0.9831|
|F1 late\_delivery|0.9508|0.9831|
|F1 payment\_failure|0.9677|0.9836|
|F1 refund\_status|0.9474|0.9667|
|F1 wrong\_or\_missing\_item|0.9508|1.0|



Better classifier by macro-F1: MLP


Wrong test tickets: TF-IDF 9, MLP 4, distinct 10



|#|ticket text|true category|TF-IDF predicted|MLP predicted|wrong in|
|-|-|-|-|-|-|
|1|cancelled my order last week and the money has not returned, also the app crashes every time I open the cart, thanks order #ORD000755 @support #worstservice|refund\_status|app\_or\_account|app\_or\_account|both|
|2|The food was cold and tasted stale when it arrived, also i was promised a refund but nothing has come back to my account, this is urgent!!!|food\_quality|food\_quality|refund\_status|MLP|
|3|the delivery partner is taking forever and the tracker is stuck, also the promo code field does not load and the screen goes blank|late\_delivery|app\_or\_account|app\_or\_account|both|
|4|unable to update my delivery address in the application, also the wallet payment did not go through yet money is gone order #ORD001761|app\_or\_account|payment\_failure|payment\_failure|both|
|5|Cancelled my order last week and the money has not returned, also they packed the wrong item and forgot the extra side, this is urgent!!!|refund\_status|wrong\_or\_missing\_item|refund\_status|TF-IDF|
|6|refund shows processed but I have not received it in my bank, also transaction declined error but balance reduced, thanks|refund\_status|payment\_failure|refund\_status|TF-IDF|
|7|MY COLD COFFEE WAS NOT IN THE PACKAGE AT ALL, ALSO THE DELIVERY PARTNER IS TAKING FOREVER AND THE TRACKER IS STUCK order #ORD000288 @support #worstservice|wrong\_or\_missing\_item|late\_delivery|wrong\_or\_missing\_item|TF-IDF|
|8|FOUND A HAIR IN MY BUTTER NAAN, THIS IS UNHYGIENIC, ALSO THE APP CRASHES EVERY TIME I OPEN THE CART|food\_quality|app\_or\_account|food\_quality|TF-IDF|
|9|kyc verification is stuck and I cannot continue, also the delivery partner is taking forever and the tracker is stuck|app\_or\_account|late\_delivery|app\_or\_account|TF-IDF|
|10|the masala dosa was spilled everywhere and the packing was leaking, also the item I paid for is missing in the delivery order #ORD001101|food\_quality|wrong\_or\_missing\_item|food\_quality|TF-IDF|

&#x20;                                                                                                                        



Better classifier: embeddings + MLP, with macro-F1 0.9779 against 0.95 for TF-IDF + logistic regression. It also made fewer errors on the 180 test tickets (4 against 9) and has the higher F1 in every category.



Likely cause of each wrong ticket (numbers refer to the table above). All ten contain a second, distracting complaint after the word "also", which is the main reason the models fail:

1\. Refund complaint plus an app crash. Both predicted app\_or\_account, because the second complaint has the more distinctive words (app, crashes, cart). Second complaint.

2\. Food-quality complaint plus a refund complaint. The MLP chose refund\_status, because the refund sentence is longer and the embedding blends both meanings. Ambiguity between two valid topics.

3\. Late delivery plus a promo-code and blank-screen complaint. Both predicted app\_or\_account; "tracker is stuck" also sounds like an app problem. Vocabulary overlap and a second complaint.

4\. Address update (app\_or\_account) plus a failed wallet payment. Both predicted payment\_failure, because the payment words are stronger than the short address request. Second complaint.

5\. Refund complaint plus a wrong item. TF-IDF predicted wrong\_or\_missing\_item, because it counts every word equally, so "wrong item" pulled it away. The embedding kept the meaning of the main complaint.

6\. Refund complaint plus a declined transaction. TF-IDF predicted payment\_failure, because refund and payment tickets share words such as bank, balance and money. Vocabulary overlap.

7\. Missing coffee plus a slow delivery partner. TF-IDF predicted late\_delivery, because that part is longer and full of delivery words. Second complaint.

8\. Hair in naan plus an app crash. TF-IDF predicted app\_or\_account, because the app words are very distinctive while "hair" and "naan" are rare. Second complaint.

9\. KYC stuck plus a slow delivery. TF-IDF predicted late\_delivery; the word "stuck" appears in both categories. Vocabulary overlap.

10\. Spilled dosa plus a missing item. TF-IDF predicted wrong\_or\_missing\_item, because "item" and "missing" belong strongly to that category. Vocabulary overlap.



Routing choice for Parts E and F: the embeddings + MLP classifier, because it has the higher macro-F1 (0.9779 against 0.95), fewer errors, and it keeps the meaning of the main complaint better when a ticket has a second complaint. Limitation: this choice was made on the test set, which is one of the two exceptions the brief allows, so the scores are slightly optimistic.










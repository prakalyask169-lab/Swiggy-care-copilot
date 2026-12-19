## PART C:

# TEXT REPORT



### Task 1: Text cleaning


Tokens that are not lowercase letters only (all 900 tickets): 0
---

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








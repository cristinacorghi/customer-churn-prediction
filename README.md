# Customer Churn Prediction
 
🇮🇹 [Versione italiana](README.it.md)
🚀 **Try the app:** [churn-cristina.streamlit.app](https://churn-cristina.streamlit.app/)
 
A Machine Learning model that identifies customers of a telecom company who are at risk of leaving, so the company can reach out to them **before** they do.
 
On customers it has never seen, the model finds **9 out of 10** of the customers who actually leave.
 
---
 
## The problem
 
**Churn** is when a customer stops using a service and switches to a competitor.
 
For a telecom company, convincing a customer to stay costs much less than finding a new one. The problem is knowing **who** is about to leave, in time to do something about it (a phone call, a discount, an offer).
 
The goal of the project: **find as many at-risk customers as possible**, even at the cost of some false alarms.
 
## The data
 
- Dataset: [Telco Customer Churn](https://www.kaggle.com/datasets/blastchar/telco-customer-churn) (Kaggle)
- **7,043 customers** and 21 columns: contract, active services, payment method, monthly and total charges, how many months they have been a customer…
- **26.5%** of customers leave (1 in 4): the classes are imbalanced
 
**Cleaning.** The `TotalCharges` column was read as text instead of numbers. The reason: 11 cells contained a blank space. They were all brand-new customers (0 months) who had not paid any bill yet, so I replaced the blanks with **0**. I also dropped the `customerID` column, which says nothing about customer behaviour.
 
## What I found
 
| Clue | Who leaves the most | Who stays the most |
|---|---|---|
| 📄 **Contract** | month-to-month: **42.7%** | two-year: **2.8%** |
| 📅 **Tenure** | first year: **47.4%** | 4–6 years: **9.5%** |
| 🌐 **Internet** | fiber optic: **41.9%** | no internet: **7.4%** |
| 💶 **Monthly charges** | customers who leave pay **€74** on average | customers who stay pay **€61** |
 
In short: the customer most at risk is **new**, has a **month-to-month contract**, has **fiber optic** and pays **a lot**.
 
**Recommendations for the company:**
- encourage yearly contracts over month-to-month, for example with discounts or free months;
- pay closer attention to customers in their **first months**;
- check whether fiber optic customers are satisfied with the service compared to its price.
 
## The model
 
**1. The race.** I compared three models with cross-validation (5 folds, on the training data only), together with a "lazy model" that always predicts "stays":
 
| Model | Accuracy | Recall | Precision |
|---|---|---|---|
| Lazy model | 73.5% | 0% | – |
| **Logistic Regression** | 80.2% | **54.3%** | 65.3% |
| Gradient Boosting | 80.3% | 52.9% | 66.2% |
| Random Forest | 78.7% | 48.4% | 62.8% |
 
The main metric is **recall** (*"of all the customers who leave, how many does the model find?"*), because losing a customer costs much more than a false alarm. I chose **Logistic Regression**: it has the highest recall, the difference with Gradient Boosting is minimal, and it is the simplest model to explain.
 
**2. Class balancing.** The models were too "cautious": seeing 3 customers who stay for every customer who leaves, they rarely raised the alarm. With `class_weight="balanced"`, mistakes on leaving customers weigh more, and recall went **from 54% to 80%**. This was the biggest improvement of the whole project. GridSearch confirmed that the best value of C is the default one (C = 1).
 
**3. The threshold.** The model computes a probability, and the threshold decides when to raise the alarm. I estimated the cost of the two kinds of error (assumptions):
- 💸 lost customer: about **€1,000** (one year of bills);
- 🎁 false alarm: about **€30** (a discount given to someone who would have stayed anyway).
 
| Threshold | Recall | Precision | Cost of errors |
|---|---|---|---|
| **0.3** | **92.6%** | 42.4% | **€167,310** |
| 0.5 | 80.1% | 51.7% | €330,600 |
| 0.7 | 59.3% | 62.9% | €624,660 |
 
With a threshold of **0.3**, the cost of errors is cut in half compared to the standard threshold (0.5). The costs are estimates: with the company's real costs, the threshold should be recalculated.
 
## Results on the test set
 
The test set (1,409 customers, 20%) was set aside at the start and used **only once**, at the end, without changing anything afterwards.
 
|  | Model says "stays" | Model says "leaves" 🚨 |
|---|---|---|
| **Actually stay** | 575 | 460 (false alarms) |
| **Actually leave** | 27 (missed) | **347** (found) |
 
- **Recall: 92.8%**: it finds **347 out of 374** customers who leave
- **Precision: 43.0%**: about 4 alarms out of 10 are real
- The results are almost identical to cross-validation (recall 92.6%): the model **did not memorise** the training data and works on unseen customers
 
⚠️ **The accuracy trap:** my model has an accuracy of 65.4%, **lower** than the lazy model (73.5%). Yet the lazy model finds no customers at all, while mine finds more than 9 out of 10. With imbalanced classes, accuracy alone is misleading.
 
## Where it fails and how to improve
 
The 27 missed customers have something in common: they look like **very loyal customers**.
- 22 out of 27 have a **one- or two-year** contract;
- they have been customers for **45 months** on average, compared to 14 months for the customers the model found.
 
The model learned that *"long contract + many years = safe customer"*, so it cannot spot them. They probably leave for reasons that are not in the data: a contract reaching its end, a move, an offer from a competitor.
 
**To improve**, new data would be needed: the **contract end date**, the number of **calls to customer support**, a **satisfaction survey**. This is not a limit of the model, but of the data.
 
And a recommendation for the company: **don't take loyal customers for granted**. When a long contract is about to expire, it's the right moment for a phone call 📞
 
## How to use the project
 
1. Clone the repository
2. Install the libraries: `pip install -r requirements.txt`
3. Open the notebooks in the `notebooks` folder, in order:
 
| Notebook | What it does |
|---|---|
| `01_esplorazione` | first look at the data |
| `02_pulizia` | data cleaning (`TotalCharges`, `customerID`, `Churn` to 1/0) |
| `03_esplorazione` | charts and the 3 clues |
| `04_preparazione` | OneHotEncoder, ColumnTransformer, train/test split, lazy model |
| `05_modelli` | the race between the 3 models |
| `06_scelta` | class balancing, GridSearch, threshold choice |
| `07_esame` | final test, error analysis, predictions on new customers |

4. To run the app locally: python3 -m streamlit run app.py
 
The notebooks are written in Italian.
 
## Tools
 
Python · pandas · matplotlib · scikit-learn
 

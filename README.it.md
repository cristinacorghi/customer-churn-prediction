# Customer Churn Prediction

🇬🇧 [English version](README.md)
🚀 **Prova l'app:** [churn-cristina.streamlit.app](https://churn-cristina.streamlit.app/)

Un modello di Machine Learning che individua i clienti di una compagnia telefonica a rischio di andarsene, così l'azienda può contattarli **prima** che lo facciano.

Su clienti mai visti, il modello trova **9 clienti su 10** tra quelli che se ne vanno davvero.

---

## Il problema

Il **churn** è quando un cliente smette di usare un servizio e passa alla concorrenza.

Per una compagnia telefonica, convincere un cliente a restare costa molto meno che trovarne uno nuovo. Il problema è sapere **chi** sta per andarsene, in tempo per fare qualcosa (una telefonata, uno sconto, un'offerta).

L'obiettivo del progetto: **trovare il maggior numero possibile di clienti a rischio**, anche a costo di qualche falso allarme.

## I dati

- Dataset: [Telco Customer Churn](https://www.kaggle.com/datasets/blastchar/telco-customer-churn) (Kaggle)
- **7043 clienti** e 21 colonne: contratto, servizi attivi, metodo di pagamento, spesa mensile e totale, da quanti mesi è cliente…
- **26,5%** dei clienti se ne va (1 su 4): le classi sono sbilanciate

**Pulizia.** La colonna `TotalCharges` (spesa totale) veniva letta come testo invece che come numero. Il motivo: 11 celle contenevano uno spazio vuoto. Erano tutti clienti appena arrivati (0 mesi), che non avevano ancora pagato nessuna bolletta, quindi ho sostituito gli spazi con **0**. Ho anche tolto la colonna `customerID`, che non dice nulla sul comportamento del cliente.

## Cosa ho scoperto

| Indizio | Chi se ne va di più | Chi resta di più |
|---|---|---|
| 📄 **Contratto** | mensile: **42,7%** | 2 anni: **2,8%** |
| 📅 **Anzianità** | primo anno: **47,4%** | da 4–6 anni: **9,5%** |
| 🌐 **Internet** | fibra: **41,9%** | senza internet: **7,4%** |
| 💶 **Spesa mensile** | chi se ne va spende in media **74 €** | chi resta **61 €** |

In breve: il cliente più a rischio è **nuovo**, ha un **contratto mensile**, ha la **fibra** e paga **molto**.

**Consigli per l'azienda:**
- incentivare i contratti annuali rispetto al mensile, per esempio con sconti o mesi gratis;
- seguire con più attenzione i clienti nei **primi mesi**;
- verificare se i clienti con la fibra sono soddisfatti del servizio rispetto al prezzo.

## Il modello

**1. La gara.** Ho confrontato tre modelli con la cross-validation (5 pieghe, solo sui dati di allenamento), insieme a un "modello pigro" che dice sempre "resta":

| Modello | Accuracy | Recall | Precision |
|---|---|---|---|
| Modello pigro | 73,5% | 0% | – |
| **Logistic Regression** | 80,2% | **54,3%** | 65,3% |
| Gradient Boosting | 80,3% | 52,9% | 66,2% |
| Random Forest | 78,7% | 48,4% | 62,8% |

La metrica principale è la **recall** (*"di tutti i clienti che se ne vanno, quanti ne trova il modello?"*), perché perdere un cliente costa molto più di un falso allarme. Ho scelto la **Logistic Regression**: ha la recall più alta, la differenza con il Gradient Boosting è minima, ed è il modello più semplice da spiegare.

**2. Il bilanciamento.** I modelli erano troppo "prudenti": vedendo 3 clienti che restano per ogni cliente che se ne va, davano l'allarme raramente. Con `class_weight="balanced"` gli errori sui clienti in partenza pesano di più, e la recall è salita **dal 54% all'80%**. È stato il miglioramento più grande di tutto il progetto. La GridSearch ha confermato che il valore di C migliore è quello predefinito (C = 1).

**3. La soglia.** Il modello calcola una probabilità, e la soglia decide quando dare l'allarme. Ho stimato i costi dei due errori (ipotesi):
- 💸 cliente perso: circa **1000 €** (un anno di bollette);
- 🎁 falso allarme: circa **30 €** (uno sconto dato a chi sarebbe rimasto comunque).

| Soglia | Recall | Precision | Costo degli errori |
|---|---|---|---|
| **0.3** | **92,6%** | 42,4% | **167.310 €** |
| 0.5 | 80,1% | 51,7% | 330.600 € |
| 0.7 | 59,3% | 62,9% | 624.660 € |

Con la soglia **0.3** il costo degli errori si dimezza rispetto alla soglia standard (0.5). I costi sono stimati: con i costi reali dell'azienda la soglia andrebbe ricalcolata.

## Risultati sul test

Il test set (1409 clienti, il 20%) è stato messo da parte all'inizio e usato **una sola volta**, alla fine, senza cambiare nulla dopo.

|  | Il modello dice "resta" | Il modello dice "se ne va" 🚨 |
|---|---|---|
| **Restano davvero** | 575 | 460 (falsi allarmi) |
| **Se ne vanno davvero** | 27 (persi) | **347** (trovati) |

- **Recall: 92,8%**: trova **347 clienti su 374** che se ne vanno
- **Precision: 43,0%**: circa 4 allarmi su 10 sono veri
- I risultati sono quasi identici alla cross-validation (recall 92,6%): il modello **non ha imparato a memoria** e funziona su clienti mai visti

⚠️ **La trappola dell'accuracy:** il mio modello ha un'accuracy del 65,4%, **più bassa** del modello pigro (73,5%). Eppure il modello pigro non trova nessun cliente, mentre il mio ne trova più di 9 su 10. Con classi sbilanciate l'accuracy da sola inganna.

## Dove sbaglia e come migliorare

I 27 clienti persi hanno qualcosa in comune: sembrano **clienti fedelissimi**.
- 22 su 27 hanno un contratto di **1 o 2 anni**;
- sono clienti in media da **45 mesi**, contro i 14 mesi dei clienti trovati.

Il modello ha imparato che *"contratto lungo + tanti anni = cliente tranquillo"*, quindi non può accorgersi di loro. Probabilmente se ne vanno per motivi che nei dati non ci sono: il contratto arrivato a scadenza, un trasloco, un'offerta della concorrenza.

**Per migliorare** servirebbero dati nuovi: la **data di scadenza del contratto**, il numero di **chiamate all'assistenza**, un **sondaggio di soddisfazione**. Non è un limite del modello, ma dei dati.

E un consiglio per l'azienda: **non dare per scontati i clienti fedeli**. Quando un contratto lungo sta per scadere, è il momento giusto per una telefonata 📞

## Come usare il progetto

1. Clona il repository
2. Installa le librerie: `pip install -r requirements.txt`
3. Apri i notebook nella cartella `notebooks`, in ordine:

| Notebook | Cosa fa |
|---|---|
| `01_esplorazione` | primo sguardo ai dati |
| `02_pulizia` | pulizia dei dati (`TotalCharges`, `customerID`, `Churn` in 1/0) |
| `03_esplorazione` | grafici e i 3 indizi |
| `04_preparazione` | OneHotEncoder, ColumnTransformer, split train/test, modello pigro |
| `05_modelli` | la gara tra i 3 modelli |
| `06_scelta` | bilanciamento, GridSearch, scelta della soglia |
| `07_esame` | esame finale sul test, analisi degli errori, previsione su nuovi clienti |

4. Per avviare l'app sul tuo computer: python3 -m streamlit run app.py

## Strumenti

Python · pandas · matplotlib · scikit-learn
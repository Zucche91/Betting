# Calcio / Analisi
Web app mobile-first per GitHub Pages, con calendario e probabilità 1X2, Over 2.5, Goal.

## Installazione
1. Crea un repository GitHub e carica **il contenuto** di questa cartella, inclusa `.github/workflows/update.yml`.
2. Ottieni un token da https://www.football-data.org/client/register e aggiungilo in **Settings > Secrets and variables > Actions > New repository secret** con nome `FOOTBALL_DATA_TOKEN`.
3. In **Actions > Aggiorna dati > Run workflow**, avvia il primo aggiornamento. Per gli aggiornamenti automatici, il workflow usa una pianificazione indicativa tre volte al giorno (GitHub non garantisce esecuzione puntuale).
4. In **Settings > Pages**, scegli **Deploy from a branch**, branch `main`, cartella `/ (root)` e salva. Apri l'indirizzo Pages su iPhone e scegli Safari > Condividi > Aggiungi alla schermata Home.
5. Se la tua branch predefinita non è `main`, adatta l'impostazione Pages.

## Fonti e limiti
- Calendario e risultati: football-data.org API v4. Sono incluse **solo** le competizioni disponibili con il tuo piano API. Non è garantita la copertura di tutte le competizioni mondiali.
- Probabilità: modello Poisson semplificato, basato sui risultati finiti della stagione accessibili via API, ultime 10 partite in casa e trasferta, minimo 5 per squadra. Il modello non è calibrato né validato su dati out-of-sample. Non va interpretato come affidabilità comprovata.
- Quote Bet365: **non integrate**. È necessario verificare con un fornitore autorizzato accesso, copertura, licenza, frequenza e identificazione univoca eventi/mercati. Non fare scraping del sito Bet365.
- Football-Data.co.uk: non integrato automaticamente per via delle restrizioni esplicite sull'uso con bot/AI. FBref e StatsBomb Open Data non sono ancora integrati: richiedono verifica di termini e copertura e una strategia di normalizzazione delle squadre.
- Non vengono suggerite singole o doppie finché le quote non sono attendibili e il modello non è validato.
- Per repository pubblici, non mettere chiavi API nei file: usare solo Secrets di GitHub Actions.

## Integrazioni aggiuntive
- `ENABLE_STATSBOMB=1` (predefinito): scarica il catalogo reale delle competizioni/stagioni di StatsBomb Open Data, mostrato in una sezione separata. **Non** mescola automaticamente stagioni storiche con la forma attuale.
- `ODDS_API_KEY`: chiave per Odds-API.io. Il backend cerca gli eventi imminenti e accetta soltanto corrispondenze univoche di nomi delle squadre e orario entro 60 minuti. Richiede copertura Bet365 e autorizzazione del piano API. Quote 1X2 recuperate dal mercato `ML` tramite endpoint `odds/movements`, che restituisce campi espliciti `home`, `draw`, `away`; mercati non verificati vengono scartati. Se il provider usa una denominazione diversa, il match non viene associato: scelta prudenziale.
- Segnali: mostrati solo se `probabilità * quota - 1 > 0.05`; sono valori attesi teorici, non suggerimenti di puntata. Nessuna doppia viene proposta automaticamente, perché il modello non è validato e l'indipendenza non è verificata.
- FBref: non acquisito automaticamente per le restrizioni ufficiali di Sports Reference.
- Football-Data.co.uk: non acquisito automaticamente; l'uso automatizzato è limitato a scopi personali/accademici e massimo due scaricamenti settimanali leggeri. È possibile valutare un import manuale autorizzato in una futura versione.
- La visualizzazione è uno snapshot aggiornato da GitHub Actions, **non** un flusso di quote in tempo reale. Non è possibile garantire il calendario di tutte le competizioni mondiali con queste fonti.

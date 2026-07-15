import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import os
import sys

def resource_path(relative_path):
    """ Ottiene il percorso assoluto delle risorse, puntando alla cartella dello script o a _MEIPASS """
    try:
        # Se avviato da eseguibile compilato con PyInstaller
        base_path = sys._MEIPASS
    except Exception:
        # Se avviato come script .py in VS Code, usa la posizione reale del file
        base_path = os.path.dirname(os.path.abspath(__file__))

    return os.path.join(base_path, relative_path)
import threading
import json
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup

# Importiamo Playwright
from playwright.sync_api import sync_playwright

# Importiamo il client ufficiale di Google GenAI
from google import genai
# === CONFIGURAZIONE API GEMINI ===
API_KEY = "INSERISCI_QUI_LA_TUA_CHIAVE_API"  # Metti la tua chiave tra le virgolette
# =================================

class RilevatoreTruffeProfessionale:
    def __init__(self, root):
        self.root = root
        self.root.title("Anti-Scam Dating Detector - AI Edition")
        
        # === CARICAMENTO ICONA DINAMICO ===
        try:
            icon_path = resource_path("app.ico")
            self.root.iconbitmap(icon_path)
        except Exception as e:
            print(f"Errore caricamento icona: {e}")
        # ==================================
        
        self.root.geometry("700x600")
        self.root.resizable(False, False)
        
        # UI Dark Mode Cyberpunk
        self.bg_color = "#0f0f17"       
        self.card_color = "#161622"
        self.accent_color = "#ff5555"   
        self.text_color = "#cdd6f4"     
        self.button_color = "#50fa7b"   
        
        self.root.configure(bg=self.bg_color)
        self.crea_interfaccia()

        # Inizializziamo il client Gemini se la chiave è presente
        if API_KEY != "INSERISCI_QUI_LA_TUA_CHIAVE_API":
            self.ai_client = genai.Client(api_key=API_KEY)
        else:
            self.ai_client = None

    def crea_interfaccia(self):
        titolo = tk.Label(
            self.root, 
            text="SHIELD: Rilevatore Chat Moderate (AI)", 
            font=("Consolas", 18, "bold"), 
            bg=self.bg_color, 
            fg=self.accent_color
        )
        titolo.pack(pady=15)

        sottotitolo = tk.Label(
            self.root, 
            text="SISTEMA DI ANALISI SEMANTICA POTENZIATO DA INTELLIGENZA ARTIFICIALE\nAnalizza i contratti legali interpretando i sinonimi e i tentativi di camuffamento.", 
            font=("Consolas", 8), 
            bg=self.bg_color, 
            fg="#6272a4",
            justify="center"
        )
        sottotitolo.pack(pady=5)

        card = tk.Frame(self.root, bg=self.card_color, bd=1, relief="solid", highlightbackground="#44475a")
        card.pack(pady=15, fill="x", padx=30)

        lbl_url = tk.Label(card, text="INSERISCI URL DEL SITO DA ISPEZIONARE:", font=("Consolas", 10, "bold"), bg=self.card_color, fg=self.text_color)
        lbl_url.pack(anchor="w", padx=15, pady=(10, 2))

        self.entry_url = tk.Entry(card, font=("Consolas", 11), bg="#282a36", fg="#f8f8f2", insertbackground="#f8f8f2", bd=1, relief="flat")
        self.entry_url.pack(fill="x", padx=15, ipady=6, pady=(0, 15))
        self.entry_url.focus()

        self.btn_analizza = tk.Button(
            self.root, 
            text="[ AVVIA SCANSIONE AUTOMATICA CON IA ]", 
            font=("Consolas", 11, "bold"), 
            bg=self.button_color, 
            fg="#000000",
            activebackground="#8be9fd",
            cursor="hand2",
            bd=0,
            command=self.avvia_scansione_thread
        )
        self.btn_analizza.pack(pady=10, ipadx=20, ipady=8)

        self.progress = ttk.Progressbar(self.root, mode="indeterminate", length=500)
        
        lbl_risultato = tk.Label(self.root, text="CONSOLE DI ANALISI LOGICA & RISULTATI:", font=("Consolas", 9, "bold"), bg=self.bg_color, fg="#6272a4")
        lbl_risultato.pack(anchor="w", padx=30, pady=(10, 2))

        self.txt_risultato = scrolledtext.ScrolledText(
            self.root, 
            width=75, 
            height=15, 
            font=("Consolas", 9), 
            bg="#1d1f21", 
            fg="#c5c8c6",
            insertbackground="#c5c8c6",
            relief="flat"
        )
        self.txt_risultato.pack(padx=30, pady=5, fill="both", expand=True)
        self.txt_risultato.insert(tk.END, "In attesa di istruzioni...\n")
        self.txt_risultato.config(state=tk.DISABLED)

    def scrivi_log(self, testo, pulisci=False):
        self.txt_risultato.config(state=tk.NORMAL)
        if pulisci:
            self.txt_risultato.delete('1.0', tk.END)
        self.txt_risultato.insert(tk.END, testo + "\n")
        self.txt_risultato.see(tk.END)
        self.txt_risultato.config(state=tk.DISABLED)

    def avvia_scansione_thread(self):
        if not self.ai_client:
            messagebox.showerror("Errore API", "Per favore, inserisci una chiave API di Gemini valida all'inizio dello script prima di iniziare.")
            return

        url_input = self.entry_url.get().strip()
        if not url_input:
            messagebox.showwarning("Errore", "Inserisci un URL valido.")
            return

        self.btn_analizza.config(state=tk.DISABLED)
        self.progress.pack(pady=5)
        self.progress.start(10)
        self.scrivi_log("[*] Avvio motore di emulazione browser (Playwright)...", pulisci=True)
        
        threading.Thread(target=self.esegui_scansione_real_time, args=(url_input,), daemon=True).start()

    def esegui_scansione_real_time(self, input_utente):
        url = input_utente.lower().strip()
        if not url.startswith("http://") and not url.startswith("https://"):
            url = "https://" + url

        try:
            parsed_url = urlparse(url)
            dominio_base = f"{parsed_url.scheme}://{parsed_url.netloc}"
        except Exception:
            self.concludi_scansione("[ERRORE] Formato URL non valido.")
            return

        testo_estratto_totale = ""
        
        try:
            with sync_playwright() as p:
                self.scrivi_log("[+] Lancio browser Chromium (Anti-Detect Mode)...")
                browser = p.chromium.launch(headless=True) # Avviamo headless per massima velocità
                
                context = browser.new_context(
                    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                    viewport={"width": 1280, "height": 720},
                    locale="it-IT"
                )
                
                page = context.new_page()
                self.scrivi_log(f"[+] Connessione a: {dominio_base}")
                page.goto(dominio_base, wait_until="domcontentloaded", timeout=20000)
                
                # Accettazione Cookie rapida
                self.scrivi_log("[*] Verifica presenza banner cookie/privacy...")
                selettori_cookie = [
                    "text=Accetto tutto", "text=Accetta tutto", "text=Accetta", 
                    "text=I Accept", "text=Accept All", "button:has-text('Accetto')",
                    "button:has-text('accetta')"
                ]
                for selettore in selettori_cookie:
                    try:
                        if page.locator(selettore).is_visible(timeout=1500):
                            page.locator(selettore).click()
                            page.wait_for_timeout(500)
                            break
                    except Exception:
                        continue

                # Ricerca dei Termini d'Uso
                html_principale = page.content()
                soup_principale = BeautifulSoup(html_principale, 'html.parser')
                
                link_termini = None
                parole_legali = ["termini", "condizioni", "terms", "legal", "regolamento", "uso", "tos", "generale"]
                
                for a_tag in soup_principale.find_all('a', href=True):
                    href = a_tag['href'].lower()
                    testo_link = a_tag.get_text().lower()
                    if any(p in href or p in testo_link for p in parole_legali):
                        link_termini = urljoin(dominio_base, a_tag['href'])
                        break

                if not link_termini:
                    percorsi_comuni = [
                        "/termini-e-condizioni-di-uso-generale",
                        "/termini-e-condizioni",
                        "/terms-and-conditions",
                        "/terms",
                        "/condizioni"
                    ]
                    for percorso in percorsi_comuni:
                        url_test = dominio_base + percorso
                        try:
                            risposta_test = page.goto(url_test, wait_until="domcontentloaded", timeout=4000)
                            if risposta_test and risposta_test.status == 200:
                                link_termini = url_test
                                break
                        except Exception:
                            continue

                if link_termini:
                    self.scrivi_log(f"[+] Pagina Termini individuata. Estrazione testo in corso...")
                    page.goto(link_termini, wait_until="load", timeout=15000)
                    page.wait_for_timeout(1000)
                    html_legale = page.content()
                    soup_legale = BeautifulSoup(html_legale, 'html.parser')
                    testo_estratto_totale = soup_legale.get_text()
                else:
                    self.scrivi_log("[!] Pagina termini non individuata. Analizzo la Home Page...")
                    testo_estratto_totale = soup_principale.get_text()

                browser.close()
                
        except Exception as e:
            self.concludi_scansione(f"[ERRORE GRAVE] Errore durante l'acquisizione della pagina.\nDettaglio: {e}")
            return

        # === CHIAMATA AL CERVELLO IA (GEMINI) ===
        self.scrivi_log("[*] Invio del testo contrattuale all'IA per l'analisi semantica...")
        
        try:
            # Chiediamo esplicitamente a Gemini una risposta strutturata in formato JSON
            prompt = (
                "Analizza attentamente i Termini e Condizioni di questo sito web di incontri o intrattenimento.\n"
                "Il tuo compito è scoprire se si tratta di un sito truffaldino che utilizza operatori pagati, "
                "moderatori, profili fittizi, animatori o chat simulate/artificiali a pagamento (anche se usano "
                "giri di parole ambigui o sinonimi complessi per nasconderlo).\n\n"
                f"SITO WEB SOTTO SCANSIONE: {dominio_base}\n\n"
                f"TESTO DEL CONTRATTO REALE ESTRATTO:\n{testo_estratto_totale[:15000]}\n\n"
                "REQUISITI DI RISPOSTA:\n"
                "Devi rispondere ESCLUSIVAMENTE in formato JSON valido, senza formattazione markdown (niente ```json), "
                "utilizzando esattamente questa struttura:\n"
                "{\n"
                "  \"is_truffa\": true o false,\n"
                "  \"punteggio_pericolo\": un intero da 0 a 100,\n"
                "  \"frase_chiave_scovata\": \"la frase esatta o la clausola più sospetta trovata nel testo, vuoto se affidabile\",\n"
                "  \"spiegazione_dettagliata\": \"un riassunto in italiano che spiega chiaramente perché il sito è truffaldino o perché è legittimo\"\n"
                "}"
            )

            # Eseguiamo la chiamata usando il modello rapido gemini-2.5-flash
            response = self.ai_client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt,
            )
            
            # Puliamo l'output dell'IA nel caso in cui avesse aggiunto apici o blocchi di codice markdown
            raw_text = response.text.strip()
            if raw_text.startswith("```"):
                raw_text = raw_text.split("\n", 1)[1].rsplit("\n", 1)[0].strip()
            if raw_text.startswith("json"):
                raw_text = raw_text.split("\n", 1)[1].strip()

            risultato_ia = json.loads(raw_text)

            # Generazione del verdetto finale a schermo
            verdetto = f"\n==========================================\n"
            verdetto += f"     RISCONTRO INTELLIGENZA ARTIFICIALE   \n"
            verdetto += f"PUNTEGGIO DI PERICOLO: {risultato_ia.get('punteggio_pericolo', 0)} / 100\n"
            verdetto += f"==========================================\n\n"

            if risultato_ia.get("is_truffa") is True:
                verdetto += "❌ RISULTATO: SITO DI INCONTRI CON OPERATORI PAGATI (TRUFFA RILEVATA) ❌\n\n"
                verdetto += f"Spiegazione dell'IA: {risultato_ia.get('spiegazione_dettagliata')}\n\n"
                if risultato_ia.get("frase_chiave_scovata"):
                    verdetto += f"Clausola 'Trappola' scovata nel contratto:\n"
                    verdetto += f"👉 \"{risultato_ia.get('frase_chiave_scovata')}\"\n"
            else:
                verdetto += "✅ RISULTATO: PIATTAFORMA REGOLARE (NESSUN ELEMENTO SOSPETTO) ✅\n\n"
                verdetto += f"Analisi dell'IA: {risultato_ia.get('spiegazione_dettagliata')}\n"

            self.concludi_scansione(verdetto)

        except Exception as e:
            self.concludi_scansione(f"[ERRORE ANALISI IA] Impossibile completare il check semantico.\nDettaglio: {e}")

    def concludi_scansione(self, testo_risultato):
        self.progress.stop()
        self.progress.pack_forget()
        self.btn_analizza.config(state=tk.NORMAL)
        self.scrivi_log("\n--- ANALISI COMPLETATA ---")
        self.scrivi_log(testo_risultato)


if __name__ == "__main__":
    root = tk.Tk()
    app = RilevatoreTruffeProfessionale(root)
    root.mainloop()
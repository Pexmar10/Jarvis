# Usare OpenAI API Key al posto di Codex CLI in Jarvis

Si, e' possibile far lavorare Jarvis tramite OpenAI API key invece di chiamare
`codex exec` per ogni domanda.

Per il caso attuale di Jarvis, conviene distinguere due modalita:

1. Chat e voce attuale, con browser SpeechRecognition + speechSynthesis:
   usare la OpenAI Responses API dal backend.
2. Voce naturale speech-to-speech a bassa latenza:
   valutare la OpenAI Realtime API con WebRTC.

Fonti ufficiali:

- OpenAI quickstart: https://platform.openai.com/docs/quickstart
- Text generation con Responses API: https://platform.openai.com/docs/guides/text-generation
- Streaming responses: https://platform.openai.com/docs/guides/streaming-responses
- Realtime API: https://platform.openai.com/docs/guides/realtime
- Realtime WebRTC: https://platform.openai.com/docs/guides/realtime-webrtc

## Perche conviene per Jarvis

Oggi Jarvis passa da Codex CLI. Codex e' ottimo per lavorare sul codice, ma per
una chat locale o un assistente vocale normale aggiunge overhead:

- costruisce un prompt molto grande con istruzioni da coding agent;
- avvia un processo esterno;
- usa token per contesto tecnico non sempre necessario;
- e' piu lento per domande generiche.

Usando direttamente OpenAI API:

- il prompt puo essere molto piu corto;
- il backend resta sempre Python/FastAPI;
- si puo scegliere un modello piu economico per chat semplice;
- si puo mantenere Codex solo per comandi di sviluppo/codice.

## Architettura consigliata

Tenere due motori separati:

- `codex`: solo per richieste di sviluppo, file, codice, refactor, repo.
- `openai_api`: default per chat, voce, spiegazioni, domande generiche.

In pratica:

- `/api/chat` dovrebbe usare OpenAI API.
- `/api/codex` puo restare collegato a Codex CLI.
- Telegram puo scegliere il motore in base al comando:
  - `/codex ...` usa Codex CLI.
  - messaggi normali usano OpenAI API.

## Variabili .env

Aggiungere a `backend/.env`:

```bash
OPENAI_API_KEY=sk-...
JARVIS_CHAT_PROVIDER=openai
JARVIS_OPENAI_MODEL=gpt-5-mini
JARVIS_OPENAI_TIMEOUT_SECONDS=60
```

Nota: `.env` deve restare in `.gitignore` e non va mai caricato su GitHub.

## Dipendenza Python

Aggiungere in `backend/requirements.txt`:

```txt
openai>=2.0
```

Poi installare:

```bash
.venv/bin/python -m pip install -r backend/requirements.txt
```

## Nuovo modulo consigliato

Creare `backend/openai_chat.py`:

```python
import asyncio
from openai import OpenAI

from config import Config


class OpenAIChatError(Exception):
    pass


client = OpenAI(api_key=Config.OPENAI_API_KEY)


def _run_openai_chat(prompt: str, language: str = "it") -> str:
    instructions = (
        "You are Jarvis, a concise personal assistant. "
        "Answer in plain text. "
        f"Use this language: {language}."
    )

    response = client.responses.create(
        model=Config.JARVIS_OPENAI_MODEL,
        instructions=instructions,
        input=prompt,
    )
    return response.output_text.strip()


async def run_openai_chat(prompt: str, language: str = "it") -> str:
    try:
        return await asyncio.to_thread(_run_openai_chat, prompt, language)
    except Exception as exc:
        raise OpenAIChatError(str(exc)) from exc
```

## Config da aggiungere

In `backend/config.py` aggiungere:

```python
# OpenAI API
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
JARVIS_CHAT_PROVIDER = os.getenv("JARVIS_CHAT_PROVIDER", "codex").lower()
JARVIS_OPENAI_MODEL = os.getenv("JARVIS_OPENAI_MODEL", "gpt-5-mini")
JARVIS_OPENAI_TIMEOUT_SECONDS = int(os.getenv("JARVIS_OPENAI_TIMEOUT_SECONDS", "60"))
```

Opzionale: in `validate()` non rendere obbligatoria `OPENAI_API_KEY` sempre.
Renderla obbligatoria solo se `JARVIS_CHAT_PROVIDER=openai`.

## Collegamento a web_interface.py

Oggi `JarvisWebServer` riceve un `codex_handler`.

Soluzione semplice:

- rinominare concettualmente `codex_handler` in `chat_handler`;
- oppure aggiungere `set_chat_handler()`.

Esempio:

```python
def set_chat_handler(self, handler):
    self.chat_handler = handler
```

Poi `/api/chat` chiama `self.chat_handler(request.prompt)`.

## Collegamento in jarvis_core.py

Nel costruttore di `JarvisCore`:

```python
from openai_chat import run_openai_chat

if Config.JARVIS_CHAT_PROVIDER == "openai":
    self.web_server.set_chat_handler(run_openai_chat)
else:
    self.web_server.set_chat_handler(run_codex)
```

Mantenere invece `/api/codex` o `/codex` su Telegram sempre collegati a Codex
CLI, cosi Jarvis puo ancora fare lavori da coding agent quando serve.

## Lingue

La UI attuale manda gia un prompt con istruzione lingua, ad esempio:

```text
Answer in English.

User request:
...
```

Con OpenAI API si puo fare meglio passando la lingua nelle `instructions`:

```python
instructions = f"Answer in {language}. Be concise and helpful."
```

Mappa consigliata:

```python
LANGUAGE_NAMES = {
    "it": "Italian",
    "en": "English",
    "de": "German",
}
```

## Voce attuale vs Realtime API

### Opzione A: mantenere voce browser

La UI attuale usa:

- browser SpeechRecognition per ascoltare;
- `/api/chat` per ottenere testo;
- browser speechSynthesis per parlare.

Con OpenAI API questa resta la strada piu semplice.

Vantaggi:

- poche modifiche;
- costo piu controllabile;
- funziona con il backend FastAPI attuale.

Limiti:

- qualita voce dipende dal browser;
- riconoscimento vocale dipende dal browser;
- non e' vera conversazione speech-to-speech.

### Opzione B: Realtime API

Per un Jarvis vocale piu naturale, usare Realtime API.

Secondo la documentazione OpenAI, la Realtime API supporta interazioni a bassa
latenza con input/output audio e testo. Per browser, OpenAI consiglia WebRTC.

Vantaggi:

- voce piu naturale;
- latenza minore;
- speech-to-speech senza passare sempre da STT/TTS browser.

Limiti:

- implementazione piu complessa;
- serve generare token/secret temporanei lato backend;
- piu attenzione a sicurezza e costi.

## Piano di migrazione consigliato

1. Aggiungere `openai` a `requirements.txt`.
2. Aggiungere `OPENAI_API_KEY` e `JARVIS_CHAT_PROVIDER=openai` in `.env`.
3. Creare `backend/openai_chat.py`.
4. Aggiungere config OpenAI in `backend/config.py`.
5. Far usare `/api/chat` a `run_openai_chat`.
6. Lasciare `/api/codex` e `/codex` su Codex CLI.
7. Testare chat testuale.
8. Testare voce browser.
9. Solo dopo valutare Realtime API.

## Test minimi

Da terminale:

```bash
curl -X POST http://127.0.0.1:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"prompt":"Rispondi in italiano. User request: cos e un atomo?"}'
```

Atteso:

- risposta testuale breve;
- nessun processo `codex exec` avviato;
- log backend con provider OpenAI.

## Nota sicurezza

Non mettere mai `OPENAI_API_KEY` nel frontend.

La chiave deve stare solo nel backend:

- `.env`
- variabili ambiente
- secret manager

Il browser deve parlare solo con il backend locale Jarvis.


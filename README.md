# StarCommand

Assistant **Star Citizen** : un **host** Python sur le PC de jeu + une **app compagnon**
(navigateur, sur un ou plusieurs téléphones/tablettes) qui transforme vos appareils en
**deck de contrôle** — boutons, indicateurs en direct, routines et commande vocale.

Le host lit la **télémétrie gRPC** du jeu, expose l'état en temps réel (WebSocket) et exécute
des **fonctions** (touches, actions de jeu, audio, capture d'écran, etc.) et des **routines**
(automatisations conditionnelles).

```
┌──────────────────────────────  PC de jeu  ──────────────────────────────┐
│  Star Citizen ──gRPC──> TelemetryClient ──> StateStore ──> EventBus     │
│                                              │            │             │
│                                              v            v             │
│                                       RoutineEngine   Functions         │
│                                              │            │             │
│                                              v            v             │
│                    FastAPI host  ── WebSocket (état 10 Hz, événements) ─┤
│                    └── HTTP (config, actions, captures)                 │
└──────────────────────────────────────────────────────────────────────────┘
        │  HTTP + WS (LAN)
        ▼
┌──────────────  App compagnon (navigateur mobile)  ──────────────┐
│  Panneaux · Boutons · Indicateurs live · PTT · Éditeur de deck  │
└──────────────────────────────────────────────────────────────────┘
```

---

## Fonctionnalités

- **Télémétrie Star Citizen** : client gRPC du service `sc.game.telemetry.v1`
  (`TelemetryStream`, `TriggerGameAction`, `ListTriggerableActions`), reconnexion
  automatique, conversion des frames en état plat (`actor.*`, `vehicle.*`, `game.*`) et
  dérivation d'événements (`actor.spawn`, `actor.enter_seat`, …).
- **État partagé** : store plat à clés pointées (`actor.health`, `vehicle.name`, …),
  poussé aux compagnons à 10 Hz via WebSocket.
- **Deck de contrôle** : panneaux avec boutons et indicateurs (valeur, barre, booléen),
  position/dimension libres, éditeur visuel (ajout, sélection, redimensionnement,
  duplication, suppression).
- **Boutons** : action immédiate (fonction/routine), **PTT** (push-to-talk),
  bindings vers fonctions ou routines.
- **Routines** : moteur d'automatisation — étapes `call`, `wait`, `if`, `while`,
  `wait_event`, `loop` ; conditions `and/or/not/exists` ; modes `once`/`queue`/`loop`.
- **Fonctions intégrées** : clavier, actions de jeu, état, audio, capture d'écran,
  fenêtres, applications (voir [Fonctions](#fonctions-intégrées)).
- **Commande vocale (entrée)** : le PTT enregistre le micro vers un fichier WAV
  (`data/voice/`), publie l'événement `voice.recorded` et stocke le chemin dans
  `local.voice_last`. La compréhension (STT + LLM) est volontairement **hors périmètre**
  pour l'instant — `voice.recorded` est le point d'extension.
- **Persistance** : toute la config (panneaux, layouts, fonctions, routines, réglages)
  est écrite en JSON dans `data/`.

---

## Installation

Prérequis : **Python 3.10+** (testé sur 3.14), Windows pour les fonctions locales
(clavier, audio, capture d'écran).

```bash
cd starcommand
pip install -r requirements.txt
```

> `sounddevice` apporte la capture micro (PortAudio inclus dans la wheel Windows).

---

## Lancement

```bash
python run.py
```

Options :

| Option | Défaut | Description |
|---|---|---|
| `--host` | `0.0.0.0` | Adresse d'écoute de l'API |
| `--port` | `8090` | Port de l'API |
| `--telemetry-host` | `127.0.0.1` | Adresse gRPC de Star Citizen |
| `--telemetry-port` | `15000` | Port gRPC de Star Citizen |
| `--data-dir` | `./data` | Dossier de données (config, captures, voix) |
| `--log-level` | `INFO` | Niveau de log |

Puis, sur chaque téléphone/tablette, ouvrir dans le navigateur :

```
http://<ip-du-pc>:8090/
```

Plusieurs appareils peuvent être connectés en même temps (chacun est un « écran »).
Le paramètre `?layout=<id>` permet de charger un layout donné.

### Sans Star Citizen (démo / tests)

Un serveur gRPC mock reproduit la télémétrie du jeu :

```bash
python mock_sc.py --port 15999
python run.py --telemetry-port 15999
```

---

## Configuration du deck

Tout se pilote depuis l'app compagnon (bouton **Éditer**) ou via l'API HTTP.

### Entités

- **Panneaux** : conteneurs de la grille. Chaque panneau a une liste d'**éléments**.
- **Éléments** :
  - `button` : `label`, `icon`, `color`, `ptt` (bool), `bind` (`{kind, id, params}`).
  - `indicator` : `label`, `path` (clé d'état), `kind` (`value`/`bar`/`bool`),
    `min`/`max`, `decimals`, `unit`, `color`.
- **Layouts** : assemblent des panneaux par « écran » (onglets de navigation).
- **Fonctions** : fonctions intégrées + fonctions personnalisées (séquence d'étapes).
- **Routines** : automatisations (voir plus bas).

### Bindings de boutons

```json
{ "kind": "function", "id": "key.tap", "params": { "key": "f" } }
{ "kind": "routine",  "id": "<routine-id>" }
```

### Routines

Une routine est une liste d'étapes. Exemple :

```json
{
  "name": "Alerte santé",
  "mode": "loop",
  "steps": [
    { "op": "wait_event", "event": "actor.spawn", "timeout": 60 },
    { "op": "if",
      "cond": { "op": "lt", "path": "actor.health", "value": 30 },
      "then": [ { "op": "call", "target": "toast", "params": { "message": "Santé basse !" } } ] }
  ]
}
```

Types d'étapes : `call`, `wait`, `if` (`then`/`else`), `while`, `wait_event`, `loop`.
Conditions : `eq`, `ne`, `lt`, `le`, `gt`, `ge`, `exists`, `and`, `or`, `not`.

---

## Fonctions intégrées

| Fonction | Paramètres | Description |
|---|---|---|
| `key.tap` | `key` | Appuie sur une touche (press + release) |
| `key.press` | `key` | Appuie sans relâcher |
| `key.release` | `key` | Relâche une touche |
| `game.action` | `action` | Déclenche une action de jeu (via `TriggerGameAction`) |
| `state.set` | `path`, `value` | Écrit une clé d'état |
| `state.clear` | `path` | Supprime une clé d'état |
| `audio.set_default` | `device` | Change le périphérique audio par défaut |
| `audio.list` | — | Liste les périphériques audio |
| `screen.capture` | `name?` | Capture l'écran vers `data/screenshots/` |
| `wait` | `seconds` | Pause |
| `event.emit` | `event`, `data?` | Publie un événement |
| `log` | `message`, `level?` | Journalise |
| `toast` | `message`, `duration?` | Notification aux compagnons |
| `window.focus` | `title` | Met une fenêtre au premier plan |
| `app.launch` | `app` | Lance une application |
| `noop` | — | Ne rien faire |

Les fonctions personnalisées sont des séquences d'étapes de routine qui appellent ces
fonctions ; elles apparaissent dans le même sélecteur que les intégrées.

---

## API

### HTTP

| Méthode | Route | Description |
|---|---|---|
| `GET` | `/api/status` | Version, uptime, télémétrie, clients |
| `GET` | `/api/state` | Snapshot de l'état |
| `GET` | `/api/actions` | Actions de jeu déclençables |
| `GET` | `/api/audio/devices` | Périphériques audio |
| `GET/POST` | `/api/{panels,layouts,functions,routines}` | Liste / crée |
| `GET/PUT/DELETE` | `/api/{entity}/{id}` | Lit / met à jour / supprime |
| `POST` | `/api/{entity}/{id}/duplicate` | Duplique |
| `GET/PUT` | `/api/settings` | Réglages globaux |
| `POST` | `/api/run` | Exécute une fonction/routine |
| `POST` | `/api/routines/{id}/stop` | Arrête une routine |
| `GET` | `/api/routines/status` | État des routines |
| `POST` | `/api/events` | Publie un événement |
| `POST` | `/api/screen/capture` | Capture l'écran |
| `GET` | `/`, `/app.js`, `/styles.css` | App compagnon |

### WebSocket (`/ws`)

**Reçu par le host** (depuis un compagnon) :

| `type` | Champs | Effet |
|---|---|---|
| `hello` | `name` | Identifie le client |
| `button` | `panel`, `element`, `action` (`press`/`release`) | Bouton |
| `ptt` | `state` (`true`/`false`) | PTT → capture vocale |
| `run` | `kind`, `id`, `params` | Exécute une cible |
| `event` | `event`, `data` | Publie un événement |

**Émis par le host** (vers les compagnons) : `hello`, `state` (10 Hz), `event`, `log`,
`toast`, `routine_status`, `config_changed`.

---

## Commande vocale

Le bouton **PTT** (ou le message WS `ptt`) enregistre le périphérique d'entrée par défaut :

- `ui.ptt_start` → démarrage de la capture
- `ui.ptt_stop` → arrêt, écriture du WAV dans `data/voice/`, publication de
  `voice.recorded` (`{path}`) et mise à jour de `local.voice_last`.

La chaîne complète (reconnaissance vocale + LLM) est prévue mais **hors périmètre** de
cette version : il suffit d'abonner un consommateur à `voice.recorded` pour brancher un
STT (ex. Whisper) puis un LLM.

---

## Tests

```bash
# E2E : pipeline complet (télémétrie -> état -> WS -> API -> routines -> fonctions -> persistance)
python tests/test_e2e.py          # 52 vérifications

# UI : DOM de l'app compagnon (jsdom) contre un host réel
node tests/test_ui.js             # 18 vérifications  (nécessite : npm i jsdom ws)
```

Le test UI suppose un host démarré sur le port `8092` (voir `tests/test_ui.js`).

---

## Structure

```
starcommand/
├── run.py                  # point d'entrée (python run.py)
├── mock_sc.py              # serveur gRPC mock de la télémétrie SC
├── requirements.txt
├── starcommand/
│   ├── main.py             # assemblage + boucle de vie
│   ├── api.py              # FastAPI : WS + HTTP + UI
│   ├── telemetry_client.py # client gRPC SC (reconnexion, frames -> état)
│   ├── state.py            # StateStore (dict plat, clés pointées)
│   ├── events.py           # EventBus (pub/sub, motifs, wait_event)
│   ├── functions.py        # fonctions intégrées + Context
│   ├── routines.py         # moteur de routines
│   ├── config.py           # ConfigStore (panneaux/layouts/fonctions/routines)
│   ├── voice.py            # capture vocale PTT (WAV)
│   ├── telemetry_pb2.py    # protobuf générés (sc.game.telemetry.v1)
│   ├── telemetry_pb2_grpc.py
│   ├── proto/telemetry.proto
│   └── companion/          # app compagnon (vanilla JS, sans dépendance)
│       ├── index.html
│       ├── app.js
│       └── styles.css
└── tests/
    ├── test_e2e.py
    └── test_ui.js
```

---

## Périmètre / suite

- **Fait** : host, télémétrie, état, deck, éditeur, routines, fonctions, PTT→WAV, API,
  persistance, tests E2E + UI.
- **Hors périmètre (volontairement)** : compréhension vocale (STT + LLM), intégration
  Discord. Les points d'extension sont en place (`voice.recorded`, EventBus, fonctions
  personnalisées).


<div align="center">

# 🧾 AI Receipt Scanner

**Application intelligente de numérisation, d'extraction et de validation des tickets de caisse.**

Cloud Computing · Generative AI · LLMOps · Full-Stack Development

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)

![Google Cloud](https://img.shields.io/badge/Google_Cloud-4285F4?style=for-the-badge&logo=googlecloud&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-000000?style=for-the-badge&logo=ollama&logoColor=white)
![Langfuse](https://img.shields.io/badge/Langfuse-LLMOps-8B5CF6?style=for-the-badge)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)

</div>

---

## 📖 Présentation

**AI Receipt Scanner** est une application full-stack permettant d'automatiser la numérisation et l'exploitation des tickets de caisse grâce à l'intelligence artificielle générative.

La solution combine la reconnaissance optique de caractères (OCR), les Large Language Models (LLM) et les pratiques LLMOps afin de transformer des documents non structurés en données métier structurées, exploitables et vérifiables.

L'application intègre une approche **Human-in-the-Loop**, permettant aux caissiers de vérifier et de corriger les informations extraites avant leur validation définitive.

### Objectifs

- Automatiser l'extraction des informations des tickets de caisse.
- Réduire les opérations de saisie manuelle.
- Centraliser et sécuriser les données métier.
- Évaluer la qualité des réponses générées par les LLM.
- Assurer la traçabilité du pipeline d'évaluation.
- Proposer une application conteneurisée et reproductible.

---

## 🏗️ Architecture

L'application repose sur une architecture modulaire séparant l'interface utilisateur, la logique métier, les services Cloud, les modèles d'intelligence artificielle et le pipeline d'évaluation.

<div align="center">
  <img src="docs/images/architecture.png" alt="Architecture globale AI Receipt Scanner" width="100%">
</div>

### Composants principaux

| Composant | Responsabilité |
|---|---|
| Frontend | Interface utilisateur et administration |
| Backend API | Authentification, logique métier et orchestration |
| Google Cloud Storage | Stockage des documents originaux |
| Google Cloud Vision | Extraction du texte par OCR |
| Ollama | Exécution locale des modèles LLM |
| PostgreSQL | Persistance des données métier |
| Langfuse | Observabilité et évaluation des LLM |
| Docker Compose | Orchestration du frontend et du backend |

---

## ✨ Fonctionnalités

### Espace administrateur

- Authentification sécurisée.
- Création des comptes caissiers.
- Consultation et recherche des utilisateurs.
- Activation et désactivation des comptes.
- Tableau de bord des comptes actifs et inactifs.

<div align="center">
  <img src="docs/images/admin-dashboard.png" alt="Interface de gestion des caissiers" width="100%">
  <p><i>Interface d'administration et de gestion des comptes caissiers.</i></p>
</div>

### Espace caissier

- Importation des tickets au format PDF, PNG et JPG.
- Extraction automatique des informations par intelligence artificielle.
- Consultation du document original.
- Modification des données extraites.
- Ajout et modification des articles.
- Validation définitive des tickets.
- Consultation et filtrage de l'historique.
- Verrouillage des tickets confirmés.

<div align="center">
  <img src="docs/images/receipt-extraction.png" alt="Extraction intelligente des données d'un ticket" width="100%">
  <p><i>Extraction automatique et présentation structurée des données d'un ticket de caisse.</i></p>
</div>

---

## 🧠 Pipeline de traitement intelligent

Le traitement d'un ticket repose sur plusieurs étapes complémentaires.

| Étape | Description | Technologie |
|---|---|---|
| 1. Importation | Chargement et validation du document | Streamlit / FastAPI |
| 2. Stockage | Conservation du document original | Google Cloud Storage |
| 3. OCR | Extraction du texte brut | Google Cloud Vision |
| 4. Extraction | Transformation du texte en données structurées | Llama 3.2 |
| 5. Validation technique | Vérification du schéma des données | Pydantic |
| 6. Persistance | Enregistrement du ticket en brouillon | PostgreSQL |
| 7. Vérification humaine | Consultation et correction des informations | Streamlit |
| 8. Confirmation | Validation définitive du ticket | FastAPI |

### Extraction structurée

Le modèle Llama 3.2 transforme le texte issu de l'OCR en un objet JSON structuré contenant notamment :

- Le nom du commerce.
- La date d'achat.
- La devise.
- Le montant hors taxes.
- Le montant de la TVA.
- Le montant toutes taxes comprises.
- Les articles, quantités et prix unitaires.

Les réponses du modèle sont contraintes par un schéma JSON et validées avec Pydantic afin de garantir leur conformité structurelle.

Le prompt demande également au modèle de ne pas inventer les informations absentes du document source.

### Human-in-the-Loop

Les résultats générés par l'intelligence artificielle restent soumis à une validation humaine.

Un ticket suit le cycle de vie suivant :

```mermaid
stateDiagram-v2
    [*] --> DRAFT : Extraction IA
    DRAFT --> DRAFT : Vérification et correction
    DRAFT --> CONFIRMED : Validation humaine
    CONFIRMED --> [*]
```

Une fois confirmé, le ticket devient accessible en lecture seule.

---

## 📊 LLMOps — Évaluation et observabilité

Au-delà de l'intégration d'un LLM, le projet met en œuvre une démarche d'évaluation de la qualité des données générées.

### LLM-as-a-Judge

Un second modèle, **DeepSeek R1**, est utilisé comme évaluateur indépendant du modèle d'extraction.

Le pipeline d'évaluation compare :

- Le texte source issu de l'OCR.
- Les données de référence du Golden Dataset.
- Les données générées par Llama 3.2.

DeepSeek R1 attribue des scores accompagnés de justifications permettant d'analyser les écarts entre les résultats attendus et les résultats générés.

### Pipeline d'évaluation

```mermaid
flowchart LR
    A["Golden Dataset"] --> B["Llama 3.2"]
    B --> C["JSON généré"]
    A --> D["Données de référence"]
    C --> E["DeepSeek R1"]
    D --> E
    A -->|Texte source| E
    E --> F["Scores et justifications"]
    F --> G["Langfuse"]

    style A fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    style B fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95
    style E fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95
    style G fill:#FCE7F3,stroke:#DB2777,color:#831843
```

### Résultats des évaluations

Les scores moyens obtenus sur le Golden Dataset sont les suivants :

| Métrique | Description | Score moyen |
|---|---|---:|
| Accuracy | Exactitude des informations extraites | 86,7 % |
| Completeness | Exhaustivité des informations extraites | 78,3 % |
| Faithfulness | Fidélité au texte source | 83,3 % |
| **Overall Score** | **Score global d'évaluation** | **82,7 %** |

Ces résultats permettent d'identifier les axes d'amélioration du pipeline d'extraction. Ils correspondent aux évaluations réalisées sur le Golden Dataset et ne constituent pas une garantie de performance en production.

<div align="center">
  <img src="docs/images/langfuse-scores.png" alt="Scores des évaluations dans Langfuse" width="100%">
  <p><i>Résultats et justifications des évaluations LLM-as-a-Judge.</i></p>
</div>

### Observabilité avec Langfuse

Langfuse permet de centraliser les informations relatives au pipeline d'évaluation :

- Traçabilité des appels aux modèles.
- Analyse des entrées et sorties.
- Suivi des temps d'exécution.
- Visualisation des scores d'évaluation.
- Consultation des justifications du modèle juge.
- Identification des erreurs et des axes d'amélioration.

<div align="center">
  <img src="docs/images/langfuse-tracing.png" alt="Trace du pipeline d'évaluation dans Langfuse" width="100%">
  <p><i>Trace détaillée des étapes d'extraction et d'évaluation par LLM-as-a-Judge.</i></p>
</div>

---

## 🔐 Sécurité

La sécurité est intégrée à la conception de l'application.

| Mécanisme | Implémentation |
|---|---|
| Authentification | JSON Web Token (JWT) |
| Gestion des sessions | Access Token et Refresh Token |
| Protection des mots de passe | Hachage Argon2id |
| Autorisation | Role-Based Access Control (RBAC) |
| Rôles utilisateurs | Administrateur et Caissier |
| Validation des données | Pydantic |
| Contrôle des fichiers | Formats autorisés et limite de 5 Mo |
| Gestion des secrets | Variables d'environnement |
| Protection des tickets | Verrouillage après confirmation |
| Authentification GCP | Application Default Credentials |

Les identifiants, clés API et fichiers d'authentification Cloud ne doivent jamais être versionnés dans le dépôt Git.

---

## 🛠️ Stack technique

| Domaine | Technologies |
|---|---|
| Langage | Python 3.12 |
| Frontend | Streamlit, Pandas |
| Backend | FastAPI, Uvicorn |
| ORM | SQLAlchemy |
| Base de données | PostgreSQL, Psycopg |
| Validation | Pydantic |
| Cloud | Google Cloud Platform |
| OCR | Google Cloud Vision API |
| Stockage documentaire | Google Cloud Storage |
| Intelligence artificielle | Ollama, Llama 3.2 (3B) |
| LLM-as-a-Judge | DeepSeek R1 (7B) |
| LLMOps | Langfuse, Golden Dataset |
| Sécurité | JWT, Argon2id, RBAC |
| Conteneurisation | Docker, Docker Compose |
| Tests | Pytest |
| Gestion des dépendances | uv |

---

## 📁 Structure du projet

```text
ai-receipt-scanner/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   ├── evaluations/
│   │   ├── golden_dataset.json
│   │   └── run_evaluation.py
│   ├── tests/
│   │   └── test_backend.py
│   └── Dockerfile
├── frontend/
│   ├── pages/
│   │   ├── admin.py
│   │   ├── history.py
│   │   └── scanner.py
│   ├── api_client.py
│   ├── auth.py
│   ├── app.py
│   └── Dockerfile
├── docs/
│   └── images/
├── samples/
│   └── receipts/
├── .streamlit/
│   └── config.toml
├── .env.example
├── .gitignore
├── .dockerignore
├── docker-compose.yml
├── pyproject.toml
├── uv.lock
└── README.md
```

---

## 🚀 Installation et démarrage

### Prérequis

- Python 3.12+
- uv
- Docker et Docker Compose
- PostgreSQL
- Ollama
- Google Cloud CLI
- Un projet Google Cloud avec les API Cloud Vision et Cloud Storage activées
- Un compte Langfuse pour les évaluations et l'observabilité

### 1. Cloner le projet

```bash
git clone https://github.com/denisbyte/ai-receipt-scanner.git
cd ai-receipt-scanner
```

### 2. Configurer les variables d'environnement

```bash
cp .env.example .env
```

Renseigner les variables nécessaires dans le fichier `.env`.

| Variable | Description |
|---|---|
| `POSTGRES_HOST` | Adresse du serveur PostgreSQL |
| `POSTGRES_PORT` | Port PostgreSQL |
| `POSTGRES_USER` | Utilisateur PostgreSQL |
| `POSTGRES_PASSWORD` | Mot de passe PostgreSQL |
| `POSTGRES_DB` | Nom de la base de données |
| `JWT_SECRET_KEY` | Clé secrète JWT |
| `ADMIN_EMAIL` | Adresse email administrateur |
| `ADMIN_PASSWORD` | Mot de passe administrateur |
| `GOOGLE_CLOUD_PROJECT` | Identifiant du projet GCP |
| `GCS_BUCKET_NAME` | Nom du bucket Cloud Storage |
| `OLLAMA_BASE_URL` | Adresse du serveur Ollama |
| `OLLAMA_MODEL` | Modèle d'extraction |
| `OLLAMA_JUDGE_MODEL` | Modèle d'évaluation |
| `LANGFUSE_PUBLIC_KEY` | Clé publique Langfuse |
| `LANGFUSE_SECRET_KEY` | Clé secrète Langfuse |
| `LANGFUSE_HOST` | Adresse du serveur Langfuse |
| `GCP_CREDENTIALS_PATH` | Chemin local du fichier ADC pour Docker |

### 3. Configurer Google Cloud

S'authentifier avec Google Cloud CLI :

```bash
gcloud auth application-default login
```

Sélectionner le projet :

```bash
gcloud config set project YOUR_PROJECT_ID
```

Activer les API nécessaires :

```bash
gcloud services enable vision.googleapis.com storage.googleapis.com
```

Créer un bucket Cloud Storage si nécessaire :

```bash
gcloud storage buckets create gs://YOUR_BUCKET_NAME \
  --location=EU \
  --project=YOUR_PROJECT_ID
```

Sous Linux, définir le chemin des identifiants GCP :

```bash
export GCP_CREDENTIALS_PATH="$HOME/.config/gcloud/application_default_credentials.json"
```

### 4. Configurer PostgreSQL

Démarrer PostgreSQL et créer une base de données ainsi qu'un utilisateur disposant des permissions nécessaires.

Renseigner les paramètres de connexion correspondants dans le fichier `.env`.

### 5. Configurer Ollama

Télécharger les modèles :

```bash
ollama pull llama3.2:3b
ollama pull deepseek-r1:7b
```

Vérifier leur disponibilité :

```bash
ollama list
```

S'assurer que le serveur Ollama est démarré :

```bash
curl http://localhost:11434/api/tags
```

### 6. Démarrer avec Docker Compose

```bash
docker compose config --quiet
docker compose up -d --build
```

Vérifier l'état des conteneurs :

```bash
docker compose ps
```

Consulter les logs :

```bash
docker compose logs -f backend frontend
```

### Accéder à l'application

| Service | Adresse |
|---|---|
| Interface Streamlit | http://localhost:8501 |
| Documentation Swagger | http://localhost:8000/docs |
| Documentation ReDoc | http://localhost:8000/redoc |

> PostgreSQL et Ollama sont exécutés sur la machine hôte dans la configuration de déploiement actuelle. Les services frontend et backend sont conteneurisés avec Docker Compose.

### Arrêter l'application

```bash
docker compose down
```

---

## 💻 Exécution en développement

Installer les dépendances :

```bash
uv sync
```

Démarrer le backend depuis la racine du projet :

```bash
cd backend
uv run uvicorn app.main:app --reload
```

Dans un second terminal, démarrer le frontend depuis la racine :

```bash
uv run streamlit run frontend/app.py
```

---

## 🧪 Tests automatisés

Le projet intègre des tests automatisés avec Pytest couvrant notamment les composants critiques de sécurité et d'intelligence artificielle.

| Test | Objectif |
|---|---|
| Argon2id | Vérification du hachage des mots de passe |
| JWT | Vérification de la gestion des tokens |
| Extraction LLM | Validation de l'extraction avec un modèle simulé |
| LLM-as-a-Judge | Validation des scores d'évaluation |

Exécuter les tests :

```bash
cd backend
uv run python -m pytest tests/ -v
```

Les tests utilisant des simulations permettent de vérifier certains composants sans solliciter systématiquement les modèles locaux ou les services Cloud.

---

## 📈 Exécution des évaluations LLM

Configurer les identifiants Langfuse dans le fichier `.env`, puis exécuter :

```bash
cd backend
uv run python -m evaluations.run_evaluation
```

Le script réalise les opérations suivantes :

1. Chargement du Golden Dataset.
2. Extraction structurée avec Llama 3.2.
3. Évaluation des résultats avec DeepSeek R1.
4. Calcul des scores moyens.
5. Transmission des traces et des scores à Langfuse.

Les résultats sont consultables depuis :

[Langfuse Cloud](https://cloud.langfuse.com)

---

## ☁️ Approche Cloud hybride

Le projet adopte une architecture hybride combinant des services Cloud managés et des modèles d'intelligence artificielle exécutés localement.

Google Cloud fournit les services OCR et de stockage documentaire, tandis qu'Ollama permet d'exécuter les modèles LLM sans dépendre d'une API d'inférence distante.

Cette approche permet de limiter les coûts d'inférence, de conserver la maîtrise des modèles utilisés et de faciliter leur remplacement.

Les services Google Cloud restent soumis à leurs propres conditions de facturation.

---



---

## 👨‍💻 Auteur

**Denis AFOH**

[![GitHub](https://img.shields.io/badge/GitHub-denisbyte-181717?style=for-the-badge&logo=github)](https://github.com/denisbyte)

---

<div align="center">

**AI Receipt Scanner**

From unstructured documents to intelligent, structured and validated data.

</div>

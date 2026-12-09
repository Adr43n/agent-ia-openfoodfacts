# 🤖 Agent IA Open Food Facts

Agent conversationnel qui répond à des questions sur des produits alimentaires à partir d'une base **Open Food Facts nettoyée** (7 585 produits). Il choisit lui-même les bons outils (recherche sémantique, SQL, API Open Food Facts, calcul du Nutri-Score…) puis rédige une réponse justifiée avec **Mistral**.

> Projet de groupe réalisé dans le cadre de la **SAÉ S4 – Aide à la décision** (BUT Informatique, parcours données, IUT de Toulouse, 2026).

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?style=flat-square&logo=langchain&logoColor=white)
![FAISS](https://img.shields.io/badge/RAG-FAISS-0467DF?style=flat-square)
![Mistral](https://img.shields.io/badge/LLM-Mistral-FF7000?style=flat-square)

---

## Ce que l'agent sait faire

| Question type | Exemple | Outil utilisé |
|---|---|---|
| Proposer une catégorie manquante | *« Ce produit n'a pas de catégorie claire. Peux-tu en proposer une ? »* | RAG + produits voisins |
| Expliquer un additif | *« Explique l'additif E330 en t'appuyant sur une source fiable. »* | Référentiel d'additifs (sources Open Food Facts) |
| Trouver des produits mieux notés | *« Trouve des produits similaires mieux notés. »* | Similarité TF-IDF + filtre Nutri-Score |
| Vérifier un Nutri-Score | *« Ce Nutri-Score est-il cohérent avec les valeurs nutritionnelles ? »* | Estimation du Nutri-Score |
| Estimer un Nutri-Score absent | *« Peux-tu estimer un score à partir de ses nutriments ? »* | Calcul à partir des nutriments / 100 g |
| Compléter un pays d'origine | *« Le pays d'origine manque pour le code-barres 3017620422003. »* | API Open Food Facts |

Chaque réponse suit le même format : **Réponse**, **Proposition d'enrichissement** de la fiche produit, et **Justification** (chiffres et sources utilisés). L'agent a pour consigne de ne rien inventer : si une donnée manque, il le dit.

## Comment ça marche

```mermaid
flowchart LR
    Q[Question] --> I[Détection de l'intention]
    I --> R[Boucle ReAct<br/>4 étapes max]
    R --> T1[RAG FAISS<br/>all-MiniLM-L6-v2]
    R --> T2[SQLite<br/>cache local]
    R --> T3[API<br/>Open Food Facts]
    R --> T4[Nutri-Score<br/>estimation / cohérence]
    R --> T5[Similarité<br/>TF-IDF]
    R --> T6[Additifs]
    T1 & T2 & T3 & T4 & T5 & T6 --> P[Dossier de preuves]
    P --> M[Mistral small<br/>synthèse]
    M --> A[Réponse · Enrichissement · Justification]
```

- **RAG** : chaque produit est transformé en fiche texte, vectorisée avec `sentence-transformers/all-MiniLM-L6-v2` et indexée dans **FAISS**. L'index est construit au premier lancement puis réutilisé.
- **SQL** : les données sont aussi chargées dans une base **SQLite** locale pour les requêtes exactes (produits sans pays, recherche par nom…).
- **Mémoire** : l'agent garde les derniers échanges pour comprendre les questions de suivi.
- **Mode dégradé** : sans clé Mistral, il répond quand même à partir des preuves collectées, sans reformulation par le LLM.

## Lancer le projet

```bash
git clone https://github.com/Adr43n/agent-ia-openfoodfacts.git
cd agent-ia-openfoodfacts
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env             # puis ajouter votre clé MISTRALAI_API_KEY
python main.py                   # mode questions / réponses
python demo.py                   # les 6 scénarios de démonstration
```

## Structure

```
agent_langchain.py     # l'agent : intentions, boucle ReAct, mémoire, synthèse Mistral
RAG_environment.py     # chargement des données, embeddings, index FAISS
tools/
  rag_tool.py          # recherche sémantique
  sql_tool.py          # cache et requêtes SQLite
  api_tool.py          # API Open Food Facts (fiche produit, origine)
  nutrition_tool.py    # estimation et cohérence du Nutri-Score
  similarity_tool.py   # produits similaires (TF-IDF + cosinus)
  additife_tool.py     # explication des additifs
data/
  openfoodfacts_nettoye.csv   # 7 585 produits, 24 colonnes, après nettoyage
main.py / demo.py
```

## Données

Les données proviennent d'[Open Food Facts](https://world.openfoodfacts.org), sous licence [Open Database License (ODbL)](https://opendatacommons.org/licenses/odbl/1-0/). Le fichier `data/openfoodfacts_nettoye.csv` est l'extrait nettoyé produit pendant la SAÉ : colonnes utiles conservées, valeurs nutritionnelles pour 100 g, Nutri-Score, catégories, pays et additifs.

## Limites et pistes

- La détection d'intention repose sur des mots-clés : une classification par le LLM serait plus robuste.
- Le référentiel d'additifs est volontairement réduit ; il pourrait interroger directement la taxonomie Open Food Facts.
- L'estimation du Nutri-Score suit une version simplifiée de l'algorithme officiel.

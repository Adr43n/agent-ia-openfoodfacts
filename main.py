"""Agent nutritionnel Open Food Facts - mode interactif."""
from agent_langchain import NutritionAgent


def main() -> None:
    print("Chargement de l'agent (le premier lancement construit l'index FAISS)...")
    agent = NutritionAgent()
    print("\nAgent nutritionnel Open Food Facts - tape q pour quitter\n")
    while True:
        question = input("Question : ").strip()
        if question.lower() in ("q", "quit", "exit"):
            break
        if not question:
            continue
        produit = input("Produit ou code-barres (Entree si aucun) : ").strip() or None
        codebarres = produit if produit and produit.isdigit() else None
        indice = None if codebarres else produit
        print("\nRecherche en cours...\n")
        resultat = agent.demander(question, indiceProduit=indice, codebarres=codebarres)
        print(resultat["reponse"])
        print("\n" + "-" * 60 + "\n")


if __name__ == "__main__":
    main()

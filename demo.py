"""Lance les 6 scenarios de demonstration de l'agent."""
from agent_langchain import executerDemo

if __name__ == "__main__":
    for resultat in executerDemo():
        print("=" * 80)
        print("QUESTION :", resultat["question"])
        print("INTENTION :", resultat["intention"])
        print()
        print(resultat["reponse"])
        print()

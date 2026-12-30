
from rdkit import Chem
from rdkit.Chem import rdChemReactions


# Reaction rules supported by the application
REACTION_RULES = {
    "Schiff Base Formation": {
        "description": "Primary amine + aldehyde",
        "candidate_pattern": "[N;H2]",
        "reagent_type": "aldehyde",
        "smarts": (
            "[N;H2:1].[C;H1:2](=[O])[#6:3]"
            ">>[N:1]=[C:2][#6:3]"
        )
    },

    "Amide Formation": {
        "description": "Primary amine + acyl chloride",
        "candidate_pattern": "[N;H2]",
        "reagent_type": "acyl_chloride",
        "smarts": (
            "[N;H2:1].[C:2](=[O:3])[Cl:4]"
            ">>[N:1][C:2]=[O:3]"
        )
    },

    "Ester Formation": {
        "description": "Hydroxyl + acyl chloride",
        "candidate_pattern": "[O;H1]",
        "reagent_type": "acyl_chloride",
        "smarts": (
            "[O;H1:1].[C:2](=[O:3])[Cl:4]"
            ">>[O:1][C:2]=[O:3]"
        )
    }
}


def get_compatible_reactions(candidate_smiles):
    """Identify reaction types compatible with a candidate."""

    molecule = Chem.MolFromSmiles(candidate_smiles)

    if molecule is None:
        return []

    compatible = []

    for name, rule in REACTION_RULES.items():
        pattern = Chem.MolFromSmarts(rule["candidate_pattern"])

        if pattern and molecule.HasSubstructMatch(pattern):
            compatible.append(name)

    return compatible


def generate_reaction_product(
    candidate_smiles,
    reagent_smiles,
    reaction_name
):
    """Generate a product using a selected reaction rule."""

    candidate = Chem.MolFromSmiles(candidate_smiles)
    reagent = Chem.MolFromSmiles(reagent_smiles)

    if candidate is None or reagent is None:
        return None, "Invalid reactant structure."

    if reaction_name not in REACTION_RULES:
        return None, "Unsupported reaction type."

    rule = REACTION_RULES[reaction_name]

    candidate_pattern = Chem.MolFromSmarts(
        rule["candidate_pattern"]
    )

    if not candidate.HasSubstructMatch(candidate_pattern):
        return None, "Candidate does not contain the required functional group."

    reaction = rdChemReactions.ReactionFromSmarts(
        rule["smarts"]
    )

    try:
        product_sets = reaction.RunReactants(
            (candidate, reagent)
        )

        valid_products = {}

        for product_set in product_sets:
            product = product_set[0]

            try:
                Chem.SanitizeMol(product)

                smiles = Chem.MolToSmiles(
                    product,
                    canonical=True
                )

                valid_products[smiles] = product

            except Exception:
                continue

        if not valid_products:
            return None, "No chemically valid product was generated."

        first_smiles = sorted(valid_products.keys())[0]

        return (
            valid_products[first_smiles],
            "Reaction product generated successfully."
        )

    except Exception as error:
        return None, f"Reaction failed: {str(error)}"

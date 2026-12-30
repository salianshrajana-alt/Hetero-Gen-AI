
from rdkit import Chem
from itertools import product


BUILDING_BLOCKS = {
    "Methyl": "C",
    "Ethyl": "CC",
    "Hydroxyl": "O",
    "Methoxy": "OC",
    "Amino": "N",
    "Fluoro": "F",
    "Chloro": "Cl",
    "Cyano": "C#N",
    "Carbamide": "C(=O)N",
    "Carboxyl": "C(=O)O",
    "Phenyl": "c1ccccc1"
}


def attach_group(scaffold_smiles, group_smiles):
    """
    Attaches one functional group to a scaffold
    at its marked [*] attachment point.
    """

    scaffold = Chem.MolFromSmiles(scaffold_smiles)
    fragment = Chem.MolFromSmiles(group_smiles)

    if scaffold is None or fragment is None:
        raise ValueError("Invalid scaffold or functional group.")

    dummy_atoms = [
        atom.GetIdx()
        for atom in scaffold.GetAtoms()
        if atom.GetAtomicNum() == 0
    ]

    if len(dummy_atoms) != 1:
        raise ValueError(
            "Scaffold must contain exactly one attachment point."
        )

    dummy_index = dummy_atoms[0]

    neighbors = scaffold.GetAtomWithIdx(
        dummy_index
    ).GetNeighbors()

    if len(neighbors) != 1:
        raise ValueError("Invalid scaffold attachment point.")

    attachment_index = neighbors[0].GetIdx()
    fragment_start = scaffold.GetNumAtoms()

    combined = Chem.CombineMols(scaffold, fragment)
    editable = Chem.RWMol(combined)

    editable.AddBond(
        attachment_index,
        fragment_start,
        Chem.BondType.SINGLE
    )

    editable.RemoveAtom(dummy_index)

    molecule = editable.GetMol()

    Chem.SanitizeMol(molecule)

    canonical_smiles = Chem.MolToSmiles(molecule)

    return molecule, canonical_smiles


def generate_candidates(scaffold_smiles, selected_groups):
    """
    Generates one candidate for each selected
    functional group using the selected scaffold.
    """

    candidates = []

    for group_name in selected_groups:

        if group_name not in BUILDING_BLOCKS:
            continue

        group_smiles = BUILDING_BLOCKS[group_name]

        try:

            molecule, smiles = attach_group(
                scaffold_smiles,
                group_smiles
            )

            candidates.append({
                "group": group_name,
                "smiles": smiles,
                "molecule": molecule
            })

        except Exception as error:

            candidates.append({
                "group": group_name,
                "smiles": None,
                "molecule": None,
                "error": str(error)
            })

    return candidates

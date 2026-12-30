
from rdkit import Chem


def validate_smiles(smiles):
    """
    Checks whether a SMILES string represents
    a chemically valid molecular structure.
    """

    if not smiles or not smiles.strip():
        return False, None, "SMILES input is empty."

    try:
        molecule = Chem.MolFromSmiles(smiles.strip())

        if molecule is None:
            return False, None, "Invalid molecular structure."

        Chem.SanitizeMol(molecule)

        canonical_smiles = Chem.MolToSmiles(molecule)

        return True, molecule, canonical_smiles

    except Exception as error:
        return False, None, str(error)


def validate_scaffold(scaffold_smiles):
    """
    Checks whether a scaffold has exactly
    one valid attachment point.
    """

    molecule = Chem.MolFromSmiles(scaffold_smiles)

    if molecule is None:
        return False

    dummy_atoms = [
        atom for atom in molecule.GetAtoms()
        if atom.GetAtomicNum() == 0
    ]

    return len(dummy_atoms) == 1

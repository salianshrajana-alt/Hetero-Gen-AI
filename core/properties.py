
from rdkit.Chem import Descriptors
from rdkit.Chem import rdMolDescriptors
from rdkit.Chem import Crippen


def calculate_properties(molecule):
    """
    Calculates physicochemical properties
    of a molecular structure using RDKit.
    """

    if molecule is None:
        raise ValueError("No valid molecule provided.")

    properties = {
        "Molecular Formula":
            rdMolDescriptors.CalcMolFormula(molecule),

        "Molecular Weight":
            round(Descriptors.MolWt(molecule), 2),

        "LogP":
            round(Crippen.MolLogP(molecule), 2),

        "TPSA":
            round(Descriptors.TPSA(molecule), 2),

        "H-Bond Donors":
            rdMolDescriptors.CalcNumHBD(molecule),

        "H-Bond Acceptors":
            rdMolDescriptors.CalcNumHBA(molecule),

        "Rotatable Bonds":
            rdMolDescriptors.CalcNumRotatableBonds(molecule),

        "Number of Atoms":
            molecule.GetNumAtoms(),

        "Number of Rings":
            rdMolDescriptors.CalcNumRings(molecule)
    }

    return properties

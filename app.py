
import streamlit as st
import pandas as pd
from rdkit import Chem
from rdkit.Chem import Draw

from data.scaffolds import SCAFFOLDS
from core.generator import BUILDING_BLOCKS, generate_candidates
from core.validation import validate_smiles
from core.properties import calculate_properties


# ---------------- PAGE SETTINGS ----------------

st.set_page_config(
    page_title="HETERO-GEN AI",
    page_icon="🧬",
    layout="wide"
)


# ---------------- SESSION STATE ----------------

if "navigation_page" not in st.session_state:
    st.session_state.navigation_page = "Dashboard"

if "scaffold_choice" not in st.session_state:
    st.session_state.scaffold_choice = "Pyridine"

if "candidates" not in st.session_state:
    st.session_state.candidates = []

if "library" not in st.session_state:
    st.session_state.library = []

if "selected_candidate" not in st.session_state:
    st.session_state.selected_candidate = None


def navigate_to(page):
    st.session_state.navigation_page = page


def select_scaffold(name):
    st.session_state.scaffold_choice = name
    st.session_state.navigation_page = "Molecule Generator"


# ---------------- DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background-color: #f5f2e9;
    color: #173d38;
}
[data-testid="stSidebar"] {
    background-color: #12332f;
}
[data-testid="stSidebar"] * {
    color: #ffffff;
}
h1, h2, h3 {
    color: #174b43;
}
.stButton > button {
    background-color: #174b43;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 10px 18px;
}
.stButton > button:hover {
    background-color: #28685c;
    color: white;
}
</style>
""", unsafe_allow_html=True)


# ---------------- SIDEBAR NAVIGATION ----------------

with st.sidebar:
    st.markdown("# 🧬 HETERO-GEN AI")
    st.caption("MOLECULAR RESEARCH WORKSPACE")
    st.divider()

    pages = [
        "Dashboard",
        "Scaffold Explorer",
        "Molecule Generator",
        "Candidate Library",
        "Structure Validation",
        "Property Analysis"
    ]

    page = st.radio(
        "WORKSPACE",
        pages,
        key="navigation_page"
    )


# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.title("HETERO-GEN AI")
    st.subheader("Heterocyclic Molecular Design & Virtual Analysis")

    st.divider()

    st.markdown("### Welcome to your molecular research workspace")

    st.write(
        "Explore heterocyclic scaffolds, generate candidate molecules, "
        "validate chemical structures and analyze their physicochemical properties."
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Available Scaffolds", len(SCAFFOLDS))

    with col2:
        st.metric("Generated Candidates", len(st.session_state.candidates))

    with col3:
        st.metric("Saved Molecules", len(st.session_state.library))

    st.divider()

    st.subheader("Research Modules")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 🧪 Scaffold Explorer")
        st.write("Explore heterocyclic ring systems and inspect their chemical structures.")
        st.button(
            "OPEN SCAFFOLD EXPLORER",
            on_click=navigate_to,
            args=("Scaffold Explorer",),
            use_container_width=True
        )

    with col2:
        st.markdown("#### ⚗️ Molecule Generator")
        st.write("Generate candidate molecules using selected scaffolds and functional groups.")
        st.button(
            "OPEN MOLECULE GENERATOR",
            on_click=navigate_to,
            args=("Molecule Generator",),
            use_container_width=True
        )

    col3, col4 = st.columns(2)

    with col3:
        st.markdown("#### 🔬 Structure Validation")
        st.write("Check whether a molecular SMILES structure is chemically valid.")
        st.button(
            "VALIDATE STRUCTURE",
            on_click=navigate_to,
            args=("Structure Validation",),
            use_container_width=True
        )

    with col4:
        st.markdown("#### 📊 Property Analysis")
        st.write("Calculate molecular weight, LogP, TPSA and other descriptors.")
        st.button(
            "ANALYZE PROPERTIES",
            on_click=navigate_to,
            args=("Property Analysis",),
            use_container_width=True
        )


# ---------------- SCAFFOLD EXPLORER ----------------

elif page == "Scaffold Explorer":

    st.title("Scaffold Explorer")
    st.write("Explore heterocyclic ring systems and their molecular structures.")

    for name, details in SCAFFOLDS.items():

        with st.container(border=True):

            col1, col2 = st.columns([1, 3])

            molecule = Chem.MolFromSmiles(details["smiles"])

            with col1:
                if molecule:
                    preview = Chem.DeleteSubstructs(
                        molecule,
                        Chem.MolFromSmarts("[#0]")
                    )
                    st.image(Draw.MolToImage(preview, size=(220, 180)))

            with col2:
                st.subheader(name)
                st.write(f"Ring size: {details['ring_size']}")
                st.write(f"Heteroatoms: {details['heteroatoms']}")

                st.button(
                    f"SELECT {name.upper()}",
                    key=f"scaffold_{name}",
                    on_click=select_scaffold,
                    args=(name,)
                )


# ---------------- MOLECULE GENERATOR ----------------

elif page == "Molecule Generator":

    st.title("Molecule Generator")
    st.write("Generate candidate molecules from heterocyclic scaffolds.")

    scaffold_name = st.selectbox(
        "Choose heterocyclic scaffold",
        list(SCAFFOLDS.keys()),
        key="scaffold_choice"
    )

    selected_groups = st.multiselect(
        "Select functional groups",
        list(BUILDING_BLOCKS.keys()),
        default=["Amino", "Hydroxyl"]
    )

    if st.button("GENERATE CANDIDATES", use_container_width=True):

        scaffold_smiles = SCAFFOLDS[scaffold_name]["smiles"]

        st.session_state.candidates = generate_candidates(
            scaffold_smiles,
            selected_groups
        )

        st.session_state.selected_candidate = None

    if st.session_state.candidates:

        st.divider()
        st.subheader("Generated Candidates")

        for index, candidate in enumerate(st.session_state.candidates):

            with st.container(border=True):

                st.markdown(f"### Candidate {index + 1}: {candidate['group']}")

                if candidate.get("molecule") is not None:

                    col1, col2 = st.columns([1, 2])

                    with col1:
                        st.image(
                            Draw.MolToImage(candidate["molecule"], size=(250, 200))
                        )

                    with col2:
                        st.write("SMILES")
                        st.code(candidate["smiles"])

                        st.button(
                            "INSPECT CANDIDATE",
                            key=f"inspect_{index}",
                            on_click=lambda i=index: setattr(
                                st.session_state,
                                "selected_candidate",
                                i
                            )
                        )

                else:
                    st.error(candidate.get("error", "Generation failed."))

    selected_index = st.session_state.selected_candidate

    if selected_index is not None and selected_index < len(st.session_state.candidates):

        candidate = st.session_state.candidates[selected_index]

        if candidate.get("molecule") is not None:

            st.divider()
            st.subheader("Candidate Inspection")

            st.image(Draw.MolToImage(candidate["molecule"], size=(350, 280)))

            st.write("SMILES")
            st.code(candidate["smiles"])

            properties = calculate_properties(candidate["molecule"])

            st.write("### Molecular Properties")
            st.dataframe(
                pd.DataFrame(
                    properties.items(),
                    columns=["Property", "Value"]
                ),
                use_container_width=True,
                hide_index=True
            )

            if st.button("SAVE TO CANDIDATE LIBRARY"):
                st.session_state.library.append({
                    "Group": candidate["group"],
                    "SMILES": candidate["smiles"],
                    **properties
                })
                st.success("Candidate saved successfully!")


# ---------------- CANDIDATE LIBRARY ----------------

elif page == "Candidate Library":

    st.title("Candidate Library")
    st.write("View your saved molecular candidates.")

    if st.session_state.library:

        df = pd.DataFrame(st.session_state.library)

        st.dataframe(df, use_container_width=True)

        st.download_button(
            "DOWNLOAD LIBRARY AS CSV",
            data=df.to_csv(index=False),
            file_name="heterogen_candidate_library.csv",
            mime="text/csv"
        )

    else:
        st.info("No saved candidates yet. Generate and save molecules first.")


# ---------------- STRUCTURE VALIDATION ----------------

elif page == "Structure Validation":

    st.title("Structure Validation")
    st.write("Enter a SMILES string to check its chemical validity.")

    smiles_input = st.text_area(
        "Enter molecular SMILES",
        placeholder="Example: c1ccncc1"
    )

    if st.button("VALIDATE STRUCTURE"):

        valid, molecule, result = validate_smiles(smiles_input)

        if valid:

            st.success("Valid molecular structure!")

            st.write("Canonical SMILES")
            st.code(result)

            st.image(Draw.MolToImage(molecule, size=(350, 280)))

        else:
            st.error(result)


# ---------------- PROPERTY ANALYSIS ----------------

elif page == "Property Analysis":

    st.title("Property Analysis")
    st.write("Calculate physicochemical properties from a SMILES structure.")

    smiles_input = st.text_area(
        "Enter molecular SMILES",
        placeholder="Example: c1ccncc1",
        key="property_smiles"
    )

    if st.button("CALCULATE PROPERTIES"):

        valid, molecule, result = validate_smiles(smiles_input)

        if valid:

            properties = calculate_properties(molecule)

            st.success("Properties calculated successfully!")

            st.dataframe(
                pd.DataFrame(
                    properties.items(),
                    columns=["Property", "Value"]
                ),
                use_container_width=True,
                hide_index=True
            )

        else:
            st.error(result)


# ---------------- FOOTER ----------------

st.divider()
st.caption("HETERO-GEN AI | Computational Heterocyclic Molecular Design")

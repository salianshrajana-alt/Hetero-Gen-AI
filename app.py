
import streamlit as st
import pandas as pd

from rdkit import Chem
from rdkit.Chem import Draw

from data.scaffolds import SCAFFOLDS
from core.generator import BUILDING_BLOCKS, generate_candidates
from core.validation import validate_smiles
from core.properties import calculate_properties
from core.research_info import get_research_applications
from data.reagents import REAGENTS
from core.reaction import (
    REACTION_RULES,
    get_compatible_reactions,
    generate_reaction_product,
)


# ---------------- PAGE SETTINGS ----------------
st.set_page_config(
    page_title="HETERO-GEN ",
    page_icon="🧬",
    layout="wide",
)


# ---------------- SESSION STATE ----------------
def initialize_state(key, value):
    if key not in st.session_state:
        st.session_state[key] = value


initialize_state("navigation_page", "Dashboard")
initialize_state("scaffold_choice", "Pyridine")
initialize_state("candidates", [])
initialize_state("library", [])
initialize_state("selected_candidate", None)
initialize_state("reaction_product_smiles", None)
initialize_state("reaction_source_smiles", None)
initialize_state("reaction_reagent", None)
initialize_state("reaction_name", None)


def clear_reaction_result():
    st.session_state.reaction_product_smiles = None
    st.session_state.reaction_source_smiles = None
    st.session_state.reaction_reagent = None
    st.session_state.reaction_name = None


def navigate_to(page):
    st.session_state.navigation_page = page


def select_scaffold(name):
    st.session_state.scaffold_choice = name
    st.session_state.navigation_page = "Molecule Generator"
    st.session_state.candidates = []
    st.session_state.selected_candidate = None
    clear_reaction_result()


def select_candidate(index):
    st.session_state.selected_candidate = index
    clear_reaction_result()


# ---------------- DESIGN ----------------
st.markdown(
    """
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
    """,
    unsafe_allow_html=True,
)


# ---------------- SIDEBAR NAVIGATION ----------------
with st.sidebar:
    st.markdown("# 🧬 HETERO-GEN ")
    st.caption("MOLECULAR RESEARCH WORKSPACE")
    st.divider()

    pages = [
        "Dashboard",
        "Scaffold Explorer",
        "Molecule Generator",
        "Candidate Library",
        "Structure Validation",
        "Property Analysis",
    ]

    page = st.radio("WORKSPACE", pages, key="navigation_page")


# ---------------- DASHBOARD ----------------
if page == "Dashboard":
    st.title("HETERO-GEN ")
    st.subheader("AI-Assisted Heterocyclic Molecular Design & Virtual Analysis")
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
            use_container_width=True,
        )

    with col2:
        st.markdown("#### ⚗️ Molecule Generator")
        st.write("Generate candidate molecules using selected scaffolds and functional groups.")
        st.button(
            "OPEN MOLECULE GENERATOR",
            on_click=navigate_to,
            args=("Molecule Generator",),
            use_container_width=True,
        )

    col3, col4 = st.columns(2)
    with col3:
        st.markdown("#### 🔬 Structure Validation")
        st.write("Check whether a molecular SMILES structure is chemically valid.")
        st.button(
            "VALIDATE STRUCTURE",
            on_click=navigate_to,
            args=("Structure Validation",),
            use_container_width=True,
        )

    with col4:
        st.markdown("#### 📊 Property Analysis")
        st.write("Calculate molecular weight, LogP, TPSA and other descriptors.")
        st.button(
            "ANALYZE PROPERTIES",
            on_click=navigate_to,
            args=("Property Analysis",),
            use_container_width=True,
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
                if molecule is not None:
                    preview = Chem.DeleteSubstructs(
                        molecule,
                        Chem.MolFromSmarts("[#0]"),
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
                    args=(name,),
                )


# ---------------- MOLECULE GENERATOR ----------------
elif page == "Molecule Generator":
    st.title("Molecule Generator")
    st.write("Generate candidate molecules from heterocyclic scaffolds.")

    scaffold_name = st.selectbox(
        "Choose heterocyclic scaffold",
        list(SCAFFOLDS.keys()),
        key="scaffold_choice",
    )

    selected_groups = st.multiselect(
        "Select functional groups",
        list(BUILDING_BLOCKS.keys()),
        default=["Amino", "Hydroxyl"],
        key="selected_functional_groups",
    )

    if st.button("GENERATE CANDIDATES", use_container_width=True):
        scaffold_smiles = SCAFFOLDS[scaffold_name]["smiles"]
        st.session_state.candidates = generate_candidates(
            scaffold_smiles,
            selected_groups,
        )
        st.session_state.selected_candidate = None
        clear_reaction_result()

    if st.session_state.candidates:
        st.divider()
        st.subheader("Generated Candidates")

        for index, candidate_item in enumerate(st.session_state.candidates):
            with st.container(border=True):
                st.markdown(
                    f"### Candidate {index + 1}: {candidate_item['group']}"
                )

                if candidate_item.get("molecule") is not None:
                    col1, col2 = st.columns([1, 2])
                    with col1:
                        st.image(
                            Draw.MolToImage(
                                candidate_item["molecule"],
                                size=(250, 200),
                            )
                        )
                    with col2:
                        st.write("SMILES")
                        st.code(candidate_item["smiles"])
                        st.button(
                            "INSPECT CANDIDATE",
                            key=f"inspect_{index}",
                            on_click=select_candidate,
                            args=(index,),
                        )
                else:
                    st.error(candidate_item.get("error", "Generation failed."))

    selected_index = st.session_state.selected_candidate

    if (
        selected_index is not None
        and 0 <= selected_index < len(st.session_state.candidates)
    ):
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
                    columns=["Property", "Value"],
                ),
                use_container_width=True,
                hide_index=True,
            )

            # ---------------- AUTOMATIC REACTION DETECTION ----------------
            st.divider()
            st.subheader("Chemical Reaction Analysis")
            st.write(
                "The application checks the candidate structure for functional "
                "groups covered by the currently implemented reaction rules."
            )

            compatible_reactions = get_compatible_reactions(candidate["smiles"])

            if not compatible_reactions:
                st.info(
                    "No supported reaction types were identified for this candidate. "
                    "The molecule can still be inspected and saved to the library."
                )
            else:
                st.success(
                    f"{len(compatible_reactions)} compatible reaction type(s) identified."
                )

                reaction_name = st.selectbox(
                    "Select Compatible Reaction",
                    compatible_reactions,
                    key=f"reaction_type_{selected_index}",
                )
                reaction_info = REACTION_RULES[reaction_name]
                st.info(reaction_info["description"])

                suitable_reagents = {
                    reagent_name: reagent_details
                    for reagent_name, reagent_details in REAGENTS.items()
                    if reagent_details["type"] == reaction_info["reagent_type"]
                }

                if suitable_reagents:
                    reagent_name = st.selectbox(
                        "Select Reagent",
                        list(suitable_reagents.keys()),
                        key=f"reaction_reagent_{selected_index}_{reaction_name}",
                    )

                    if st.button(
                        "GENERATE REACTION PRODUCT",
                        use_container_width=True,
                        key=f"generate_reaction_{selected_index}",
                    ):
                        product, message = generate_reaction_product(
                            candidate["smiles"],
                            suitable_reagents[reagent_name]["smiles"],
                            reaction_name,
                        )

                        if product is not None:
                            product_smiles = Chem.MolToSmiles(
                                product,
                                canonical=True,
                            )
                            st.session_state.reaction_product_smiles = product_smiles
                            st.session_state.reaction_source_smiles = candidate["smiles"]
                            st.session_state.reaction_reagent = reagent_name
                            st.session_state.reaction_name = reaction_name
                            st.success(message)
                        else:
                            clear_reaction_result()
                            st.error(message)

                    # Show a result only when it belongs to the current selection.
                    result_matches_current_selection = (
                        st.session_state.reaction_product_smiles is not None
                        and st.session_state.reaction_source_smiles == candidate["smiles"]
                        and st.session_state.reaction_name == reaction_name
                        and st.session_state.reaction_reagent == reagent_name
                    )

                    if result_matches_current_selection:
                        product_molecule = Chem.MolFromSmiles(
                            st.session_state.reaction_product_smiles
                        )

                        if product_molecule is not None:
                            st.divider()
                            st.subheader("Final Reaction Product")
                            st.image(
                                Draw.MolToImage(
                                    product_molecule,
                                    size=(400, 300),
                                )
                            )
                            st.write("Final Product SMILES")
                            st.code(st.session_state.reaction_product_smiles)
                            st.write("Reaction:", reaction_name)
                            st.write("Starting molecule:", candidate["group"])
                            st.write("Selected reagent:", reagent_name)
                            

                            st.subheader("Final Product Properties")
                            product_properties = calculate_properties(product_molecule)
                            st.dataframe(
                                pd.DataFrame(
                                    product_properties.items(),
                                    columns=["Property", "Value"],
                                ),
                                use_container_width=True,
                                hide_index=True,
                            )

                            # ---------------- POTENTIAL RESEARCH APPLICATIONS ----------------
                            st.divider()
                            st.subheader("Potential Research Applications")

                            try:
                                applications = get_research_applications(
                                    st.session_state.scaffold_choice,
                                    reaction_name,
                                )

                                if applications:
                                    for category, directions in applications.items():
                                        st.markdown(f"#### {category}")

                                        for direction in directions:
                                            st.write("•", direction)
                                else:
                                    st.info(
                                        "No application suggestions are configured "
                                        "for this scaffold and reaction."
                                    )

                            except Exception as error:
                                st.warning(
                                    "Research application information could not be loaded: "
                                    f"{error}"
                                )


                            

                        else:
                            st.error(
                                "The stored product structure could not be reconstructed."
                            )

                else:
                    st.warning(
                        "No reagent entries are configured for this reaction type."
                    )

            # ---------------- SAVE CANDIDATE ----------------
            if st.button(
                "SAVE TO CANDIDATE LIBRARY",
                key=f"save_candidate_{selected_index}",
            ):
                library_entry = {
                    "Group": candidate["group"],
                    "SMILES": candidate["smiles"],
                    **properties,
                }
                if not any(
                    item["SMILES"] == candidate["smiles"]
                    for item in st.session_state.library
                ):
                    st.session_state.library.append(library_entry)
                    st.success("Candidate saved successfully!")
                else:
                    st.info("This candidate is already in your library.")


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
            mime="text/csv",
        )
    else:
        st.info("No saved candidates yet. Generate and save molecules first.")


# ---------------- STRUCTURE VALIDATION ----------------
elif page == "Structure Validation":
    st.title("Structure Validation")
    st.write("Enter a SMILES string to check its chemical validity.")

    smiles_input = st.text_area(
        "Enter molecular SMILES",
        placeholder="Example: c1ccncc1",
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
        key="property_smiles",
    )

    if st.button("CALCULATE PROPERTIES"):
        valid, molecule, result = validate_smiles(smiles_input)
        if valid:
            properties = calculate_properties(molecule)
            st.success("Properties calculated successfully!")
            st.dataframe(
                pd.DataFrame(
                    properties.items(),
                    columns=["Property", "Value"],
                ),
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.error(result)


# ---------------- FOOTER ----------------
st.divider()
st.caption("HETERO-GEN AI | Computational Heterocyclic Molecular Design")

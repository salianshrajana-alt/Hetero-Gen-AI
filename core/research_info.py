
def get_research_applications(scaffold_name, reaction_name):

    scaffold_applications = {
        "Pyridine": [
            "Medicinal chemistry and heterocyclic drug research",
            "Coordination chemistry and metal-complex studies",
            "Development of functional organic materials"
        ],

        "Pyrazole": [
            "Medicinal chemistry research",
            "Agricultural and agrochemical research",
            "Studies of potentially bioactive compounds"
        ],

        "Imidazole": [
            "Medicinal chemistry and pharmaceutical research",
            "Corrosion inhibition studies",
            "Coordination chemistry and metal-complex research"
        ],

        "Oxazole": [
            "Medicinal chemistry research",
            "Development of functional organic materials",
            "Heterocyclic compound synthesis research"
        ],

        "Thiazole": [
            "Medicinal and pharmaceutical chemistry research",
            "Corrosion inhibition studies",
            "Organic materials research"
        ],

        "Quinazoline": [
            "Medicinal chemistry research",
            "Heterocyclic compound development",
            "Structure-activity relationship studies"
        ]
    }

    reaction_applications = {
        "Schiff Base Formation": [
            "Investigation of imine-containing compounds",
            "Study of potential ligands for metal coordination",
            "Structure-property relationship research"
        ],

        "Amide Formation": [
            "Research on amide-containing organic compounds",
            "Medicinal chemistry and molecular design",
            "Development of functional organic building blocks"
        ],

        "Ester Formation": [
            "Research on ester-containing organic compounds",
            "Organic material and intermediate development",
            "Structure-property relationship studies"
        ]
    }

    scaffold_results = scaffold_applications.get(
        str(scaffold_name).strip(), []
    )

    reaction_results = reaction_applications.get(
        str(reaction_name).strip(), []
    )

    return {
        "Scaffold-related research areas": scaffold_results,
        "Reaction-related research areas": reaction_results,
        "Important note": [
            "These are potential research directions based on "
            "the selected scaffold and reaction.",
            "The generated structure may serve as a starting point for further studies in medicinal chemistry and material science."
            
        ]
    }

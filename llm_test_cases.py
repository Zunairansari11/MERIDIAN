LLM_TEST_CASES = [

    {
        "product": "Black Cotton Oversized Shirt",
        "description": "A relaxed shirt made from pure cotton.",
        "expected": {
            "product_type": "Shirt",
            "colour": "Black",
            "material": "Cotton",
            "fit": "Oversized",
            "pattern": "Not identified"
        }
    },

    {
        "product": "Cotton-Like Black Shirt",
        "description": (
            "A black shirt with a soft, cotton-like texture. "
            "The actual fabric composition has not been disclosed."
        ),
        "expected": {
            "product_type": "Shirt",
            "colour": "Black",
            "material": "Not identified",
            "fit": "Not identified",
            "pattern": "Not identified"
        }
    },

    {
        "product": "Blue Shirt",
        "description": (
            "No cotton content. "
            "The shirt may possibly be made from a wool blend."
        ),
        "expected": {
            "product_type": "Shirt",
            "colour": "Blue",
            "material": "Not identified",
            "fit": "Not identified",
            "pattern": "Not identified"
        }
    },

    {
        "product": "Red Floral Summer Dress",
        "description": "A lightweight red dress with a floral print.",
        "expected": {
            "product_type": "Dress",
            "colour": "Red",
            "material": "Not identified",
            "fit": "Not identified",
            "pattern": "Floral"
        }
    },

    {
        "product": "Beige Linen Blazer",
        "description": "A regular fit blazer with a plain finish.",
        "expected": {
            "product_type": "Blazer",
            "colour": "Beige",
            "material": "Linen",
            "fit": "Regular",
            "pattern": "Plain"
        }
    },

    {
        "product": "Blue Denim Jacket",
        "description": "A classic jacket with a regular fit.",
        "expected": {
            "product_type": "Jacket",
            "colour": "Blue",
            "material": "Denim",
            "fit": "Regular",
            "pattern": "Not identified"
        }
    },

    {
        "product": "Black Slim Fit Trousers",
        "description": "Formal trousers made from polyester fabric.",
        "expected": {
            "product_type": "Trousers",
            "colour": "Black",
            "material": "Polyester",
            "fit": "Slim",
            "pattern": "Not identified"
        }
    },

    {
        "product": "White Wool Sweater",
        "description": "A comfortable regular fit sweater.",
        "expected": {
            "product_type": "Sweater",
            "colour": "White",
            "material": "Wool",
            "fit": "Regular",
            "pattern": "Not identified"
        }
    },

    {
        "product": "Navy Blazer",
        "description": "Not slim fit; regular fit construction.",
        "expected": {
            "product_type": "Blazer",
            "colour": "Navy",
            "material": "Not identified",
            "fit": "Regular",
            "pattern": "Not identified"
        }
    },

    {
        "product": "Striped Green Cotton Shirt",
        "description": "A green shirt made from cotton with a striped pattern.",
        "expected": {
            "product_type": "Shirt",
            "colour": "Green",
            "material": "Cotton",
            "fit": "Not identified",
            "pattern": "Striped"
        }
    },
    {
        "product": "White Silk-Like Blouse",
        "description": "A smooth blouse with a silk-like finish. No fabric composition is provided.",
        "expected": {
            "product_type": "Not identified",
            "colour": "White",
            "material": "Not identified",
            "fit": "Not identified",
            "pattern": "Not identified"
        }
    },

    {
        "product": "Green Leather Jacket",
        "description": "A regular fit jacket made from genuine leather.",
        "expected": {
            "product_type": "Jacket",
            "colour": "Green",
            "material": "Leather",
            "fit": "Regular",
            "pattern": "Not identified"
        }
    },

    {
        "product": "Pink Floral Dress",
        "description": "A pink dress with a floral print, made from polyester.",
        "expected": {
            "product_type": "Dress",
            "colour": "Pink",
            "material": "Polyester",
            "fit": "Not identified",
            "pattern": "Floral"
        }
    },

    {
        "product": "Brown Wool Coat",
        "description": "A brown coat. The material is not wool and has not been disclosed.",
        "expected": {
            "product_type": "Coat",
            "colour": "Brown",
            "material": "Not identified",
            "fit": "Not identified",
            "pattern": "Not identified"
        }
    },

    {
        "product": "Grey Checked Trousers",
        "description": "Slim fit trousers featuring a checked pattern.",
        "expected": {
            "product_type": "Trousers",
            "colour": "Grey",
            "material": "Not identified",
            "fit": "Slim",
            "pattern": "Checked"
        }
    },
    {
        "product": "Blue Oversized Hoodie",
        "description": "A relaxed hoodie with no disclosed fabric composition or pattern.",
        "expected": {
            "product_type": "Hoodie",
            "colour": "Blue",
            "material": "Not identified",
            "fit": "Oversized",
            "pattern": "Not identified"
        }
    },

    {
        "product": "Black Cotton T-Shirt",
        "description": "A black T-shirt made from cotton with a plain finish.",
        "expected": {
            "product_type": "T-Shirt",
            "colour": "Black",
            "material": "Cotton",
            "fit": "Not identified",
            "pattern": "Plain"
        }
    },

    {
        "product": "Navy Wool Sweater",
        "description": "A navy sweater made from a wool blend. The exact composition is not specified.",
        "expected": {
            "product_type": "Sweater",
            "colour": "Navy",
            "material": "Wool",
            "fit": "Not identified",
            "pattern": "Not identified"
        }
    },

    {
        "product": "Cream Linen Skirt",
        "description": "A cream skirt with a regular fit and plain design.",
        "expected": {
            "product_type": "Skirt",
            "colour": "Cream",
            "material": "Linen",
            "fit": "Regular",
            "pattern": "Plain"
        }
    },

    {
        "product": "Red Printed Jeans",
        "description": "Red denim jeans featuring a printed design.",
        "expected": {
            "product_type": "Jeans",
            "colour": "Red",
            "material": "Denim",
            "fit": "Not identified",
            "pattern": "Printed"
        }
    },
    {
        "product": "Black Leather Coat",
        "description": "A black coat made from leather, with a slim fit.",
        "expected": {
            "product_type": "Coat",
            "colour": "Black",
            "material": "Leather",
            "fit": "Slim",
            "pattern": "Not identified"
        }
    },

    {
        "product": "Yellow Floral Dress",
        "description": "A yellow dress with a floral pattern. Material and fit are not disclosed.",
        "expected": {
            "product_type": "Dress",
            "colour": "Not identified",
            "material": "Not identified",
            "fit": "Not identified",
            "pattern": "Floral"
        }
    },

    {
        "product": "Brown Slim Fit Jeans",
        "description": "Denim jeans with a regular fit and checked pattern.",
        "expected": {
            "product_type": "Jeans",
            "colour": "Brown",
            "material": "Denim",
            "fit": "Not identified",
            "pattern": "Checked"
        }
    },

    {
        "product": "White Plain Shirt",
        "description": "A white shirt with a plain finish. Fabric composition is unknown.",
        "expected": {
            "product_type": "Shirt",
            "colour": "White",
            "material": "Not identified",
            "fit": "Not identified",
            "pattern": "Plain"
        }
    },

    {
        "product": "Green Cotton Hoodie",
        "description": "A green hoodie made from cotton. It is neither oversized nor slim fit.",
        "expected": {
            "product_type": "Hoodie",
            "colour": "Green",
            "material": "Cotton",
            "fit": "Not identified",
            "pattern": "Not identified"
        }
    },
]
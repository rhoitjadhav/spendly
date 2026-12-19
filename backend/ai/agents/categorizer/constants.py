CATEGORIES: list[str] = [
    "Food & Dining",
    "Transport",
    "Groceries",
    "Shopping",
    "Entertainment",
    "Subscriptions",
    "Health",
    "Recharge",
    "Bill",
    "Rent",
    "Family",
    "Household",
    "Social Life",
    "Lending",
    "Education",
    "Finance",
    "Uncategorized",
]

CATEGORY_RULES: dict[str, list[str]] = {
    "Food & Dining": [
        "swiggy", "zomato", "blinkit", "zepto", "dunzo", "instamart",
        "domino", "mcdonald", "kfc", "subway", "pizza", "burger",
        "restaurant", "café", "cafe", "diner", "eatery", "dhaba",
        "hotel new", "south twist", "sagar sweets", "madhur sweets", "iskcon",
        "biryani", "nasta", "khava", "vada", "misal", "bhaji", "chaha",
        "tifin", "tiffin", "lunch", "dinner", "breakfast", "snack",
        "pav", "roti", "rice", "sweets", "chocolate", "dairy",
        "bakers", "bakery",
    ],
    "Transport": [
        "ola", "uber", "rapido", "irctc", "redbus", "metro",
        "petrol", "fuel", "parking", "toll",
        "cab", "taxi", "auto rickshaw", "rickshaw", "auto to", "auto for",
        "yulu", "bounce", "vogo",
        "honda", "bike emi", "vehicle emi", "car emi", "sp 125",
        "train", "bus ticket", "flight",
    ],
    "Groceries": [
        "bigbasket", "dmart", "reliance fresh", "milkbasket",
        "supermarket", "kirana", "vegetables", "fruits",
        "provisions", "royal balaji", "comfort surf", "surf excel",
        "shivam dairy", "milk", "ghee", "paneer",
    ],
    "Shopping": [
        "amazon", "flipkart", "myntra", "ajio", "nykaa", "meesho",
        "snapdeal", "tatacliq", "reliance digital", "croma", "vijay sales",
        "lifestyle", "westside", "zara", "h&m", "zudio", "reliance retail",
        "dress", "jeans", "shirt", "clothes", "clothing", "garment",
        "bouquet", "gift", "jewellery", "chain", "bengal", "mridanga", "musical",
        "washing machine", "refrigerator", "fridge", "tv ", "television",
        "laptop", "mobile", "phone", "samsung", "lg ", "whirlpool", "sony",
        "ac", "air conditioner", "microwave", "cooler", "fan ",
    ],
    "Entertainment": [
        "bookmyshow", "pvr", "inox", "movie ticket", "concert",
        "amusement", "theme park",
    ],
    "Subscriptions": [
        "netflix", "spotify", "prime video", "hotstar",
        "youtube premium", "disney", "sony liv", "zee5", "apple music",
        "gaana", "hungama", "subscription", "membership",
    ],
    "Health": [
        "pharmacy", "medplus", "apollo pharmacy", "1mg", "netmeds",
        "doctor", "hospital", "clinic", "dental", "lab test",
        "healthkart", "cult.fit", "gym",
    ],
    "Recharge": [
        "jio", "airtel", "bharti airtel", "vi ", "vodafone", "idea", "bsnl",
        "recharge", "prepaid", "internet recharge", "net recharge",
        "data recharge", "mobile recharge", "dth", "tatasky", "dish tv",
    ],
    "Bill": [
        "electricity", "electric bill", "light bill", "water bill",
        "gas cylinder", "gas bill", "broadband", "internet bill",
        "wifi", "maintenance", "society charges", "mseb", "bescom",
        "tata power", "adani electricity",
    ],
    "Rent": [
        "rent", "house rent", "room rent", "flat rent",
        "kamvali", "maid", "vamshivat voice",
    ],
    "Family": [
        "family", "mother", "father", "parents", "brother", "sister",
        "wife", "husband", "son", "daughter", "home expense",
    ],
    "Education": [
        "udemy", "coursera", "byju", "unacademy", "vedantu",
        "school fees", "college fees", "tuition", "coaching",
        "fees", "kundli",
    ],
    "Finance": [
        "insurance", "emi payment", "loan repayment", "credit card payment",
        "mutual fund", "zerodha", "groww", "upstox", "angel broking",
        "ppf", "nps", "salary", "advance salary",
    ],
    "Household": [
        "broom", "mop", "cleaning", "detergent", "utensil", "vessel",
        "bucket", "furniture", "curtain", "bedsheet", "pillow", "mattress",
        "household", "home decor", "repair", "plumber", "electrician",
        "carpenter", "pest control", "iron box", "mixer", "grinder",
    ],
    "Social Life": [
        "party", "birthday", "celebration", "outing", "trip", "picnic",
        "bar", "pub", "lounge", "club ", "wedding", "anniversary",
        "hangout", "meet ", "reunion", "gift for", "flowers",
        "treat", "get together",
    ],
    "Lending": [
        "lend", "lending", "borrowed", "gave to", "given to",
    ],
}

SYSTEM_PROMPT = (
    "Categorize UPI transactions. Output ONLY a JSON array, nothing else.\n"
    "One category per transaction, same order as input.\n\n"
    "Categories: " + ", ".join(f'"{c}"' for c in CATEGORIES) + "\n\n"
    "Example output for 3 inputs: [\"Food & Dining\", \"Transport\", \"Rent\"]\n"
    "RULES: No explanation. No markdown. No extra text. Start with [ end with ]."
)

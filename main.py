counties = {
    "Alba": "Alba Iulia",
    "Brașov": "Brașov",
    "Cluj": "Cluj-Napoca",
    "Dolj": "Craiova",
    "Sibiu": "Sibiu",
}

k = input("Judet: ").strip().casefold().replace("ș","s")
new_dict = {k.casefold():counties[k] for k in counties}

if k in new_dict:
    print(f"Municipiu: {new_dict[k]}")
else:
    pass
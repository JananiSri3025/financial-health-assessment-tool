import csv

year_data = {}

with open("finance.csv", "r") as file:
    reader = csv.DictReader(file)

    for row in reader:
        year = row["year"]
        revenue = int(row["revenue"])
        expenses = int(row["expenses"])

        if year not in year_data:
            year_data[year] = {
                "revenue": 0,
                "expenses": 0
            }

        year_data[year]["revenue"] += revenue
        year_data[year]["expenses"] += expenses

print("------ Year-wise Financial Summary ------")

for year in year_data:
    revenue = year_data[year]["revenue"]
    expenses = year_data[year]["expenses"]
    profit = revenue - expenses

    print("\nYear:", year)
    print("  Revenue:", revenue)
    print("  Expenses:", expenses)

    if profit > 0:
        print("  Profit:", profit, "✅ Healthy")
    else:
        print("  Loss:", profit, "⚠️ Risky")


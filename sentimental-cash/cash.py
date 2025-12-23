while True:
    try:
        dollars = float(input("change owed: "))
        if dollars >= 0:
            break
    except ValueError:
        continue


cents = round(dollars * 100)
coins = 0

for coin in [25, 10, 5, 1]:
    coins += cents // coin
    cents %= coin

print(coins)

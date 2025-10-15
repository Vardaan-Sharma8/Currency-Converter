import requests
import mysql.connector
import matplotlib.pyplot as plt
from dotenv import load_dotenv
import os

load_dotenv()
key1 = os.getenv("API_KEY_1")
key2 = os.getenv("API_KEY_2")

db = mysql.connector.connect(host = "localhost",
                             user = "root",
                             password = os.getenv("SQL_PASS"),
                             database = os.getenv("DB_NAME"))
cur = db.cursor()

print("Enter the name of currency you want to convert from : ")
count1 = input()
print("Enter the name of currency you want to convert to : ")
count2 = input()
global amount; amount = float(input("Enter the amount : "))

cur.execute("SELECT code FROM currencies WHERE name = %s;", (count1,))
code1 = cur.fetchone()[0]
cur.execute("SELECT code FROM currencies WHERE name = %s;", (count2,))
code2 = cur.fetchone()[0]
code = code1+code2
code_inv = code2+code1

def get_rate(code):
    cur.execute("SELECT rate FROM history WHERE code = %s ORDER BY year ASC", (code,))
    results = cur.fetchall()
    y = []
    for i in results:
        y.append(i)
    return y


def main():
    global rate
    global rate08
    global rate13
    global rate20
    global rate24
    url = f"https://api.exchangerate.host/live?access_key={key1}&source={code1}"
    url08 = f"https://api.freecurrencyapi.com/v1/historical?apikey={key2}&base_currency={code1}&date=2008-10-1"
    url13 = f"https://api.freecurrencyapi.com/v1/historical?apikey={key2}&base_currency={code1}&date=2013-10-1"
    url20 = f"https://api.freecurrencyapi.com/v1/historical?apikey={key2}&base_currency={code1}&date=2020-10-1"
    url24 = f"https://api.freecurrencyapi.com/v1/historical?apikey={key2}&base_currency={code1}&date=2024-10-1"

    response = requests.get(url)
    res08 = requests.get(url08)
    res13 = requests.get(url13)
    res20 = requests.get(url20)
    res24 = requests.get(url24)

    data = response.json()
    data08 = res08.json()
    data13 = res13.json()
    data20 = res20.json()
    data24 = res24.json()

    quotes = data.get("quotes")
    quotes08 = data08["data"]
    quotes08 = quotes08["2008-10-01"]
    quotes13 = data13["data"]
    quotes13 = quotes13["2013-10-01"]
    quotes20 = data20["data"]
    quotes20 = quotes20["2020-10-01"]
    quotes24 = data24["data"]
    quotes24 = quotes24["2024-10-01"]

    rate = float(quotes.get(code))
    rate08 = float(quotes08.get(code2))
    rate13 = float(quotes13.get(code2))
    rate20 = float(quotes20.get(code2))
    rate24 = float(quotes24.get(code2))

    cur.execute("INSERT INTO history(code, year, rate) VALUES(%s, %s, %s)ON DUPLICATE KEY UPDATE rate = VALUES(rate)", (code, "2008", rate08))
    cur.execute("INSERT INTO history(code, year, rate) VALUES(%s, %s, %s)ON DUPLICATE KEY UPDATE rate = VALUES(rate)", (code, "2013", rate13))
    cur.execute("INSERT INTO history(code, year, rate) VALUES(%s, %s, %s)ON DUPLICATE KEY UPDATE rate = VALUES(rate)", (code, "2020", rate24))
    cur.execute("INSERT INTO history(code, year, rate) VALUES(%s, %s, %s)ON DUPLICATE KEY UPDATE rate = VALUES(rate)", (code, "2024", rate20))
    cur.execute("INSERT INTO history(code, year, rate) VALUES(%s, %s, %s)ON DUPLICATE KEY UPDATE rate = VALUES(rate)", (code, "2025", rate))
    db.commit()

def disp(rate, code):
    answer = float(amount) * float(rate)
    print(answer)
    x = ["2008", "2013", "2020", "2024", "2025"]
    y = get_rate(code)
    plt.plot(x,y, marker="o")
    plt.title(f"Currency strength of {code}")
    plt.xlabel("Years")
    plt.ylabel("Rate")
    plt.show()

cur.execute("SELECT rate FROM history WHERE code = %s AND year = %s", (code, "2025"))
result = cur.fetchone()


if result is None :
    cur.execute("SELECT rate FROM history WHERE code = %s AND year = %s", (code_inv, "2025"))
    result = cur.fetchone()
    if result is None :
        main()
    else:
        result = result[0]
        result = 1 / result
        disp(result, code_inv)
else:
    result = result[0]
    disp(result, code)
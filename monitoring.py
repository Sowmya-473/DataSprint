import matplotlib.pyplot as plt

def plot_kpis(results):
    print("📊 KPIs:",results)
    plt.bar(["Served","Unserved"],[results["served"],results["unserved"]])
    plt.title("Requests Served vs Unserved")
    plt.show()

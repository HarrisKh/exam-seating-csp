import pandas as pd
import matplotlib.pyplot as plt

from src.evaluate import run_experiment
from src.baseline import solve as random_solve


SOLVERS = {"random": random_solve}   

CONFIGS = [{"n_students": n, "n_rooms": max(3, n // 15), "n_courses": 8, "utilization": 0.7}
           for n in (50, 100, 150, 300)]

if __name__ == "__main__":
    run_experiment(SOLVERS, CONFIGS, seeds=range(5), out_csv="results/scaling.csv")

    df = pd.read_csv("results/scaling.csv")
    avg = df.groupby(["solver", "n_students"]).agg(
        time_s=("time_s", "mean"), nodes=("nodes", "mean"),
        success=("solved", "mean")).reset_index()
    print(avg)

    for metric, label in [("time_s", "Mean time (s)"), ("success", "Success rate")]:
        plt.figure()
        for name, g in avg.groupby("solver"):
            plt.plot(g["n_students"], g[metric], marker="o", label=name)
        plt.xlabel("Number of students")
        plt.ylabel(label)
        plt.legend()
        plt.savefig("results/scaling_" + metric + ".png", dpi=150)
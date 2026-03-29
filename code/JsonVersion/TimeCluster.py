import json
from matplotlib import pyplot as plt
from sklearn.cluster import KMeans
import numpy as np
from pathlib import Path
import pandas as pd


# def find_optimal_clusters(points, max_clusters=10):
#     """
#     寻找最佳聚类数量并绘制肘部曲线
#     """
#     # 1. 提取时间特征
#     times = [float(point["relative_time"]) for point in points]
#     X = np.array(times).reshape(-1, 1)

#     # 2. 计算不同 k 值的惯性（Inertia）
#     inertias = []
#     k_range = range(1, max_clusters + 1)

#     print("k值\t惯性值（Inertia）")
#     print("-" * 30)

#     for k in k_range:
#         kmeans = KMeans(n_clusters=k, random_state=42, n_init="auto")
#         kmeans.fit(X)
#         inertias.append(kmeans.inertia_)
#         print(f"{k}\t{inertias[-1]:.2f}")

#     # 3. 绘制肘部曲线
#     plt.figure(figsize=(10, 6))
#     plt.plot(k_range, inertias, "bo-", linewidth=2, markersize=8)
#     plt.xlabel("聚类数量 (k)", fontsize=12)
#     plt.ylabel("惯性值 (Inertia)", fontsize=12)
#     plt.title("肘部曲线 - 确定最佳聚类数量", fontsize=14)
#     plt.grid(True, alpha=0.3)

#     # 4. 标注肘部点（可选：自动计算或手动指定）
#     # 这里简单标注 k=3 的位置作为示例
#     optimal_k = 3
#     plt.axvline(
#         x=optimal_k, color="r", linestyle="--", alpha=0.7, label=f"建议 k={optimal_k}"
#     )
#     plt.legend()

#     plt.tight_layout()
#     plt.show()

#     # 5. 计算惯性下降率（二阶导数），辅助判断肘部
#     if len(inertias) >= 3:
#         # 计算相邻点的斜率变化
#         slopes = []
#         for i in range(1, len(inertias)):
#             slope = inertias[i - 1] - inertias[i]
#             slopes.append(slope)

#         print("\n惯性下降幅度：")
#         for i, slope in enumerate(slopes, 1):
#             print(f"k={i} -> k={i+1}: 下降 {slope:.2f}")

#     return k_range, inertias


def timeCluster(points, clusterNum=100):
    times = []
    for point in points:
        times.append(float(point["relativeTime"]))

    X = np.array(times).reshape(-1, 1)

    nClusters = clusterNum
    kmeans = KMeans(n_clusters=nClusters, random_state=42, n_init="auto")
    kmeans.fit(X)

    labels = kmeans.labels_
    clusters = kmeans.cluster_centers_

    for i, point in enumerate(points):
        point["timeClusterLabel"] = int(labels[i])
        point["timeClusterCenter"] = float(clusters[labels[i]][0])

    # 去重
    df = pd.DataFrame(points)

    df = df.groupby("trackId", group_keys=False).apply(
        lambda x: x.drop_duplicates(subset="timeClusterCenter")
    )

    return df.to_dict(orient="records")

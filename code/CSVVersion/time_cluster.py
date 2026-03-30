import pandas as pd
from sklearn.cluster import KMeans
import numpy as np
import matplotlib.pyplot as plt


def time_cluster(inputfile):
    df = pd.read_csv(
        inputfile + ".csv",
        header=0,
        names=["TrackID", "Latitude", "Longitude", "Timestamp", "RelativeTime"],
    )
    relative_times = df["RelativeTime"].values.reshape(-1, 1)
    # sse = []
    # for k in range(1, 11):
    #     kmeans = KMeans(n_clusters=k, random_state=42)
    #     kmeans.fit(relative_times)
    #     sse.append(kmeans.inertia_)  # SSE (sum of squared errors)

    # # 绘制肘部法则图
    # plt.plot(range(1, 11), sse, marker="o")
    # plt.xlabel("Number of Clusters (k)")
    # plt.ylabel("SSE (Sum of Squared Errors)")
    # plt.title("Elbow Method for Optimal k")
    # plt.show()
    k = 20
    kmeans = KMeans(n_clusters=k, random_state=42)
    df["Cluster"] = kmeans.fit_predict(relative_times)  # 获取聚类标签

    # 3. 将相对时间泛化为对应的聚类中心
    # 计算每个聚类中心对应的相对时间
    df["TimeClustered"] = kmeans.cluster_centers_[df["Cluster"]].flatten()
    # 去除轨迹ID和时间聚类中心同时相等的点
    df_unique = df.drop_duplicates(subset=["TrackID", "TimeClustered"], keep="first")
    # 4. 保存结果为新的 CSV 文件
    outputfile = inputfile + "_timeClustered"
    df_unique.to_json(outputfile + ".csv", index=False)

    print("数据已保存到:", outputfile)
    return outputfile


# time_cluster("combined_tracks")

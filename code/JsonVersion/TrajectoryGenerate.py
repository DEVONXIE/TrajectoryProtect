import pandas as pd


def trajectoryGenerate(points):
    df = pd.DataFrame(points)
    trajectorys = []
    # 按照轨迹ID分类
    for trackId, group in df.groupby("trackId"):
        # 按照时间排序
        groupSorted = group.sort_values("time")

        # 抽取轨迹
        trajectory = groupSorted["spaceClusterCenter"].tolist()
        trajectorys.append({"trackId": trackId, "trajectory": trajectory})

    return trajectorys

import pandas as pd
import numpy as np


def sort_trajectories_by_length(trajectory_list):
    # 根据轨迹的长度从大到小排序
    sorted_trajectories = sorted(trajectory_list, key=len, reverse=True)

    return sorted_trajectories


def trajectory_merge(inputfile):

    df = pd.read_csv(inputfile + ".csv", header=0)
    trajectory_list = []
    for trajectory in df["Trajectory"]:
        trajectory_list.append(trajectory.strip("[]"))
    trajectory_list = sort_trajectories_by_length(trajectory_list)
    count = [1] * len(trajectory_list)
    i = 0
    while i < len(trajectory_list):
        j = i + 1
        while j < len(trajectory_list):
            if trajectory_list[i] == trajectory_list[j]:  # 如果是重复轨迹
                count[i] += 1
                trajectory_list.pop(j)  # 删除重复的轨迹
            elif trajectory_list[j] in trajectory_list[i]:  # 如果 j 中的轨迹是 i 的子集
                count[j] += 1
            j += 1
        i += 1
    data = []
    for i in range(len(trajectory_list)):
        data.append([count[i], trajectory_list[i]])

    # 创建一个 DataFrame
    df = pd.DataFrame(data, columns=["Count", "Trajectory"])
    outputfile = inputfile + "_merged"
    df.to_csv(outputfile + ".csv", index=False)
    print("轨迹合并完成，结果已保存到", outputfile + ".csv")
    return outputfile

# trajectory_merge("combined_tracks_clustered_trajectory")

import TimeCluster as TC
import DataLoadAndSave as loader
from pathlib import Path
import SpaceCluster as SC
import TrajectoryGenerate as TG
import TrajectoryCount as count

filePath = Path(r"output/json/tracks.json")
data = loader.loadData(filePath)

data = TC.timeCluster(data, clusterNum=10)
print("时间泛化完毕,开始空间分割")
outputPath = filePath.parent / f"TimeCluster{filePath.suffix}"

loader.saveData(data, outputPath)

data = SC.spaceCluster(4, data, 20, 20)
print("空间分割完毕，开始生成轨迹")

outputPath = filePath.parent / f"SpaceCluster{filePath.suffix}"

loader.saveData(data, outputPath)

data = TG.trajectoryGenerate(data)
print("轨迹生成完毕，开始统计轨迹重合数量")
outputPath = filePath.parent / f"Trajectorys{filePath.suffix}"

loader.saveData(data, outputPath)


# filePath = Path(r"output\json\Trajectorys.json")
# data = loader.loadData(filePath)
data = count.trajectoryCount(data)
outputPath = filePath.parent / f"TrajectorysCount{filePath.suffix}"
loader.saveData(data, outputPath)

data = count.addNoisy(data, epsilon=5.0)
outputPath = filePath.parent / f"TrajectorysWithNoisy{filePath.suffix}"
loader.saveData(data, outputPath)

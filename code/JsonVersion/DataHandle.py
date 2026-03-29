import os
import json
import xml.etree.ElementTree as ET
from datetime import datetime

# # GPX 文件夹路径
# gpxFolder = "resources/GpxStudio"
# outputFile = "output/json/tracks.json"


def dataHandle(inputFile):
    allTracks = []
    trackId = 1

    # 遍历文件夹中的所有 gpx 文件
    for filename in os.listdir(inputFile):
        if filename.endswith(".gpx"):
            filePath = os.path.join(inputFile, filename)
            tree = ET.parse(filePath)
            root = tree.getroot()
            firstTime = None

            ns = {"default": "http://www.topografix.com/GPX/1/1"}

            # 遍历所有轨迹点
            for trkpt in root.findall(".//default:trkpt", ns):
                lat = trkpt.attrib.get("lat")
                lon = trkpt.attrib.get("lon")
                timeElem = trkpt.find("default:time", ns)
                time = timeElem.text if timeElem is not None else ""

                if time:
                    currTime = datetime.fromisoformat(time.replace("Z", "+00:00"))
                    if firstTime is None:
                        firstTime = currTime
                    relativeTime = (currTime - firstTime).total_seconds()
                else:
                    relativeTime = 0
                allTracks.append(
                    {
                        "trackId": trackId,
                        "lat": lat,
                        "lon": lon,
                        "time": time,
                        "relativeTime": relativeTime,
                    }
                )

            trackId += 1  # 每个 GPX 文件的轨迹 ID 自增
    return allTracks


# os.makedirs(os.path.dirname(outputFile), exist_ok=True)
# # 保存成 JSON
# with open(outputFile, "w", encoding="utf-8") as f:
#     json.dump(allTracks, f, ensure_ascii=False, indent=2)

# print(f"已生成 {outputFile}，共 {len(allTracks)} 个轨迹点")

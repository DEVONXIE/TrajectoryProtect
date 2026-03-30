import os
import csv
import json
import xml.etree.ElementTree as ET
from datetime import datetime


# 读取GPX文件，提取经纬度、时间，并加上轨迹编号和相对时间戳
def extract_gpx_data(gpx_file, track_id, start_time=None):
    tree = ET.parse(gpx_file)
    root = tree.getroot()

    ns = {"gpx": "http://www.topografix.com/GPX/1/1"}  # 根据 GPX 文件的命名空间

    track_data = []
    for trk in root.findall(".//gpx:trk", ns):
        for trkseg in trk.findall(".//gpx:trkseg", ns):
            for trkpt in trkseg.findall(".//gpx:trkpt", ns):
                lat = trkpt.attrib["lat"]
                lon = trkpt.attrib["lon"]
                time = trkpt.find(".//gpx:time", ns).text
                time_obj = datetime.fromisoformat(time.replace("Z", "+00:00"))

                if not start_time:
                    start_time = time_obj  # 获取第一次轨迹的开始时间

                # 计算相对时间戳
                relative_time = (time_obj - start_time).total_seconds()

                track_data.append(
                    {
                        "track_id": track_id,
                        "lat": lat,
                        "lon": lon,
                        "time": time_obj.isoformat(),
                        "relative_time": relative_time,
                    }
                )

    return track_data


# 将所有轨迹数据合并到一个列表中
def combine_tracks(gpx_files):
    all_tracks = []
    common_start_time = None
    track_id = 1

    for gpx_file in gpx_files:
        track_data = extract_gpx_data(gpx_file, track_id, common_start_time)
        all_tracks.extend(track_data)
        track_id += 1

    return all_tracks


# 将合并后的轨迹数据保存为CSV格式
def save_to_csv(all_tracks, output_file):
    with open(output_file, "w", newline="", encoding="utf-8") as csvfile:
        fieldnames = ["track_id", "lat", "lon", "time", "relative_time"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        for track in all_tracks:
            writer.writerow(track)


# 将合并后的轨迹数据保存为JSON格式
def save_to_json(all_tracks, output_file):
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    with open(output_file, "w", encoding="utf-8") as jsonfile:
        json.dump(all_tracks, jsonfile, ensure_ascii=False, indent=4)


# 将合并后的轨迹数据保存为TXT格式
def save_to_txt(all_tracks, output_file):
    with open(output_file, "w", encoding="utf-8") as txtfile:
        for track in all_tracks:
            txtfile.write(
                f"Track ID: {track['track_id']}, Latitude: {track['lat']}, Longitude: {track['lon']}, Time: {track['time']}, Relative Time: {track['relative_time']}\n"
            )


if __name__ == "__main__":
    parent="resources/"
    gpx_files = [
        parent+"20260204户外骑行.gpx",
        parent+"20260204户外骑行 6.gpx",
        parent+"20260204户外骑行 5.gpx",
        parent+"20260204户外骑行 4.gpx",
        parent+"20260204户外骑行 3.gpx",
        parent+"20260204户外骑行 2.gpx",
    ]  # GPX 文件列表
    all_tracks = combine_tracks(gpx_files)

    # 保存数据为CSV、JSON或TXT格式
    # save_to_csv(all_tracks, "combined_tracks.csv")
    save_to_json(all_tracks, "output/json/combined_tracks.json")
    # save_to_txt(all_tracks, "combined_tracks.txt")

    print(
        "合并完成，文件已保存：combined_tracks.csv, combined_tracks.json, combined_tracks.txt"
    )

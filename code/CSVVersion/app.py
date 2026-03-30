import spaceCluster as sc
import trajectory_generate as tg
import trajectory_merge as tm
import noise
import time_cluster as tc

inputfile = "combined_tracks"

inputfile = tc.time_cluster(inputfile)

inputfile = sc.spaceCluster(inputfile)

inputfile = tg.trajectory_generate(inputfile)

inputfile = tm.trajectory_merge(inputfile)

inputfile = noise.add_gaussian_noise(inputfile)

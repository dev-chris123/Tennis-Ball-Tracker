from pymediainfo import MediaInfo

media_info = MediaInfo.parse("serve_video.mp4")

for track in media_info.tracks:
    print(track.to_data())
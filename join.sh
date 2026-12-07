# join.sh name kind -> theme/backgrounds/{loops,intros}/<plate>.mp4
set -e
name=$1; kind=$2; plate=${3:-$name}
ls /tmp/tseg/$name-$kind-[0-9][0-9][0-9][0-9].mp4 | sort | sed "s/^/file '/;s/$/'/" > /tmp/tseg/$name-$kind.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i /tmp/tseg/$name-$kind.txt -c copy -movflags +faststart /tmp/tseg/$name-$kind-final.mp4
d=theme/backgrounds/$([ $kind = loop ] && echo loops || echo intros)
cp /tmp/tseg/$name-$kind-final.mp4 $d/$plate.mp4
ffprobe -v error -show_entries format=duration,size -of csv=p=0 $d/$plate.mp4

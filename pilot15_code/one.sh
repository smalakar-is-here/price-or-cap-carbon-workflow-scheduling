# usage: one.sh GRAPH small|large SETTINGFILE_WITHOUT_ENDING BINARY SECONDS [key=val ...]   one development case with the log
g=$1; z=$2; c=$3; b=$4; shift 4; [ $z = small ] && s=s1 || s=s2; case $g in chipseq*) ;; *) echo "test case, closed"; exit 1;; esac; cd ~/CARBONLGMH_P3/p15
./$b experiments/SchedulingGraphs/$g$s.dot experiments/Mappings/${g}_mapping_$z.txt experiments/Profiles/${g}_$z/$c.input "$@"

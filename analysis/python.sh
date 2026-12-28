# the runs change into other folders, so a PY or CM_PY given from this folder gets its full path
PY=${PY:-python3}
case ${PY%% *} in /*) ;; */*) PY=$PWD/$PY;; esac
case ${CM_PY%% *} in /*) ;; */*) CM_PY=$PWD/$CM_PY;; esac
export PY CM_PY

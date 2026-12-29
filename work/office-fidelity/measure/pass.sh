# sh pass.sh O WAY SCRIPTS: reads the Office and OpenDocument files with SCRIPTS as WAY and prints the sums against `before`
O=$1; WAY=$2; S=$3; PY=${PYTHON:-python}; H=$(dirname "$0")
$PY -X utf8 "$H/run.py" "$O" "$WAY" "$S" docx pptx xlsx ods odp odt rtf doc xls ppt epub > "$O/run-$WAY.log" 2>&1
for k in docx pptx odp odt rtf; do $PY -X utf8 "$H/score.py" "$O" "before,$WAY" $k | grep -v scored; $PY -X utf8 "$H/sum_text.py" "$O" $k; done
for k in xlsx ods; do $PY -X utf8 "$H/score.py" "$O" "before:core,$WAY:core,before,$WAY" $k | grep -v scored; $PY -X utf8 "$H/sum_sheets.py" "$O" $k; done

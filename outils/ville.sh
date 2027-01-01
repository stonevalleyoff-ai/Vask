# bash outils/ville.sh <zone> : fabrique une zone de la Cité muette, puis range ses maillages, ses cartes de lumière et ses habits. Godot : variable G.
cd "$(dirname "$0")/.."; Z=$1; G=${G:-godot}
rm -f /tmp/lumiere2.png /tmp/ombre2.png scenes/region/$Z/*.res /tmp/${Z}_habits.json; mkdir -p scenes/region/$Z
timeout 580 python3 outils/$Z.py > /tmp/zone_$Z.log 2>&1; c=$?; tail -${N:-9} /tmp/zone_$Z.log; [ $c = 0 ] || exit 1
timeout 300 $G --path . --headless -s outils/portes_range.gd -- ${Z}_ville $Z 2>&1 | grep -E "pièces|ERROR"
timeout 100 $G --path . --headless -s outils/ville_range.gd -- $Z 2>&1 | grep -E "cartes|ERROR"
[ -f /tmp/${Z}_habits.json ] && timeout 200 $G --path . --headless -s outils/habits.gd -- $Z 2>&1 | grep -E "habits|SCRIPT ERROR|Parse"; true

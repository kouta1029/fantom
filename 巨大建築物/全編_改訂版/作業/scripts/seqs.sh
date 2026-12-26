B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
printf '%s\n' "$@" | xargs -P 2 -I{} sh -c '"'"$B"'" -b --factory-startup -P scripts/b3d.py -- {} anim > seq/{}.log 2>&1; echo {} $(ls seq/{} | wc -l) $(grep -c Error seq/{}.log)'

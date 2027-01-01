. (Join-Path $PSScriptRoot 'grid.ps1')
newSheet15 1900 2270 '环绕复核    /    48 帧' '从正面起每次转动相机 7.5°，固定服装、骨骼、材质与世界光照。' '07   ROTATION'
for ($i=0;$i -lt 48;$i++){
 $x=36+229*($i%8)
 $y=142+344*[math]::Floor($i/8)
 label15 (('{0:0.#}' -f ($i*7.5))+'°') $x $y 18 '#A1D9E0'
 panel15 ('views/orbit/'+$i.ToString('D2')) $x ($y+30) 218 306
}
endSheet15 'rotation' '完整 PNG 在 views / orbit 中。打开验收页中的环绕观察，可以拖动逐张检查。'
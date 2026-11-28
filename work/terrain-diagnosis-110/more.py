from pathlib import Path
p=Path('work/terrain-diagnosis-110/shade-modes.js');s=p.read_text().replace("normal:'main_medium()'", "sample:'vec4(texture(groundTex,vec3(0.5,0.5,0.0)).rgb,1.0)',size:'vec4(vec3(textureSize(groundTex,0))/vec3(512.0,512.0,16.0),1.0)',weights:'vec4(fgroundWeights.rgb,1.0)',layer:'vec4(vec3(fgrounds.xyz)/8.0,1.0)',normal:'main_medium()'")
Path('work/terrain-diagnosis-110/shade-more.js').write_text(s)

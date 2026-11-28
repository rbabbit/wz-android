from pathlib import Path
import zipfile,subprocess,json
r=Path.cwd();q=r/'work/home-settings-121';d=q/'geometry';d.mkdir(exist_ok=True)
name='app/src/main/java/com/rbabbit/blocknight/warzone/HomeLayout087.java'
with zipfile.ZipFile(q/'before-edit-source.zip') as z:old=z.read(name).decode().replace('HomeLayout087','OriginalHomeLayout087')
(d/'OriginalHomeLayout087.java').write_text(old);(d/'HomeLayout087.java').write_bytes((r/name).read_bytes())
(d/'GeometryCheck.java').write_text('''package com.rbabbit.blocknight.warzone;
public class GeometryCheck { public static void main(String[] args) {
float[][] sizes={{1280,578},{1063,598},{800,360},{640,360},{400,800},{320,240},{1920,1080}};
for(float[] size:sizes){HomeLayout087 n=HomeLayout087.calculate(size[0],size[1]);OriginalHomeLayout087 o=OriginalHomeLayout087.calculate(size[0],size[1]);
for(int i=0;i<11;i++){HomeLayout087.Box a=n.body[i];OriginalHomeLayout087.Box b=o.body[i];if(a.x!=b.x||a.y!=b.y||a.w!=b.w||a.h!=b.h)throw new AssertionError("Changed body "+i);}
for(HomeLayout087.Box b:n.footer)if(b.h<48||b.w<48||b.x<0||b.x+b.w>size[0]+.01)throw new AssertionError("Footer target");}
System.out.println("PASS: all 11 original body boxes identical at 7 viewport sizes; footer targets >=48dp and inside viewport");}}
''')
j=Path('C:/Program Files/Android/Android Studio/jbr/bin');subprocess.run([str(j/'javac.exe'),'-d',str(d),*[str(p) for p in d.glob('*.java')]],check=True);p=subprocess.run([str(j/'java.exe'),'-cp',str(d),'com.rbabbit.blocknight.warzone.GeometryCheck'],capture_output=True,text=True,check=True);(q/'geometry-preservation.log').write_text(p.stdout);print(p.stdout)

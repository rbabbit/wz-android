package com.rbabbit.blocknight.warzone;
public class GeometryCheck { public static void main(String[] args) {
float[][] sizes={{1280,578},{1063,598},{800,360},{640,360},{400,800},{320,240},{1920,1080}};
for(float[] size:sizes){HomeLayout087 n=HomeLayout087.calculate(size[0],size[1]);OriginalHomeLayout087 o=OriginalHomeLayout087.calculate(size[0],size[1]);
for(int i=0;i<11;i++){HomeLayout087.Box a=n.body[i];OriginalHomeLayout087.Box b=o.body[i];if(a.x!=b.x||a.y!=b.y||a.w!=b.w||a.h!=b.h)throw new AssertionError("Changed body "+i);}
for(HomeLayout087.Box b:n.footer)if(b.h<48||b.w<48||b.x<0||b.x+b.w>size[0]+.01)throw new AssertionError("Footer target");}
System.out.println("PASS: all 11 original body boxes identical at 7 viewport sizes; footer targets >=48dp and inside viewport");}}

package com.rbabbit.blocknight.warzone;

/** Geometry invariants across actual phone/tablet dp ranges, before emulator time. */
public final class HomeLayoutCheck {
    static void check(float width,float height) {
        HomeLayout087 g=HomeLayout087.calculate(width,height);
        for(int i=HomeLayout087.SINGLE;i<=HomeLayout087.MAZE;i++) {
            HomeLayout087.Box b=g.body[i];
            require(b.h>=48,"short target",width,height);
            require(b.x>=0&&b.x+b.w<=width+.5f,"horizontal bounds",width,height);
            require(b.y>=0&&b.y+b.h<=g.viewportBodyHeight+.5f,"first-view mode clipped",width,height);
            for(int j=i+1;j<=HomeLayout087.MAZE;j++) {
                HomeLayout087.Box c=g.body[j];
                require(!overlap(b,c),"mode targets overlap",width,height);
            }
        }
        for(HomeLayout087.Box b:g.footer) {
            require(b.h>=48,"short footer target",width,height);
            require(b.x>=0&&b.x+b.w<=width+.5f,"footer outside width",width,height);
            require(b.y>=0&&b.y+b.h<=g.footerHeight+.5f,"footer outside height",width,height);
        }
        for(int i=HomeLayout087.CAMPAIGN;i<=HomeLayout087.MAZE;i++)
            require(!overlap(g.body[i],g.body[HomeLayout087.PROJECT]),"story overlaps mode",width,height);
        require(g.body[HomeLayout087.PROJECT].y+g.body[HomeLayout087.PROJECT].h<=g.bodyHeight+.5f,
                "story unreachable",width,height);
    }
    static boolean overlap(HomeLayout087.Box b,HomeLayout087.Box c){
        return b.x<c.x+c.w-.1f&&c.x<b.x+b.w-.1f&&b.y<c.y+c.h-.1f&&c.y<b.y+b.h-.1f;
    }
    static void require(boolean ok,String detail,float w,float h){
        if(!ok)throw new AssertionError(detail+" at "+w+"x"+h);
    }
    public static void main(String[] ignored){
        int count=0;
        for(int w=540;w<=1800;w+=30)for(int h=320;h<=1100;h+=30){check(w,h);count++;}
        System.out.println("Home bounds/minimum-touch/story separation passed: "+count+" phone/tablet sizes");
    }
}

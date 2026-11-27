from qa111 import *
print(e("JSON.stringify({inner:[window.innerWidth,window.innerHeight],client:[document.documentElement.clientWidth,document.documentElement.clientHeight],root:document.getElementById('cw-root').getBoundingClientRect().toJSON(),vv:window.visualViewport?{width:window.visualViewport.width,height:window.visualViewport.height,scale:window.visualViewport.scale,offsetLeft:window.visualViewport.offsetLeft,offsetTop:window.visualViewport.offsetTop}:null,dpr:window.devicePixelRatio})"))
shot('compact-viewport-inspect')

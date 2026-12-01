import qa
print(qa.h['route']('render153-hardware'))
print(qa.evaluate('''(()=>{for(const image of parent.document.querySelectorAll('[data-native-build-preview]')){const w=image.naturalWidth,h=image.naturalHeight;if(w<=128&&h<=128)continue;const c=parent.document.createElement('canvas'),scale=128/Math.max(w,h);c.width=Math.round(w*scale);c.height=Math.round(h*scale);c.getContext('2d').drawImage(image,0,0,c.width,c.height);image.dataset.nativePreviewKey+='-128';image.src=c.toDataURL('image/png')}Module.canvas.width=Module.canvas.width;return true})()'''))
qa.capture('r13-small-preview-control')

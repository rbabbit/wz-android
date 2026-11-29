from pathlib import Path
import shutil
src=Path('work/mp-ipv6-127/probe');dst=Path('work/direct-data-130/probe');(dst/'src').mkdir(parents=True,exist_ok=True)
for name in ['build-probe.py','AndroidManifest.xml']:shutil.copy2(src/name,dst/name)
s=(src/'src/WheelProbe.java').read_text();anchor='    if(action.equals("ipv6-relay-state"))'
code=r'''
    if(action.startsWith("data130-")){
     File base=new File(context.getNoBackupFilesDir(),"warzone-game-data-v1");
     JSONObject manifest;try(InputStream input=context.getAssets().open("direct-game-data.json")){ByteArrayOutputStream bytes=new ByteArrayOutputStream();byte[] buffer=new byte[8192];int count;while((count=input.read(buffer))!=-1)bytes.write(buffer,0,count);manifest=new JSONObject(bytes.toString("UTF-8"));}
     JSONArray entries=manifest.getJSONArray("files"),files=new JSONArray();
     if(action.equals("data130-corrupt")){
      JSONObject entry=entries.getJSONObject(0);String sha=entry.getString("sha256");File file=new File(base,sha+".data");
      if(!base.getCanonicalFile().equals(file.getCanonicalFile().getParentFile()) || !file.isFile())throw new Exception("Invalid QA cache target");
      try(RandomAccessFile random=new RandomAccessFile(file,"rw")){random.seek(16);int original=random.read();random.seek(16);random.write(original^1);random.getFD().sync();}
      if(!file.setLastModified(System.currentTimeMillis()+2000))throw new Exception("Could not mark changed cache timestamp");
      write(id,new JSONObject().put("corruptedOnlyDownloadedCache",true).put("path",entry.getString("path")).toString());return;
     }
     for(int n=0;n<entries.length();n++){JSONObject e=entries.getJSONObject(n);String sha=e.getString("sha256");files.put(new JSONObject().put("path",e.getString("path")).put("expected",e.getLong("bytes")).put("bytes",new File(base,sha+".data").length()).put("partial",new File(base,sha+".part").length()));}
     Class<?> storeClass=Class.forName("com.rbabbit.blocknight.warzone.DirectGameData",true,a.getClassLoader());Method get=storeClass.getDeclaredMethod("get",Context.class);get.setAccessible(true);Object store=get.invoke(null,context);Method ready=storeClass.getDeclaredMethod("ready");ready.setAccessible(true);
     write(id,new JSONObject().put("ready",ready.invoke(store)).put("files",files).toString());return;
    }
'''
assert s.count(anchor)==1;s=s.replace(anchor,code+anchor,1);(dst/'src/WheelProbe.java').write_text(s)
